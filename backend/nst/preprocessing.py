from pathlib import Path

import torch
from PIL import Image
from torchvision import transforms


IMAGE_SIZE = 256

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def load_image(image_path: str | Path, device: torch.device) -> torch.Tensor:
    image = Image.open(image_path).convert("RGB")

    transform = transforms.Compose(
        [
            transforms.Resize(
                (IMAGE_SIZE, IMAGE_SIZE),
                interpolation=transforms.InterpolationMode.BICUBIC,
            ),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )

    tensor = transform(image).unsqueeze(0)

    return tensor.to(device)


def tensor_to_image(tensor: torch.Tensor) -> Image.Image:
    tensor = tensor.detach().cpu().squeeze(0)

    mean = torch.tensor(IMAGENET_MEAN).view(3, 1, 1)
    std = torch.tensor(IMAGENET_STD).view(3, 1, 1)

    tensor = tensor * std + mean
    tensor = tensor.clamp(0, 1)

    tensor = tensor.permute(1, 2, 0)
    tensor = (tensor * 255).byte().numpy()

    return Image.fromarray(tensor)


def save_tensor_as_image(
    tensor: torch.Tensor,
    output_path: str | Path,
) -> None:
    image = tensor_to_image(tensor)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    image.save(output_path)