"""
模型定义模块 — MobileNetV3 / ResNet50 / EfficientNet 迁移学习
"""
import torch
import torch.nn as nn
from torchvision import models


def get_mobilenetv3(num_classes: int = 15, pretrained: bool = True) -> nn.Module:
    """
    MobileNetV3-Large — 轻量高效，适合移动端部署
    """
    model = models.mobilenet_v3_large(weights="IMAGENET1K_V1" if pretrained else None)

    # 替换分类头
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)

    return model


def get_resnet50(num_classes: int = 15, pretrained: bool = True) -> nn.Module:
    """
    ResNet50 — 经典残差网络，性能强劲
    """
    model = models.resnet50(weights="IMAGENET1K_V2" if pretrained else None)

    # 替换全连接层
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, num_classes)
    )

    return model


def get_efficientnet(num_classes: int = 15, pretrained: bool = True) -> nn.Module:
    """
    EfficientNet-B3 — 高效缩放网络，精度与速度最佳平衡
    注：若内存不足可用 B1
    """
    try:
        model = models.efficientnet_b3(weights="IMAGENET1K_V1" if pretrained else None)
    except Exception:
        # 回退到 B1
        print("[WARN] EfficientNet-B3 加载失败，回退至 B1")
        model = models.efficientnet_b1(weights="IMAGENET1K_V1" if pretrained else None)

    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)

    return model


def create_model(model_name: str, num_classes: int = 15) -> nn.Module:
    """
    模型工厂函数
    Args:
        model_name: "mobilenetv3" | "resnet50" | "efficientnet"
        num_classes: 分类类别数
    """
    if model_name == "mobilenetv3":
        return get_mobilenetv3(num_classes)
    elif model_name == "resnet50":
        return get_resnet50(num_classes)
    elif model_name == "efficientnet":
        return get_efficientnet(num_classes)
    else:
        raise ValueError(f"不支持的模型: {model_name}。可选: mobilenetv3, resnet50, efficientnet")


def count_parameters(model: nn.Module) -> int:
    """统计可训练参数数量"""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
