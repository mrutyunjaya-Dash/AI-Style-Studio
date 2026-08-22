from dataclasses import dataclass
from pathlib import Path

import torch

from nst.features import extract_features, load_vgg19
from nst.losses import content_loss, style_loss
from nst.preprocessing import load_image, save_tensor_as_image


@dataclass(frozen=True)
class NSTConfig:
    """
    Configuration for Neural Style Transfer.
    """

    content_weight: float = 1.0

    style_weight: float = 8_000_000.0

    tv_weight: float = 0.0001

    learning_rate: float = 0.01

    steps: int = 700

    print_every: int = 25

    gradient_clip: float = 1.0

    patience: int = 120

    min_delta: float = 1e-6

    style_layer_weights: dict[str, float] = None

    def __post_init__(self):
        if self.style_layer_weights is None:
            object.__setattr__(
                self,
                "style_layer_weights",
                {
                    "conv1_1": 0.35,
                    "conv2_1": 0.25,
                    "conv3_1": 0.20,
                    "conv4_1": 0.12,
                    "conv5_1": 0.08,
                },
            )

        total = sum(self.style_layer_weights.values())

        if total <= 0:
            raise ValueError(
                "Style layer weights must have a positive total."
            )


class NeuralStyleTransfer:

    def __init__(
        self,
        device: torch.device,
        config: NSTConfig | None = None,
    ):
        self.device = device

        self.config = config or NSTConfig()

        self.model = load_vgg19(self.device)

        self.model.eval()

        for parameter in self.model.parameters():
            parameter.requires_grad_(False)

    @staticmethod
    def total_variation_loss(
        image: torch.Tensor,
    ) -> torch.Tensor:
        """
        Encourages spatial smoothness and reduces noisy artifacts.
        """

        horizontal_variation = torch.mean(
            torch.abs(
                image[:, :, :, 1:]
                - image[:, :, :, :-1]
            )
        )

        vertical_variation = torch.mean(
            torch.abs(
                image[:, :, 1:, :]
                - image[:, :, :-1, :]
            )
        )

        return horizontal_variation + vertical_variation

    @staticmethod
    def clamp_image(
        image: torch.Tensor,
    ) -> None:
        """
        Keeps the optimized tensor within a safe normalized range.
        """

        image.clamp_(-3.0, 3.0)

    def extract_target_features(
        self,
        content_image: torch.Tensor,
        style_image: torch.Tensor,
    ) -> tuple[
        dict[str, torch.Tensor],
        dict[str, torch.Tensor],
    ]:

        with torch.no_grad():

            content_features = extract_features(
                content_image,
                self.model,
            )

            style_features = extract_features(
                style_image,
                self.model,
            )

        return content_features, style_features

    def calculate_style_loss(
        self,
        generated_features: dict[str, torch.Tensor],
        style_features: dict[str, torch.Tensor],
    ) -> torch.Tensor:

        total_style_loss = torch.zeros(
            (),
            device=self.device,
        )

        for layer_name, layer_weight in (
            self.config.style_layer_weights.items()
        ):

            generated_layer = generated_features[layer_name]

            target_layer = style_features[layer_name]

            layer_loss = style_loss(
                generated_layer,
                target_layer,
            )

            total_style_loss = (
                total_style_loss
                + layer_weight * layer_loss
            )

        return total_style_loss

    def calculate_losses(
        self,
        generated_image: torch.Tensor,
        content_features: dict[str, torch.Tensor],
        style_features: dict[str, torch.Tensor],
    ) -> tuple[
        torch.Tensor,
        torch.Tensor,
        torch.Tensor,
        torch.Tensor,
    ]:

        generated_features = extract_features(
            generated_image,
            self.model,
        )

        content_loss_value = content_loss(
            generated_features["conv4_2"],
            content_features["conv4_2"],
        )

        style_loss_value = self.calculate_style_loss(
            generated_features,
            style_features,
        )

        tv_loss_value = self.total_variation_loss(
            generated_image,
        )

        total_loss = (
            self.config.content_weight
            * content_loss_value
            + self.config.style_weight
            * style_loss_value
            + self.config.tv_weight
            * tv_loss_value
        )

        return (
            total_loss,
            content_loss_value,
            style_loss_value,
            tv_loss_value,
        )

    def optimize(
        self,
        generated_image: torch.Tensor,
        content_features: dict[str, torch.Tensor],
        style_features: dict[str, torch.Tensor],
    ) -> torch.Tensor:

        generated_image = generated_image.clone()

        generated_image.requires_grad_(True)

        optimizer = torch.optim.Adam(
            [generated_image],
            lr=self.config.learning_rate,
        )

        best_image = generated_image.detach().clone()

        best_loss = float("inf")

        steps_without_improvement = 0

        for step in range(
            1,
            self.config.steps + 1,
        ):

            optimizer.zero_grad(
                set_to_none=True
            )

            (
                total_loss,
                content_loss_value,
                style_loss_value,
                tv_loss_value,
            ) = self.calculate_losses(
                generated_image,
                content_features,
                style_features,
            )

            total_loss.backward()

            if self.config.gradient_clip > 0:

                torch.nn.utils.clip_grad_norm_(
                    [generated_image],
                    self.config.gradient_clip,
                )

            optimizer.step()

            with torch.no_grad():

                self.clamp_image(
                    generated_image
                )

            current_loss = total_loss.item()

            if (
                best_loss - current_loss
                > self.config.min_delta
            ):

                best_loss = current_loss

                best_image = (
                    generated_image
                    .detach()
                    .clone()
                )

                steps_without_improvement = 0

            else:

                steps_without_improvement += 1

            if (
                step == 1
                or step % self.config.print_every == 0
                or step == self.config.steps
            ):

                print(
                    f"Step {step:04d}/{self.config.steps} | "
                    f"Total: {current_loss:.6f} | "
                    f"Content: {content_loss_value.item():.6f} | "
                    f"Style: {style_loss_value.item():.6f} | "
                    f"TV: {tv_loss_value.item():.6f}"
                )

            if (
                steps_without_improvement
                >= self.config.patience
            ):

                print(
                    f"Early stopping at step {step}."
                )

                break

        return best_image

    def generate(
        self,
        content_path: str | Path,
        style_path: str | Path,
        output_path: str | Path,
    ) -> None:

        content_path = Path(content_path)

        style_path = Path(style_path)

        output_path = Path(output_path)

        if not content_path.exists():

            raise FileNotFoundError(
                f"Content image not found: {content_path}"
            )

        if not style_path.exists():

            raise FileNotFoundError(
                f"Style image not found: {style_path}"
            )

        print()
        print("=" * 60)
        print("NEURAL STYLE TRANSFER")
        print("=" * 60)

        print(
            f"Device: {self.device}"
        )

        print(
            f"Content: {content_path}"
        )

        print(
            f"Style:   {style_path}"
        )

        print(
            f"Steps:   {self.config.steps}"
        )

        print(
            f"Style weight: {self.config.style_weight}"
        )

        print(
            f"Content weight: {self.config.content_weight}"
        )

        print("=" * 60)
        print()

        print("Loading images...")

        content_image = load_image(
            content_path,
            self.device,
        )

        style_image = load_image(
            style_path,
            self.device,
        )

        print(
            f"Image shape: {tuple(content_image.shape)}"
        )

        print("Extracting target features...")

        (
            content_features,
            style_features,
        ) = self.extract_target_features(
            content_image,
            style_image,
        )

        print("Initializing generated image...")

        generated_image = content_image.clone()

        print("Starting optimization...")

        result = self.optimize(
            generated_image,
            content_features,
            style_features,
        )

        print()
        print("Saving result...")

        save_tensor_as_image(
            result,
            output_path,
        )

        print(
            f"Saved: {output_path}"
        )

        print()
        print("=" * 60)
        print("STYLE TRANSFER COMPLETE")
        print("=" * 60)
        print()

        del content_image
        del style_image
        del generated_image
        del result

        if torch.cuda.is_available():

            torch.cuda.empty_cache()