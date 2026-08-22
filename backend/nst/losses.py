import torch
import torch.nn.functional as F


def content_loss(
    generated_features: torch.Tensor,
    content_features: torch.Tensor,
) -> torch.Tensor:
    return F.mse_loss(generated_features, content_features)


def gram_matrix(features: torch.Tensor) -> torch.Tensor:
    batch_size, channels, height, width = features.shape

    features = features.view(batch_size, channels, height * width)

    gram = torch.bmm(features, features.transpose(1, 2))

    return gram / (channels * height * width)


def style_loss(
    generated_features: torch.Tensor,
    style_features: torch.Tensor,
) -> torch.Tensor:
    generated_gram = gram_matrix(generated_features)
    style_gram = gram_matrix(style_features)

    return F.mse_loss(generated_gram, style_gram)