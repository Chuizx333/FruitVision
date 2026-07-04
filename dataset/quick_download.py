"""
快速数据集下载 — 使用 Bing Image Downloader 轻量下载
每种水果 ~30 张，总计 ~450 张，5-10 分钟完成
"""
import os
import sys
import shutil
from pathlib import Path

# 添加父目录到 path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bing_image_downloader import downloader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits_web")

# 15种水果 — 每种1个搜索词，快速下载
FRUITS = {
    "apple": "fresh apple fruit white background",
    "banana": "banana fruit white background",
    "orange": "orange fruit whole white background",
    "grape": "grapes fruit bunch white background",
    "watermelon": "whole watermelon fruit white background",
    "strawberry": "fresh strawberry fruit white background",
    "mango": "ripe mango fruit white background",
    "pineapple": "whole pineapple fruit white background",
    "blueberry": "blueberries fruit white background",
    "peach": "fresh peach fruit white background",
    "cherry": "fresh cherries fruit white background",
    "lemon": "lemon fruit white background",
    "pear": "pear fruit white background",
    "kiwi": "kiwi fruit whole white background",
    "dragonfruit": "dragon fruit whole white background",
}

TARGET_PER_CLASS = 30  # 每类目标数量


def download_fruit(fruit_name: str, query: str, target_dir: str, limit: int = 40):
    """使用 bing_image_downloader 下载"""
    fruit_dir = os.path.join(target_dir, fruit_name)
    os.makedirs(fruit_dir, exist_ok=True)

    try:
        # bing downloader 会把图片放到 output_dir/query/ 下
        temp_output = os.path.join(target_dir, "_bing_temp")
        os.makedirs(temp_output, exist_ok=True)

        downloader.download(
            query,
            limit=limit,
            output_dir=temp_output,
            adult_filter_off=True,
            force_replace=False,
            timeout=8,
            verbose=False,
        )

        # 移动图片到目标文件夹
        temp_query_dir = os.path.join(temp_output, query)
        if os.path.exists(temp_query_dir):
            count = 0
            for fname in os.listdir(temp_query_dir):
                if count >= TARGET_PER_CLASS:
                    break
                src = os.path.join(temp_query_dir, fname)
                if os.path.getsize(src) < 1024:  # 跳过小于1KB的无效图
                    os.remove(src)
                    continue
                dst = os.path.join(fruit_dir, f"bing_{count:03d}.jpg")
                shutil.move(src, dst)
                count += 1

            # 清理临时目录
            shutil.rmtree(temp_output, ignore_errors=True)
            return count
        else:
            return 0

    except Exception as e:
        print(f"  [ERROR] {fruit_name}: {e}")
        return 0


def main():
    print("=" * 55)
    print("  快速水果数据集下载器 (Bing)")
    print("=" * 55)
    print(f"  目标: 每种 {TARGET_PER_CLASS} 张 x {len(FRUITS)} 种水果")
    print(f"  预计总图片: {TARGET_PER_CLASS * len(FRUITS)} 张")
    print()

    total = 0
    for i, (fruit_name, query) in enumerate(FRUITS.items(), 1):
        print(f"[{i:2d}/{len(FRUITS)}] {fruit_name:15s} ... ", end="", flush=True)
        n = download_fruit(fruit_name, query, DATA_DIR, limit=50)
        print(f"{n:3d} 张")
        total += n

    print()
    print("=" * 55)
    print(f"  总计下载: {total} 张图片")
    print(f"  保存位置: {DATA_DIR}")
    print("=" * 55)

    # 统计每类数量
    print()
    for fruit_name in FRUITS:
        folder = os.path.join(DATA_DIR, fruit_name)
        if os.path.isdir(folder):
            n = len([f for f in os.listdir(folder) if f.endswith((".jpg", ".jpeg", ".png"))])
            bar = "█" * (n // 2) + "░" * (15 - n // 2)
            print(f"  {fruit_name:15s}  {bar}  {n:3d}")


if __name__ == "__main__":
    main()
