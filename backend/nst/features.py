import torch
from torchvision.models import VGG19_Weights, vgg19


CONTENT_LAYER = "conv4_2"

STYLE_LAYERS = [
    "conv1_1",
    "conv2_1",
    "conv3_1",
    "conv4_1",
    "conv5_1",
]


def load_vgg19(device: torch.device) -> torch.nn.Sequential:
    weights = VGG19_Weights.DEFAULT

    model = vgg19(weights=weights).features

    model = model.to(device)
    model.eval()

    for parameter in model.parameters():
        parameter.requires_grad = False

    return model


def extract_features(
    image: torch.Tensor,
    model: torch.nn.Sequential,
) -> dict[str, torch.Tensor]:

    features = {}

    x = image

    convolution_count = 0

    for layer in model:

        if isinstance(layer, torch.nn.Conv2d):
            convolution_count += 1

        x = layer(x)

        if convolution_count == 1:
            features["conv1_1"] = x

        elif convolution_count == 3:
            features["conv2_1"] = x

        elif convolution_count == 5:
            features["conv3_1"] = x

        elif convolution_count == 7:
            features["conv4_1"] = x

        elif convolution_count == 8:
            features["conv4_2"] = x

        elif convolution_count == 9:
            features["conv5_1"] = x

    return features