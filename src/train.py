"""
训练主脚本 — 支持多模型训练、超参数调优、早停机制
"""
import os
import sys
import json
import time
import copy
from datetime import datetime

import torch
import torch.nn as nn
from torch.optim import AdamW, Adam, SGD
from torch.optim.lr_scheduler import CosineAnnealingLR, StepLR, ReduceLROnPlateau

from model import create_model, count_parameters
from utils import (
    set_seed, get_device, load_data,
    plot_training_curves, mixup_data, mixup_criterion,
    NUM_CLASSES, BATCH_SIZE, FRUIT_CLASSES
)

# -------------------- 配置 --------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset", "fruits")
RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def train_one_epoch(model, dataloader, criterion, optimizer, device,
                    use_mixup: bool = True, mixup_alpha: float = 0.2,
                    grad_clip: float = 1.0):
    """
    训练一个 epoch

    Args:
        use_mixup: 是否使用 MixUp 增强（小数据集强烈推荐）
        mixup_alpha: MixUp Beta 分布参数
        grad_clip: 梯度裁剪阈值，防止梯度爆炸
    """
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0

    for images, labels in dataloader:
        images, labels = images.to(device), labels.to(device)

        # ---- MixUp 增强 ----
        if use_mixup:
            images, labels_a, labels_b, lam = mixup_data(images, labels, mixup_alpha)

        optimizer.zero_grad()
        outputs = model(images)

        if use_mixup:
            loss = mixup_criterion(criterion, outputs, labels_a, labels_b, lam)
        else:
            loss = criterion(outputs, labels)

        loss.backward()

        # 梯度裁剪
        if grad_clip > 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)

        optimizer.step()

        running_loss += loss.item() * images.size(0)
        _, predicted = torch.max(outputs, 1)

        # MixUp 模式下准确率仅作参考（混合标签无明确答案）
        if not use_mixup:
            correct += (predicted == labels).sum().item()

        total += labels.size(0)

    return running_loss / total, 100.0 * correct / total if not use_mixup else 0.0


@torch.no_grad()
def validate(model, dataloader, criterion, device):
    """验证"""
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0

    for images, labels in dataloader:
        images, labels = images.to(device), labels.to(device)

        outputs = model(images)
        loss = criterion(outputs, labels)

        running_loss += loss.item() * images.size(0)
        _, predicted = torch.max(outputs, 1)
        correct += (predicted == labels).sum().item()
        total += labels.size(0)

    return running_loss / total, 100.0 * correct / total


def train_model(
    model_name: str = "mobilenetv3",
    lr: float = 1e-4,
    epochs: int = 80,
    batch_size: int = BATCH_SIZE,
    optimizer_name: str = "adamw",
    patience: int = 15,
):
    """
    完整训练流程
    """
    set_seed(42)
    device = get_device()
    print(f"[INFO] 设备: {device}")
    print(f"[INFO] 模型: {model_name} | LR: {lr} | Epochs: {epochs} | Batch: {batch_size}")

    # 数据
    train_loader, val_loader, test_loader, class_names = load_data(DATA_DIR, batch_size)
    print(f"[INFO] 数据: {len(train_loader.dataset)} train | "
          f"{len(val_loader.dataset)} val | {len(test_loader.dataset)} test")
    print(f"[INFO] 类别数: {len(class_names)}")

    # 模型
    model = create_model(model_name, NUM_CLASSES).to(device)
    print(f"[INFO] 可训练参数: {count_parameters(model):,}")

    # ---- 两阶段训练: 阶段1冻结backbone, 阶段2全局微调 ----
    FREEZE_EPOCHS = 3  # 冻结阶段（缩短至3轮，快速让分类头适应水果特征）

    # 冻结 backbone
    for name, param in model.named_parameters():
        if "classifier" not in name and "fc" not in name:
            param.requires_grad = False

    trainable_init = count_parameters(model)
    print(f"[INFO] 冻结后可训练参数: {trainable_init:,}")

    # 损失 & 优化器 & 调度器
    criterion = nn.CrossEntropyLoss(label_smoothing=0.1)

    # Phase 1 优化器: 高学习率只训练分类头
    optimizer = AdamW(filter(lambda p: p.requires_grad, model.parameters()),
                      lr=1e-3, weight_decay=1e-2)
    # 使用 ReduceLROnPlateau: 验证损失不降时自动降低 LR，比 Cosine 更适合小数据集
    scheduler = ReduceLROnPlateau(optimizer, mode='min', factor=0.5,
                                  patience=5, min_lr=1e-6)

    # 训练循环
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_val_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    patience_counter = 0

    start_time = time.time()
    for epoch in range(1, epochs + 1):
        # ---- 阶段2切换: 解冻 backbone, 换中等学习率微调 ----
        if epoch == FREEZE_EPOCHS + 1:
            print(f"\n[INFO] 阶段2: 解冻 backbone, 全局微调...")
            for param in model.parameters():
                param.requires_grad = True
            optimizer = AdamW(model.parameters(), lr=5e-4, weight_decay=1e-2)
            scheduler = ReduceLROnPlateau(optimizer, mode='min', factor=0.5,
                                          patience=8, min_lr=1e-6)
            print(f"[INFO] 可训练参数: {count_parameters(model):,} | LR: 5e-4")

        train_loss, train_acc = train_one_epoch(
            model, train_loader, criterion, optimizer, device,
            use_mixup=True, mixup_alpha=0.2, grad_clip=1.0
        )
        val_loss, val_acc = validate(model, val_loader, criterion, device)

        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        # 学习率调度 (ReduceLROnPlateau 用 val_loss)
        scheduler.step(val_loss)

        # 打印进度
        lr_current = optimizer.param_groups[0]["lr"]
        print(f"Epoch {epoch:3d}/{epochs} | "
              f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}% | "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}% | "
              f"LR: {lr_current:.2e}")

        # 早停 & 保存最佳
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            patience_counter = 0
        else:
            patience_counter += 1

        if patience_counter >= patience:
            print(f"[INFO] 早停触发于 epoch {epoch}")
            break

    elapsed = time.time() - start_time
    print(f"[INFO] 训练完成，耗时 {elapsed/60:.1f} 分钟")
    print(f"[INFO] 最佳验证准确率: {best_val_acc:.2f}%")

    # 恢复最佳权重
    model.load_state_dict(best_model_wts)

    # 保存模型
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    model_path = os.path.join(MODELS_DIR, f"{model_name}_{timestamp}.pth")
    torch.save({
        "model_name": model_name,
        "model_state_dict": model.state_dict(),
        "best_val_acc": best_val_acc,
        "class_names": class_names,
        "history": history,
    }, model_path)
    print(f"[INFO] 模型已保存至 {model_path}")

    # 绘制曲线
    plot_path = os.path.join(RESULTS_DIR, f"{model_name}_{timestamp}_training_curves.png")
    plot_training_curves(history, plot_path)

    # 保存训练历史 JSON
    hist_path = os.path.join(RESULTS_DIR, f"{model_name}_{timestamp}_history.json")
    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    return model, history, best_val_acc, model_path


def hyperparameter_search():
    """
    超参数调优实验 — 对比不同设置
    """
    configs = [
        # (model_name, lr, epochs, batch_size, optimizer_name)
        ("mobilenetv3", 1e-4, 50, 16, "adamw"),
        ("mobilenetv3", 1e-3, 50, 16, "adamw"),
        ("mobilenetv3", 1e-4, 50, 16, "adam"),
        ("resnet50",    1e-4, 50, 16, "adamw"),
        ("efficientnet", 1e-4, 50, 16, "adamw"),
    ]

    results = []
    for cfg in configs:
        print(f"\n{'='*60}")
        print(f"[HP] 运行配置: {cfg}")
        print(f"{'='*60}")
        try:
            model, history, best_acc, model_path = train_model(*cfg)
            results.append({
                "config": {
                    "model": cfg[0], "lr": cfg[1],
                    "epochs": cfg[2], "batch_size": cfg[3],
                    "optimizer": cfg[4],
                },
                "best_val_acc": round(best_acc, 2),
                "model_path": model_path,
            })
        except Exception as e:
            print(f"[ERROR] 配置 {cfg} 训练失败: {e}")
            continue

    # 保存对比结果
    results_path = os.path.join(RESULTS_DIR, "hyperparameter_comparison.json")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print("[DONE] 超参数调优完成！最佳结果:")
    best = max(results, key=lambda r: r["best_val_acc"])
    print(f"  最佳模型: {best['config']['model']} | "
          f"验证准确率: {best['best_val_acc']}% | "
          f"路径: {best['model_path']}")
    print(f"{'='*60}")

    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="水果检测模型训练")
    parser.add_argument("--model", type=str, default="mobilenetv3",
                        choices=["mobilenetv3", "resnet50", "efficientnet"],
                        help="模型选择")
    parser.add_argument("--lr", type=float, default=1e-4, help="学习率")
    parser.add_argument("--epochs", type=int, default=80, help="训练轮数")
    parser.add_argument("--batch_size", type=int, default=16, help="批次大小")
    parser.add_argument("--hp_search", action="store_true", help="是否运行超参数搜索")
    args = parser.parse_args()

    if args.hp_search:
        hyperparameter_search()
    else:
        train_model(
            model_name=args.model,
            lr=args.lr,
            epochs=args.epochs,
            batch_size=args.batch_size,
        )
