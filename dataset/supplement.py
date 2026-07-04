"""补充下载 — 为数量不足的类别追加图片"""
import os, sys, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from bing_image_downloader import downloader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits")

# 检查各类别现有数量
FRUIT_QUERIES = [
    ("pear", ["green pear fruit fresh", "bartlett pear whole", "asian pear fruit"]),
    ("grape", ["red grapes bunch", "green grapes fruit", "black grapes vine"]),
    ("blueberry", ["blueberries fresh bowl", "wild blueberries fruit", "blueberry close up"]),
    ("lemon", ["fresh lemon whole", "yellow lemon citrus", "lemon fruit slice"]),
    ("orange", ["navel orange whole", "mandarin orange fruit", "fresh orange citrus"]),
    ("mango", ["fresh mango fruit", "yellow mango ripe", "mango tropical fruit"]),
    ("pineapple", ["fresh pineapple fruit", "pineapple tropical whole", "ripe pineapple"]),
    ("watermelon", ["watermelon whole fresh", "green watermelon fruit", "sliced watermelon"]),
    ("dragonfruit", ["red dragon fruit whole", "white pitaya fruit", "dragon fruit pink"]),
]

TARGET = 50

def supplement_one(name, queries):
    fruit_dir = os.path.join(DATA_DIR, name)
    existing = len([f for f in os.listdir(fruit_dir) if f.lower().endswith((".jpg",".jpeg",".png"))]) if os.path.isdir(fruit_dir) else 0
    if existing >= TARGET:
        return name, existing, 0

    need = TARGET - existing + 5
    temp_dir = os.path.join(DATA_DIR, f"_supp_{name}")
    os.makedirs(temp_dir, exist_ok=True)
    added = 0

    for q in queries:
        if existing + added >= TARGET:
            break
        try:
            downloader.download(q, limit=need, output_dir=temp_dir,
                                adult_filter_off=True, force_replace=False,
                                timeout=6, verbose=False)
            src_dir = os.path.join(temp_dir, q)
            if os.path.exists(src_dir):
                for fname in sorted(os.listdir(src_dir)):
                    if existing + added >= TARGET:
                        break
                    src = os.path.join(src_dir, fname)
                    if os.path.getsize(src) < 2048:
                        os.remove(src); continue
                    dst = os.path.join(fruit_dir, f"sup_{added:03d}.jpg")
                    shutil.move(src, dst)
                    added += 1
        except:
            pass

    shutil.rmtree(temp_dir, ignore_errors=True)
    return name, existing + added, added

print("Supplementing low-count classes...")
with ThreadPoolExecutor(max_workers=3) as ex:
    futures = {ex.submit(supplement_one, n, q): n for n, q in FRUIT_QUERIES}
    for f in as_completed(futures):
        name, total, added = f.result()
        print(f"  {name:15s} -> {total} (+{added})")

# Final summary
print("\nFinal dataset:")
total = 0
for d in sorted(os.listdir(DATA_DIR)):
    dp = os.path.join(DATA_DIR, d)
    if os.path.isdir(dp) and not d.startswith("_"):
        n = len([f for f in os.listdir(dp) if f.lower().endswith((".jpg",".jpeg",".png"))])
        print(f"  {d:15s}: {n:3d}")
        total += n
print(f"  {'TOTAL':15s}: {total}")
