"""
数据整理与预处理 — 合并多个数据源、清洗、划分数据集
"""
import os
import sys
import shutil
import random
from pathlib import Path
from PIL import Image

# -------------------- 配置 --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits")
WEB_DIR = os.path.join(BASE_DIR, "fruits_web")

FRUIT_FOLDERS = [
    "apple", "banana", "orange", "grape", "watermelon",
    "strawberry", "mango", "pineapple", "blueberry", "peach",
    "cherry", "lemon", "pear", "kiwi", "dragonfruit"
]

MIN_IMAGE_SIZE = 64  # 最小图片边长（过滤太小的图片）
TARGET_PER_CLASS = 120  # 每类目标图片数


def validate_image(filepath: str) -> bool:
    """验证图片是否有效"""
    try:
        with Image.open(filepath) as img:
            img.verify()
        with Image.open(filepath) as img:
            w, h = img.size
            if w < MIN_IMAGE_SIZE or h < MIN_IMAGE_SIZE:
                return False
            if img.mode not in ("RGB", "RGBA"):
                return False
        return True
    except Exception:
        return False


def clean_dataset(data_dir: str = DATA_DIR):
    """清理无效图片"""
    print("[INFO] 清理无效图片...")
    removed = 0
    for folder in FRUIT_FOLDERS:
        folder_path = os.path.join(data_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        for fname in os.listdir(folder_path):
            fpath = os.path.join(folder_path, fname)
            if fname.startswith("."):
                os.remove(fpath)
                removed += 1
                continue
            if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            if not validate_image(fpath):
                os.remove(fpath)
                removed += 1
    print(f"[INFO] 移除 {removed} 个无效文件")


def merge_web_images(web_dir: str = WEB_DIR, target_dir: str = DATA_DIR):
    """将网络爬取的图片合并到主数据集"""
    if not os.path.isdir(web_dir):
        print(f"[WARN] 网络图片目录不存在: {web_dir}")
        return

    print("[INFO] 合并网络图片到主数据集...")
    merged = 0
    for folder in FRUIT_FOLDERS:
        web_folder = os.path.join(web_dir, folder)
        target_folder = os.path.join(target_dir, folder)

        if not os.path.isdir(web_folder):
            continue

        os.makedirs(target_folder, exist_ok=True)

        for fname in os.listdir(web_folder):
            src = os.path.join(web_folder, fname)
            if not validate_image(src):
                continue
            # 避免重名
            dst_name = f"web_{fname}"
            dst = os.path.join(target_folder, dst_name)
            shutil.copy2(src, dst)
            merged += 1

        # 去重 (基于文件内容hash)
        seen = set()
        dup_removed = 0
        for fname in os.listdir(target_folder):
            fpath = os.path.join(target_folder, fname)
            try:
                with open(fpath, "rb") as f:
                    fhash = hash(f.read())
            except Exception:
                continue
            if fhash in seen:
                os.remove(fpath)
                dup_removed += 1
            else:
                seen.add(fhash)

        if dup_removed:
            print(f"  {folder}: 去重 {dup_removed} 张")

    print(f"[INFO] 合并 {merged} 张网络图片")


def balance_dataset(data_dir: str = DATA_DIR):
    """下采样过多样本，使各类别均衡"""
    counts = {}
    for folder in FRUIT_FOLDERS:
        folder_path = os.path.join(data_dir, folder)
        if os.path.isdir(folder_path):
            n = len([f for f in os.listdir(folder_path)
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))])
            counts[folder] = n

    if not counts:
        print("[ERROR] 数据集中无有效图片！")
        return

    min_count = min(counts.values())
    max_count = max(counts.values())

    print(f"[INFO] 各类别图片数: {min_count} ~ {max_count}")

    # 如果最小类别不足，不删除
    if min_count < 50:
        print(f"[WARN] 最少类别仅 {min_count} 张，取消下采样")
        return

    # 下采样到中位数附近
    target = max(min_count, min(max_count, TARGET_PER_CLASS))

    for folder, count in counts.items():
        if count <= target:
            continue
        folder_path = os.path.join(data_dir, folder)
        images = [f for f in os.listdir(folder_path)
                  if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        random.shuffle(images)
        to_remove = images[target:]
        for fname in to_remove:
            os.remove(os.path.join(folder_path, fname))
        print(f"  {folder}: {count} → {target} (下采样)")

    print("[INFO] 数据集均衡完成")


def print_summary(data_dir: str = DATA_DIR):
    """打印数据集摘要"""
    print(f"\n{'='*55}")
    print(f"  📊 数据集统计摘要")
    print(f"{'='*55}")
    print(f"  数据目录: {data_dir}\n")

    total = 0
    for folder in FRUIT_FOLDERS:
        folder_path = os.path.join(data_dir, folder)
        if os.path.isdir(folder_path):
            n = len([f for f in os.listdir(folder_path)
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))])
            bar = "█" * (n // 5) + "░" * (20 - n // 5)
            print(f"  {folder:15s}  {bar}  {n:4d}")
            total += n
        else:
            print(f"  {folder:15s}  [目录不存在]")

    print(f"  {'─'*42}")
    print(f"  {'总计':15s}  {'':20s}  {total:4d}")
    print(f"{'='*55}\n")

    # 数据划分参考
    train = int(total * 0.70)
    val = int(total * 0.15)
    test = total - train - val
    print(f"  建议划分: Train {train} | Val {val} | Test {test}")
    print(f"  类别数: {len(FRUIT_FOLDERS)} | 每类平均: {total//len(FRUIT_FOLDERS)} 张\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="数据整理与预处理")
    parser.add_argument("--merge", action="store_true", help="合并网络图片")
    parser.add_argument("--clean", action="store_true", help="清理无效图片")
    parser.add_argument("--balance", action="store_true", help="均衡数据集")
    parser.add_argument("--all", action="store_true", help="执行全部步骤")
    args = parser.parse_args()

    if args.all or args.clean:
        clean_dataset(DATA_DIR)
    if args.all or args.merge:
        merge_web_images(WEB_DIR, DATA_DIR)
    if args.all or args.balance:
        balance_dataset(DATA_DIR)

    print_summary(DATA_DIR)
