"""
模型评估模块 — 混淆矩阵、分类报告、多模型对比
"""
import os
import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    confusion_matrix, classification_report,
    accuracy_score, precision_recall_fscore_support
)

import torch
from torch.utils.data import DataLoader

from model import create_model, count_parameters
from utils import (
    get_device, load_data, FRUIT_CLASSES, FRUIT_CLASSES_EN,
    NUM_CLASSES, BATCH_SIZE, set_seed
)

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset", "fruits")

os.makedirs(RESULTS_DIR, exist_ok=True)

# 中文字体设置
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


@torch.no_grad()
def get_predictions(model, dataloader, device):
    """获取所有预测结果和真实标签"""
    model.eval()
    all_preds = []
    all_labels = []
    all_probs = []

    for images, labels in dataloader:
        images = images.to(device)
        outputs = model(images)
        probs = torch.softmax(outputs, dim=1)
        _, preds = torch.max(outputs, 1)

        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.numpy())
        all_probs.extend(probs.cpu().numpy())

    return np.array(all_preds), np.array(all_labels), np.array(all_probs)


def plot_confusion_matrix(y_true, y_pred, class_names, model_name, save_dir=RESULTS_DIR):
    """绘制混淆矩阵"""
    cm = confusion_matrix(y_true, y_pred)
    cm_normalized = cm.astype("float") / cm.sum(axis=1, keepdims=True)

    fig, axes = plt.subplots(1, 2, figsize=(22, 9))

    # 原始计数
    sns.heatmap(cm, annot=True, fmt="d", cmap="YlOrRd",
                xticklabels=class_names, yticklabels=class_names,
                ax=axes[0], cbar_kws={"shrink": 0.8})
    axes[0].set_title(f"混淆矩阵 (计数) — {model_name}", fontsize=15, fontweight="bold")
    axes[0].set_xlabel("预测标签", fontsize=12)
    axes[0].set_ylabel("真实标签", fontsize=12)

    # 归一化
    sns.heatmap(cm_normalized, annot=True, fmt=".2f", cmap="YlOrRd",
                xticklabels=class_names, yticklabels=class_names,
                ax=axes[1], cbar_kws={"shrink": 0.8})
    axes[1].set_title(f"混淆矩阵 (归一化) — {model_name}", fontsize=15, fontweight="bold")
    axes[1].set_xlabel("预测标签", fontsize=12)
    axes[1].set_ylabel("真实标签", fontsize=12)

    plt.tight_layout()
    save_path = os.path.join(save_dir, f"{model_name}_confusion_matrix.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[INFO] 混淆矩阵已保存至 {save_path}")


def evaluate_model(model_path: str):
    """完整评估一个模型"""
    set_seed(42)
    device = get_device()
    print(f"[INFO] 设备: {device}")

    # 加载模型
    checkpoint = torch.load(model_path, map_location=device)
    model_name = checkpoint.get("model_name", "unknown")
    model = create_model(model_name, NUM_CLASSES).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    print(f"[INFO] 模型加载成功: {model_name}")
    print(f"[INFO] 训练时的最佳验证准确率: {checkpoint['best_val_acc']:.2f}%")

    # 加载数据
    _, _, test_loader, class_names = load_data(DATA_DIR, BATCH_SIZE)
    print(f"[INFO] 测试集样本数: {len(test_loader.dataset)}")

    # 预测
    y_pred, y_true, y_probs = get_predictions(model, test_loader, device)

    # 指标
    acc = accuracy_score(y_true, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, average=None, zero_division=0
    )

    print(f"\n{'='*60}")
    print(f"模型: {model_name} | 测试准确率: {acc*100:.2f}%")
    print(f"{'='*60}")
    print(f"{'类别':<10} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'Support':>10}")
    print("-" * 50)

    for i, cls_name in enumerate(class_names):
        print(f"{cls_name:<10} {precision[i]:>10.4f} {recall[i]:>10.4f} "
              f"{f1[i]:>10.4f} {support[i]:>10}")

    # 宏平均 & 加权平均
    macro_prec, macro_rec, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    weighted_prec, weighted_rec, weighted_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )

    print("-" * 50)
    print(f"{'Macro Avg':<10} {macro_prec:>10.4f} {macro_rec:>10.4f} {macro_f1:>10.4f}")
    print(f"{'Weighted':<10} {weighted_prec:>10.4f} {weighted_rec:>10.4f} {weighted_f1:>10.4f}")

    # 混淆矩阵
    plot_confusion_matrix(y_true, y_pred, class_names, model_name)

    # 保存评估报告
    report = {
        "model_name": model_name,
        "test_accuracy": round(acc * 100, 2),
        "per_class": {},
        "macro_avg": {
            "precision": round(macro_prec, 4),
            "recall": round(macro_rec, 4),
            "f1": round(macro_f1, 4),
        },
        "weighted_avg": {
            "precision": round(weighted_prec, 4),
            "recall": round(weighted_rec, 4),
            "f1": round(weighted_f1, 4),
        },
        "num_params": count_parameters(model),
    }

    for i, cls_name in enumerate(class_names):
        report["per_class"][cls_name] = {
            "precision": round(precision[i], 4),
            "recall": round(recall[i], 4),
            "f1": round(f1[i], 4),
            "support": int(support[i]),
        }

    report_path = os.path.join(RESULTS_DIR, f"{model_name}_evaluation.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\n[INFO] 评估报告已保存至 {report_path}")

    return report


def compare_models(model_paths: list):
    """对比多个模型的性能"""
    all_reports = []
    for mp in model_paths:
        if os.path.exists(mp):
            report = evaluate_model(mp)
            all_reports.append(report)

    if len(all_reports) < 2:
        print("[INFO] 模型数量不足，跳过多模型对比")
        return

    # 绘制对比柱状图
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    model_names = [r["model_name"] for r in all_reports]
    accs = [r["test_accuracy"] for r in all_reports]
    macro_f1s = [r["macro_avg"]["f1"] * 100 for r in all_reports]
    params = [r["num_params"] / 1e6 for r in all_reports]

    colors = ["#2196F3", "#FF9800", "#4CAF50"][:len(model_names)]

    axes[0].bar(model_names, accs, color=colors, edgecolor="black", linewidth=1.2)
    axes[0].set_title("测试准确率 (%)", fontsize=14, fontweight="bold")
    axes[0].set_ylim(0, 105)
    for bar, val in zip(axes[0].patches, accs):
        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                     f"{val:.1f}%", ha="center", fontsize=12, fontweight="bold")

    axes[1].bar(model_names, macro_f1s, color=colors, edgecolor="black", linewidth=1.2)
    axes[1].set_title("Macro F1 (%)", fontsize=14, fontweight="bold")
    axes[1].set_ylim(0, 105)
    for bar, val in zip(axes[1].patches, macro_f1s):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                     f"{val:.1f}%", ha="center", fontsize=12, fontweight="bold")

    axes[2].bar(model_names, params, color=colors, edgecolor="black", linewidth=1.2)
    axes[2].set_title("参数量 (M)", fontsize=14, fontweight="bold")
    for bar, val in zip(axes[2].patches, params):
        axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                     f"{val:.1f}M", ha="center", fontsize=12, fontweight="bold")

    plt.tight_layout()
    save_path = os.path.join(RESULTS_DIR, "model_comparison.png")
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[INFO] 模型对比图已保存至 {save_path}")

    # 保存对比 JSON
    comp_path = os.path.join(RESULTS_DIR, "model_comparison.json")
    with open(comp_path, "w", encoding="utf-8") as f:
        json.dump(all_reports, f, ensure_ascii=False, indent=2)

    # 打印对比表
    print(f"\n{'='*80}")
    print(f"{'模型':<18} {'准确率':>8} {'Macro F1':>10} {'参数量(M)':>12}")
    print("-" * 50)
    for i, r in enumerate(all_reports):
        print(f"{r['model_name']:<18} {r['test_accuracy']:>7.2f}% "
              f"{r['macro_avg']['f1']*100:>9.2f}% {params[i]:>11.1f}")

    return all_reports


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="模型评估")
    parser.add_argument("--model_path", type=str, help="模型文件路径")
    parser.add_argument("--compare", nargs="+", help="对比多个模型")
    args = parser.parse_args()

    if args.compare:
        compare_models(args.compare)
    elif args.model_path:
        evaluate_model(args.model_path)
    else:
        # 自动搜索 models/ 目录
        model_files = [f for f in os.listdir(MODELS_DIR) if f.endswith(".pth")]
        if model_files:
            # 取最新的
            latest = max(model_files, key=lambda f: os.path.getmtime(os.path.join(MODELS_DIR, f)))
            evaluate_model(os.path.join(MODELS_DIR, latest))
        else:
            print("[ERROR] 未找到模型文件，请指定 --model_path")
