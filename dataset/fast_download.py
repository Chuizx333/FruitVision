"""
快速数据集下载器 — 多线程 Bing 图片下载
每种水果 50 张，15 类并行下载，~5-10 分钟完成
"""
import os
import sys
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from bing_image_downloader import downloader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits")
os.makedirs(DATA_DIR, exist_ok=True)

# 15种水果 — 每类1个精准搜索词
FRUITS = [
    ("apple", "fresh red apple fruit whole"),
    ("banana", "yellow banana fruit whole"),
    ("orange", "whole orange citrus fruit"),
    ("grape", "grape fruit bunch vine"),
    ("watermelon", "whole watermelon fruit"),
    ("strawberry", "fresh strawberry fruit red"),
    ("mango", "ripe yellow mango fruit whole"),
    ("pineapple", "whole pineapple tropical fruit"),
    ("blueberry", "blueberry fruit fresh"),
    ("peach", "fresh peach fruit whole"),
    ("cherry", "fresh cherry fruit sweet"),
    ("lemon", "whole lemon citrus fruit yellow"),
    ("pear", "green pear fruit whole"),
    ("kiwi", "whole kiwi fruit green"),
    ("dragonfruit", "dragon fruit pitaya whole"),
]

TARGET = 50  # 每类目标张数
MAX_WORKERS = 5  # 并行下载数


def download_one(fruit_name: str, query: str) -> int:
    """下载一种水果的图片"""
    fruit_dir = os.path.join(DATA_DIR, fruit_name)
    os.makedirs(fruit_dir, exist_ok=True)

    # 使用独立临时目录避免冲突
    temp_dir = os.path.join(DATA_DIR, f"_temp_{fruit_name}")
    os.makedirs(temp_dir, exist_ok=True)

    try:
        downloader.download(
            query,
            limit=TARGET + 15,  # 多下一些防止无效图
            output_dir=temp_dir,
            adult_filter_off=True,
            force_replace=False,
            timeout=6,
            verbose=False,
        )

        # 移动图片
        src_dir = os.path.join(temp_dir, query)
        if os.path.exists(src_dir):
            count = 0
            for fname in sorted(os.listdir(src_dir)):
                if count >= TARGET:
                    break
                src = os.path.join(src_dir, fname)
                if os.path.getsize(src) < 2048:  # 跳过 <2KB 的无效图
                    os.remove(src)
                    continue
                dst = os.path.join(fruit_dir, f"bing_{count:03d}.jpg")
                shutil.move(src, dst)
                count += 1
            return count
        return 0

    except Exception as e:
        return 0
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main():
    print("=" * 55)
    print("  FruitVision 快速数据集下载器 (多线程Bing)")
    print(f"  目标: 每种 {TARGET} 张 x 15 种 = {TARGET*15} 张")
    print(f"  并行线程: {MAX_WORKERS}")
    print("=" * 55)
    print()

    total = 0
    t0 = time.time()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(download_one, name, query): name
            for name, query in FRUITS
        }

        for i, future in enumerate(as_completed(futures), 1):
            name = futures[future]
            n = future.result()
            total += n
            pct = total / (TARGET * len(FRUITS)) * 100
            elapsed = time.time() - t0
            print(f"  [{i:2d}/15] {name:15s} → {n:3d} 张  |  "
                  f"累计 {total:4d}  ({pct:.0f}%)  |  {elapsed:.0f}s")

    elapsed = time.time() - t0
    print(f"\n{'='*55}")
    print(f"  总计: {total} 张  |  耗时: {elapsed:.0f}s ({elapsed/60:.1f}min)")
    print(f"  保存: {DATA_DIR}")
    print(f"{'='*55}")

    # 统计
    print()
    for name, _ in FRUITS:
        folder = os.path.join(DATA_DIR, name)
        n = len([f for f in os.listdir(folder)
                 if f.lower().endswith((".jpg", ".jpeg", ".png"))]) if os.path.isdir(folder) else 0
        bar = "█" * (n // 5) + "░" * (10 - n // 5)
        print(f"  {name:15s}  [{bar}]  {n:3d}")

    print(f"\n[DONE] 数据集准备完成！")


if __name__ == "__main__":
    main()
