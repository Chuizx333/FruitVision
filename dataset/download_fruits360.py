"""
数据集下载脚本 — 使用 Kaggle Fruits-360 数据集 + 网络爬虫补充
Fruits-360: https://www.kaggle.com/datasets/moltean/fruits
"""
import os
import sys
import shutil
import zipfile
import urllib.request
from pathlib import Path

# -------------------- 配置 --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits")

# 15种目标水果 (Fruits-360 中的类名映射)
TARGET_FRUITS = {
    "Apple Golden 1": "apple",
    "Banana": "banana",
    "Orange": "orange",
    "Grape Blue": "grape",
    "Watermelon": "watermelon",
    "Strawberry": "strawberry",
    "Mango": "mango",
    "Pineapple": "pineapple",
    "Blueberry": "blueberry",
    "Peach": "peach",
    "Cherry 1": "cherry",
    "Lemon": "lemon",
    "Pear": "pear",
    "Kiwi": "kiwi",
    "Dragon Fruit": "dragonfruit",
}

# Kaggle 数据集下载链接 (需要 kagglehub 或手动下载)
# 或者使用 kagglehub 库自动下载
FRUITS_360_DATASET = "moltean/fruits"


def download_with_kagglehub():
    """
    使用 kagglehub 下载 Fruits-360 数据集
    安装: pip install kagglehub
    """
    try:
        import kagglehub
    except ImportError:
        print("[ERROR] 请先安装 kagglehub: pip install kagglehub")
        print("[INFO] 或手动从 https://www.kaggle.com/datasets/moltean/fruits 下载")
        return None

    print("[INFO] 正在通过 kagglehub 下载 Fruits-360 数据集...")
    path = kagglehub.dataset_download(FRUITS_360_DATASET)
    print(f"[INFO] 数据集已下载至: {path}")
    return path


def organize_dataset(source_dir: str, target_dir: str = DATA_DIR):
    """
    从 Fruits-360 完整数据集中提取 15 种目标水果，整理为标准目录结构
    Fruits-360 结构:
        fruits-360_dataset/
            Training/
                Apple Golden 1/
                Banana/
                ...
            Test/
                Apple Golden 1/
                Banana/
                ...
    """
    os.makedirs(target_dir, exist_ok=True)

    # 查找 Training 目录
    train_dir = None
    for root, dirs, files in os.walk(source_dir):
        if os.path.basename(root) == "Training":
            train_dir = root
            break

    if train_dir is None:
        print(f"[ERROR] 未找到 Training 目录于 {source_dir}")
        print("[INFO] 请确保数据集目录包含 Training/ 子目录")
        return

    print(f"[INFO] 找到训练目录: {train_dir}")

    copied = 0
    for src_folder, dst_folder in TARGET_FRUITS.items():
        src_path = os.path.join(train_dir, src_folder)
        dst_path = os.path.join(target_dir, dst_folder)

        if not os.path.exists(src_path):
            # 尝试模糊匹配
            matched = None
            for item in os.listdir(train_dir):
                if src_folder.lower().split()[0] in item.lower():
                    matched = item
                    break
            if matched:
                src_path = os.path.join(train_dir, matched)
                print(f"[INFO] 模糊匹配: {src_folder} -> {matched}")
            else:
                print(f"[WARN] 未找到类别: {src_folder}")
                continue

        os.makedirs(dst_path, exist_ok=True)

        count = 0
        for img_file in os.listdir(src_path):
            if img_file.lower().endswith((".jpg", ".jpeg", ".png")):
                shutil.copy2(
                    os.path.join(src_path, img_file),
                    os.path.join(dst_path, img_file)
                )
                count += 1

        print(f"  {dst_folder}: {count} 张图片")
        copied += count

    print(f"\n[INFO] 总计复制 {copied} 张图片到 {target_dir}")

    # 打印统计
    print(f"\n{'='*50}")
    print("数据集统计:")
    total = 0
    for folder in sorted(os.listdir(target_dir)):
        folder_path = os.path.join(target_dir, folder)
        if os.path.isdir(folder_path):
            n = len([f for f in os.listdir(folder_path)
                     if f.lower().endswith((".jpg", ".jpeg", ".png"))])
            print(f"  {folder:15s}: {n:4d} 张")
            total += n
    print(f"  {'总计':15s}: {total:4d} 张")
    print(f"{'='*50}")


def augment_small_classes(target_dir: str = DATA_DIR, min_images: int = 100):
    """
    对图片数量不足的类别做离线数据增强补充
    """
    try:
        from PIL import Image, ImageEnhance, ImageOps
    except ImportError:
        print("[ERROR] 需要 Pillow 库")
        return

    for folder in os.listdir(target_dir):
        folder_path = os.path.join(target_dir, folder)
        if not os.path.isdir(folder_path):
            continue

        images = [f for f in os.listdir(folder_path)
                  if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        current = len(images)

        if current >= min_images:
            continue

        need = min_images - current
        print(f"[INFO] {folder}: {current} 张 → 需要补充 {need} 张")

        augment_count = 0
        for i, img_file in enumerate(images):
            if augment_count >= need:
                break
            img_path = os.path.join(folder_path, img_file)
            try:
                img = Image.open(img_path).convert("RGB")

                # 数据增强变体
                variants = [
                    ImageOps.mirror(img),                                    # 水平翻转
                    img.rotate(15, expand=True),                             # 旋转 +15°
                    img.rotate(-15, expand=True),                            # 旋转 -15°
                    ImageEnhance.Brightness(img).enhance(1.3),               # 提亮
                    ImageEnhance.Contrast(img).enhance(1.3),                 # 增强对比度
                ]

                for j, variant in enumerate(variants):
                    if augment_count >= need:
                        break
                    save_name = f"aug_{i}_{j}_{img_file}"
                    variant.save(os.path.join(folder_path, save_name))
                    augment_count += 1

            except Exception as e:
                print(f"  [WARN] {img_file}: {e}")

        new_count = len([f for f in os.listdir(folder_path)
                         if f.lower().endswith((".jpg", ".jpeg", ".png"))])
        print(f"  → 补充后: {new_count} 张")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="下载和整理水果数据集")
    parser.add_argument("--source", type=str, help="Fruits-360 数据集路径（已下载的情况）")
    parser.add_argument("--min_images", type=int, default=100, help="每类最少图片数")
    args = parser.parse_args()

    if args.source:
        source_path = args.source
    else:
        # 尝试通过 kagglehub 下载
        source_path = download_with_kagglehub()
        if source_path is None:
            print("\n[HELP] 请手动下载 Fruits-360 数据集:")
            print("  1. 访问 https://www.kaggle.com/datasets/moltean/fruits")
            print("  2. 下载 fruits-360_dataset.zip")
            print("  3. 解压后运行:")
            print(f"     python {__file__} --source <解压路径>")
            sys.exit(1)

    # 整理数据
    organize_dataset(source_path)

    # 补充不足的类别
    augment_small_classes(DATA_DIR, args.min_images)

    print("\n[DONE] 数据集准备完成！")
    print(f"数据目录: {DATA_DIR}")
