from pathlib import Path

import torch
from diffusers import AutoPipelineForImage2Image
from PIL import Image


MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"

IP_ADAPTER_REPO = "h94/IP-Adapter"
IP_ADAPTER_SUBFOLDER = "models"
IP_ADAPTER_WEIGHT = "ip-adapter_sd15.bin"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

DTYPE = (
    torch.float16
    if DEVICE == "cuda"
    else torch.float32
)


class StyleDiffusionPipeline:

    def __init__(self):

        print("=" * 60)
        print("AI STYLE STUDIO - REFERENCE ENGINE")
        print("=" * 60)

        print(f"Device: {DEVICE}")
        print(f"Dtype:  {DTYPE}")
        print(f"Model:  {MODEL_ID}")

        print()
        print("Loading Stable Diffusion...")

        self.pipeline = AutoPipelineForImage2Image.from_pretrained(
            MODEL_ID,
            torch_dtype=DTYPE,
            use_safetensors=True,
        )

        print("Stable Diffusion loaded.")

        print()
        print("Loading IP-Adapter...")

        self.pipeline.load_ip_adapter(
            IP_ADAPTER_REPO,
            subfolder=IP_ADAPTER_SUBFOLDER,
            weight_name=IP_ADAPTER_WEIGHT,
        )

        print("IP-Adapter loaded.")

        # CPU offloading MUST happen after loading IP-Adapter.
        # This is also the order recommended by Diffusers.
        if DEVICE == "cuda":
            self.pipeline.enable_model_cpu_offload()
        else:
            self.pipeline.to(DEVICE)

        print("CPU/GPU configuration complete.")

        # Balanced starting point.
        self.pipeline.set_ip_adapter_scale(0.45)

        print("=" * 60)
        print("Reference engine ready.")
        print("=" * 60)

    @staticmethod
    def prepare_image(
        image_path: str | Path,
        size: tuple[int, int] = (512, 512),
    ) -> Image.Image:

        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        image = Image.open(
            image_path
        ).convert("RGB")

        image = image.resize(
            size,
            Image.Resampling.LANCZOS,
        )

        return image

    def generate(
        self,
        content_path: str | Path,
        reference_path: str | Path,
        output_path: str | Path,
        prompt: str = (
            "a detailed artistic portrait, "
            "preserving the subject and composition, "
            "rendered in the visual style of the "
            "reference image"
        ),
        negative_prompt: str = (
            "low quality, blurry, distorted, "
            "deformed, bad anatomy, artifacts, "
            "extra face, duplicate person, "
            "text, watermark"
        ),
        strength: float = 0.40,
        style_scale: float = 0.45,
        guidance_scale: float = 7.0,
        steps: int = 30,
        seed: int = 42,
    ) -> None:

        content_image = self.prepare_image(
            content_path
        )

        reference_image = self.prepare_image(
            reference_path
        )

        # Set reference-image influence.
        self.pipeline.set_ip_adapter_scale(
            style_scale
        )

        generator = torch.Generator(
            device="cpu"
        ).manual_seed(seed)

        print()
        print("Generating reference-styled image...")
        print(f"Style scale: {style_scale}")
        print(f"Strength:    {strength}")
        print(f"Guidance:    {guidance_scale}")
        print(f"Steps:       {steps}")
        print(f"Seed:        {seed}")
        print()

        result = self.pipeline(
            prompt=prompt,
            negative_prompt=negative_prompt,
            image=content_image,
            ip_adapter_image=reference_image,
            strength=strength,
            guidance_scale=guidance_scale,
            num_inference_steps=steps,
            generator=generator,
        ).images[0]

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        result.save(output_path)

        print(
            f"Generated image saved to: {output_path}"
        )

        if torch.cuda.is_available():
            torch.cuda.empty_cache()