"""Final supplement + offline augmentation for classes below 50"""
import os, sys, shutil
from PIL import Image, ImageEnhance, ImageOps
from bing_image_downloader import downloader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "fruits")

# Quick Bing supplement for missing classes
SUPP = [
    ("apple", "red apple fruit whole fresh"),
    ("banana", "ripe banana fruit yellow"),
    ("cherry", "red cherries fruit sweet"),
    ("peach", "fresh peach fruit ripe"),
    ("strawberry", "fresh strawberries red fruit"),
]

TARGET = 50

for name, query in SUPP:
    fruit_dir = os.path.join(DATA_DIR, name)
    os.makedirs(fruit_dir, exist_ok=True)
    existing = len([f for f in os.listdir(fruit_dir) if f.lower().endswith((".jpg",".jpeg",".png"))])
    if existing >= TARGET:
        continue
    need = TARGET - existing + 10
    temp_dir = os.path.join(DATA_DIR, f"_fs_{name}")
    os.makedirs(temp_dir, exist_ok=True)
    try:
        downloader.download(query, limit=need, output_dir=temp_dir,
                            adult_filter_off=True, force_replace=False,
                            timeout=6, verbose=False)
        src_dir = os.path.join(temp_dir, query)
        if os.path.exists(src_dir):
            added = 0
            for fname in sorted(os.listdir(src_dir)):
                if existing + added >= TARGET: break
                src = os.path.join(src_dir, fname)
                if os.path.getsize(src) < 2048:
                    os.remove(src); continue
                dst = os.path.join(fruit_dir, f"fin_{added:03d}.jpg")
                shutil.move(src, dst)
                added += 1
            print(f"  {name}: +{added} (Bing)")
            existing += added
    except: pass
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    # Offline augmentation for remaining gap
    if existing < TARGET:
        gap = TARGET - existing
        images = [f for f in os.listdir(fruit_dir) if f.lower().endswith((".jpg",".jpeg",".png"))]
        aug_count = 0
        for i, img_file in enumerate(images):
            if aug_count >= gap: break
            try:
                img = Image.open(os.path.join(fruit_dir, img_file)).convert("RGB")
                variants = [
                    (ImageOps.mirror(img), "flip"),
                    (img.rotate(15, expand=True), "r15"),
                    (img.rotate(-15, expand=True), "r-15"),
                    (ImageEnhance.Brightness(img).enhance(1.25), "bri"),
                    (ImageEnhance.Contrast(img).enhance(1.25), "con"),
                ]
                for variant, tag in variants:
                    if aug_count >= gap: break
                    variant.save(os.path.join(fruit_dir, f"aug_{tag}_{i}_{img_file}"))
                    aug_count += 1
            except: pass
        if aug_count > 0:
            print(f"  {name}: +{aug_count} (augmentation)")

# Final summary
print("\nFinal:")
total = 0
for d in sorted(os.listdir(DATA_DIR)):
    dp = os.path.join(DATA_DIR, d)
    if os.path.isdir(dp) and not d.startswith("_"):
        n = len([f for f in os.listdir(dp) if f.lower().endswith((".jpg",".jpeg",".png"))])
        print(f"  {d:15s}: {n:3d}")
        total += n
print(f"  {'TOTAL':15s}: {total}")
