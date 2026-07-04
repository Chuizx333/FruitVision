"""
工具函数模块 — 数据集加载、预处理、可视化辅助
"""
import os
import random
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

import torch
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms
from PIL import Image

# -------------------- 常量 --------------------
# ⚠️ 必须与 ImageFolder 的字母顺序严格一致！
# 文件夹排序: apple, banana, blueberry, cherry, dragonfruit, grape, kiwi,
#             lemon, mango, orange, peach, pear, pineapple, strawberry, watermelon
FRUIT_CLASSES = [
    "苹果",     # 0: apple
    "香蕉",     # 1: banana
    "蓝莓",     # 2: blueberry
    "樱桃",     # 3: cherry
    "火龙果",   # 4: dragonfruit
    "葡萄",     # 5: grape
    "猕猴桃",   # 6: kiwi
    "柠檬",     # 7: lemon
    "芒果",     # 8: mango
    "橙子",     # 9: orange
    "桃子",     # 10: peach
    "梨",       # 11: pear
    "菠萝",     # 12: pineapple
    "草莓",     # 13: strawberry
    "西瓜",     # 14: watermelon
]

FRUIT_CLASSES_EN = [
    "apple", "banana", "blueberry", "cherry", "dragonfruit",
    "grape", "kiwi", "lemon", "mango", "orange",
    "peach", "pear", "pineapple", "strawberry", "watermelon"
]

NUM_CLASSES = len(FRUIT_CLASSES)
IMG_SIZE = 224
BATCH_SIZE = 16  # CPU 优化
NUM_WORKERS = 0  # Windows 兼容


def set_seed(seed: int = 42):
    """固定随机种子确保可复现"""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def get_device() -> torch.device:
    """获取可用设备"""
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_transforms(train: bool = True) -> transforms.Compose:
    """获取数据增强/预处理 transform（强力增强版）"""
    if train:
        return transforms.Compose([
            transforms.RandomResizedCrop(IMG_SIZE, scale=(0.5, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomVerticalFlip(p=0.3),
            transforms.RandomRotation(45),
            transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.8, 1.2)),
            transforms.ColorJitter(brightness=0.5, contrast=0.5, saturation=0.5, hue=0.2),
            transforms.GaussianBlur(kernel_size=3, sigma=(0.1, 2.0)),
            transforms.ToTensor(),
            transforms.RandomErasing(p=0.3, scale=(0.02, 0.15), ratio=(0.3, 3.3)),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225]),
        ])
    else:
        return transforms.Compose([
            transforms.Resize((IMG_SIZE, IMG_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225]),
        ])


def get_test_transform() -> transforms.Compose:
    """测试集 transform（无增强）"""
    return transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])


class TransformedSubset(torch.utils.data.Dataset):
    """带 transform 的 Subset 包装器"""
    def __init__(self, subset, transform):
        self.subset = subset
        self.transform = transform

    def __getitem__(self, idx):
        x, y = self.subset[idx]
        if self.transform:
            x = self.transform(x)
        return x, y

    def __len__(self):
        return len(self.subset)


def load_data(data_dir: str, batch_size: int = BATCH_SIZE):
    """
    从目录加载数据集并划分 train/val/test
    目录结构: data_dir/
                ├── apple/
                ├── banana/
                └── ...
    """
    # 先加载完整数据集（不带 transform）
    full_dataset = datasets.ImageFolder(root=data_dir, transform=None)

    # 划分: 70% train, 15% val, 15% test
    total = len(full_dataset)
    train_len = int(0.70 * total)
    val_len = int(0.15 * total)
    test_len = total - train_len - val_len

    train_indices, val_indices, test_indices = random_split(
        range(total), [train_len, val_len, test_len],
        generator=torch.Generator().manual_seed(42)
    )

    # 用 Subset + Transform 包装
    train_ds = TransformedSubset(
        torch.utils.data.Subset(full_dataset, train_indices.indices),
        get_transforms(train=True)
    )
    val_ds = TransformedSubset(
        torch.utils.data.Subset(full_dataset, val_indices.indices),
        get_transforms(train=False)
    )
    test_ds = TransformedSubset(
        torch.utils.data.Subset(full_dataset, test_indices.indices),
        get_test_transform()
    )

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=NUM_WORKERS)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=NUM_WORKERS)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, num_workers=NUM_WORKERS)

    return train_loader, val_loader, test_loader, full_dataset.classes


def mixup_data(x: torch.Tensor, y: torch.Tensor, alpha: float = 0.2):
    """
    MixUp 数据增强 — 将两张图片按比例混合，创建虚拟训练样本

    公式:
        x_mix = λ·x_i + (1-λ)·x_j
        y_mix = λ·y_i + (1-λ)·y_j

    对于小数据集特别有效，强制模型学习线性插值行为，提升泛化能力。

    Args:
        x: 输入图片 batch, shape (B, C, H, W)
        y: 标签 batch, shape (B,)
        alpha: Beta 分布的参数，控制混合强度。0.2 适合大多数场景
    Returns:
        mixed_x, y_a, y_b, lam
    """
    if alpha > 0:
        lam = np.random.beta(alpha, alpha)
    else:
        lam = 1.0

    batch_size = x.size(0)
    index = torch.randperm(batch_size)

    mixed_x = lam * x + (1 - lam) * x[index, :]
    y_a, y_b = y, y[index]

    return mixed_x, y_a, y_b, lam


def mixup_criterion(criterion, pred, y_a, y_b, lam):
    """
    MixUp 损失计算
    """
    return lam * criterion(pred, y_a) + (1 - lam) * criterion(pred, y_b)


def plot_training_curves(history: dict, save_path: str):
    """绘制训练曲线"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    epochs = range(1, len(history["train_loss"]) + 1)

    axes[0].plot(epochs, history["train_loss"], "b-", label="Train Loss", linewidth=2)
    axes[0].plot(epochs, history["val_loss"], "r-", label="Val Loss", linewidth=2)
    axes[0].set_xlabel("Epoch", fontsize=12)
    axes[0].set_ylabel("Loss", fontsize=12)
    axes[0].set_title("Loss Curves", fontsize=14, fontweight="bold")
    axes[0].legend(fontsize=11)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(epochs, history["train_acc"], "b-", label="Train Acc", linewidth=2)
    axes[1].plot(epochs, history["val_acc"], "r-", label="Val Acc", linewidth=2)
    axes[1].set_xlabel("Epoch", fontsize=12)
    axes[1].set_ylabel("Accuracy (%)", fontsize=12)
    axes[1].set_title("Accuracy Curves", fontsize=14, fontweight="bold")
    axes[1].legend(fontsize=11)
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[INFO] 训练曲线已保存至 {save_path}")


def denormalize(tensor: torch.Tensor) -> np.ndarray:
    """将归一化后的 Tensor 还原为可显示的图片"""
    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])
    img = tensor.cpu().numpy().transpose(1, 2, 0)
    img = img * std + mean
    img = np.clip(img, 0, 1)
    return img
