"""
网络图片爬虫 — 从搜索引擎爬取真实水果图片补充数据集
使用 bing_image_downloader 或直接 URL 下载
"""
import os
import sys
import time
import hashlib
import urllib.request
import urllib.error
from pathlib import Path

# -------------------- 配置 --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits_web")

# 15种水果的中英文搜索关键词
FRUIT_SEARCH_TERMS = {
    "apple": ["apple fruit", "red apple fruit", "green apple fruit"],
    "banana": ["banana fruit", "yellow banana", "ripe banana"],
    "orange": ["orange fruit", "mandarin orange", "navel orange fruit"],
    "grape": ["grape fruit", "purple grapes", "green grapes bunch"],
    "watermelon": ["watermelon fruit", "whole watermelon", "sliced watermelon"],
    "strawberry": ["strawberry fruit", "fresh strawberry", "strawberry on table"],
    "mango": ["mango fruit", "ripe mango", "yellow mango"],
    "pineapple": ["pineapple fruit", "whole pineapple", "fresh pineapple"],
    "blueberry": ["blueberry fruit", "fresh blueberries", "blueberries bowl"],
    "peach": ["peach fruit", "fresh peach", "ripe peach"],
    "cherry": ["cherry fruit", "fresh cherries", "sweet cherries"],
    "lemon": ["lemon fruit", "fresh lemon", "yellow lemon"],
    "pear": ["pear fruit", "green pear", "fresh pear fruit"],
    "kiwi": ["kiwi fruit", "fresh kiwi", "sliced kiwi"],
    "dragonfruit": ["dragon fruit", "dragon fruit whole", "pitaya fruit"],
}


def download_with_bing(fruit_name: str, query: str, target_dir: str, limit: int = 30):
    """
    使用 bing_image_downloader 下载图片
    安装: pip install bing-image-downloader
    """
    try:
        from bing_image_downloader import downloader
    except ImportError:
        return 0

    try:
        downloader.download(
            query,
            limit=limit,
            output_dir=os.path.join(target_dir, "_temp"),
            adult_filter_off=True,
            force_replace=False,
            timeout=10,
            verbose=False,
        )
    except Exception as e:
        print(f"    [WARN] 下载失败 ({query}): {e}")
        return 0

    # 移动图片到目标文件夹
    temp_dir = os.path.join(target_dir, "_temp", query)
    fruit_dir = os.path.join(target_dir, fruit_name)
    os.makedirs(fruit_dir, exist_ok=True)

    count = 0
    if os.path.exists(temp_dir):
        for fname in os.listdir(temp_dir):
            src = os.path.join(temp_dir, fname)
            # 用 hash 重命名避免冲突
            with open(src, "rb") as f:
                fhash = hashlib.md5(f.read()).hexdigest()[:12]
            ext = os.path.splitext(fname)[1].lower()
            if ext not in (".jpg", ".jpeg", ".png"):
                ext = ".jpg"
            dst = os.path.join(fruit_dir, f"web_{fhash}{ext}")
            os.rename(src, dst)
            count += 1

        shutil.rmtree(temp_dir, ignore_errors=True)

    return count


def download_with_duckduckgo(fruit_name: str, query: str, target_dir: str, limit: int = 30):
    """
    使用 duckduckgo_search 下载图片 (备用方案)
    安装: pip install duckduckgo_search
    """
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        return 0

    fruit_dir = os.path.join(target_dir, fruit_name)
    os.makedirs(fruit_dir, exist_ok=True)

    count = 0
    try:
        with DDGS() as ddgs:
            results = ddgs.images(query, max_results=limit)
            for result in results:
                if count >= limit:
                    break
                img_url = result.get("image")
                if not img_url:
                    continue

                try:
                    req = urllib.request.Request(
                        img_url,
                        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                    )
                    with urllib.request.urlopen(req, timeout=10) as response:
                        data = response.read()
                        fhash = hashlib.md5(data).hexdigest()[:12]
                        ext = os.path.splitext(img_url.split("?")[0])[1]
                        if ext.lower() not in (".jpg", ".jpeg", ".png"):
                            ext = ".jpg"
                        fpath = os.path.join(fruit_dir, f"web_{fhash}{ext}")
                        with open(fpath, "wb") as f:
                            f.write(data)
                        count += 1
                except Exception:
                    continue
    except Exception as e:
        print(f"    [WARN] DDG 下载异常 ({query}): {e}")

    return count


def main():
    print("[INFO] 开始从网络爬取真实水果图片...")
    print(f"[INFO] 目标目录: {DATA_DIR}")
    print(f"[INFO] 每种水果目标: 30-50 张补充图片\n")

    total = 0
    for fruit_name, queries in FRUIT_SEARCH_TERMS.items():
        print(f"[{fruit_name}] 正在搜索...")
        fruit_total = 0

        for q in queries:
            # 优先尝试 DuckDuckGo (无需 API key)
            n = download_with_duckduckgo(fruit_name, q, DATA_DIR, limit=15)
            fruit_total += n
            time.sleep(1.5)  # 避免限流

            if fruit_total >= 50:
                break

        print(f"  → 下载 {fruit_total} 张")
        total += fruit_total

    print(f"\n[DONE] 总计下载 {total} 张网络图片")

    # 统计
    print(f"\n{'='*50}")
    for fruit_name in sorted(os.listdir(DATA_DIR)):
        folder = os.path.join(DATA_DIR, fruit_name)
        if os.path.isdir(folder):
            n = len([f for f in os.listdir(folder) if f.endswith((".jpg", ".jpeg", ".png"))])
            print(f"  {fruit_name:15s}: {n:4d} 张")


if __name__ == "__main__":
    import shutil
    main()
