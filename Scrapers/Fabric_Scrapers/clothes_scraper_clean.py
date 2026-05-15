# =========================
# FABRIC DATA PIPELINE (CLEAN - NO WATERMARKS)
# =========================

import os
import time
import requests
import shutil
import logging
from PIL import Image
from io import BytesIO
from tqdm import tqdm
import imagehash
from sklearn.model_selection import train_test_split
from icrawler.builtin import BingImageCrawler
from icrawler import ImageDownloader

# Disable icrawler logging to keep output clean
logging.getLogger('icrawler').setLevel(logging.ERROR)

# -------------------------
# CONFIG
# -------------------------
HEADERS = {"User-Agent": "Mozilla/5.0"}

CLASSES = {
    "denim": [
        "denim texture macro", "denim fabric close up weave", "blue denim twill texture",
        "denim fabric background", "blue jeans texture", "stonewash denim texture",
        "black denim fabric close up", "denim clothing material", "rugged denim texture",
        "raw denim fabric", "denim jeans surface", "textile denim pattern"
    ],
    "wool": [
        "wool fabric texture macro", "wool sweater fuzzy close up", "knit wool texture detail",
        "merino wool texture", "cashmere wool close up", "woolen textile surface",
        "tweed fabric texture", "knitted wool background", "wool yarn texture",
        "thick wool fabric", "wool blanket texture", "felted wool surface"
    ],
    "leather": [
        "leather texture close up grain", "leather surface pores macro", "brown leather wrinkles texture",
        "natural leather texture", "synthetic leather material", "black leather grain macro",
        "faux leather surface", "leather hide close up", "genuine leather texture",
        "leather sofa material", "textured leather background", "cowhide leather macro"
    ],
    "silk": [
        "silk fabric shiny texture", "silk folds close up", "smooth silk satin texture",
        "silk textile background", "satin fabric texture", "silk material folds",
        "charmeuse silk close up", "shiny fabric texture", "silk ribbon texture",
        "white silk fabric", "silk surface macro", "elegant silk texture"
    ]
}

MAX_IMAGES_PER_CLASS = 500
MIN_SIZE = 100
IMG_SIZE = (224, 224)

BASE_DIR = "dataset_clean_raw"
FINAL_DIR = "dataset_clean_final"

# -------------------------
# CUSTOM DOWNLOADER
# -------------------------
class NoWatermarkDownloader(ImageDownloader):
    def get_filename(self, task, default_ext):
        url = task['file_url'].lower()
        stock_domains = [
            'shutterstock', 'alamy', 'dreamstime', 'depositphotos', 
            '123rf', 'istock', 'freepik', 'getty', 'ftcdn', 'stock',
            'pond5', 'adobe', 'vecteezy', 'picfair', 'envato'
        ]
        if any(domain in url for domain in stock_domains):
            return None # Skip saving this file
        return super().get_filename(task, default_ext)
        
    def download(self, task, default_ext, timeout=5, max_retry=3, overwrite=False, **kwargs):
        url = task['file_url'].lower()
        stock_domains = [
            'shutterstock', 'alamy', 'dreamstime', 'depositphotos', 
            '123rf', 'istock', 'freepik', 'getty', 'ftcdn', 'stock',
            'pond5', 'adobe', 'vecteezy', 'picfair', 'envato'
        ]
        if any(domain in url for domain in stock_domains):
            # Tell icrawler we intentionally skipped it
            task['success'] = False
            return
            
        super().download(task, default_ext, timeout, max_retry, overwrite, **kwargs)


# -------------------------
# HASH DEDUP
# -------------------------
def is_duplicate(img, hashes, threshold=5):
    h = imagehash.phash(img)
    for existing in hashes:
        if abs(h - existing) < threshold:
            return True
    hashes.append(h)
    return False


# -------------------------
# MAIN SCRAPE + CLEAN
# -------------------------
def build_raw_dataset():
    os.makedirs(BASE_DIR, exist_ok=True)

    for cls, queries in CLASSES.items():
        print(f"\n--- {cls.upper()} ---")
        class_dir = os.path.join(BASE_DIR, cls)
        os.makedirs(class_dir, exist_ok=True)

        # Skip if already has enough images
        existing_count = len([f for f in os.listdir(class_dir) if f.endswith('.jpg')])
        if existing_count >= MAX_IMAGES_PER_CLASS:
            print(f"Already have {existing_count} images for {cls}. Skipping download.")
            continue

        # Load hashes of existing images to avoid duplicates on resume
        hashes = []
        existing_files = [f for f in os.listdir(class_dir) if f.endswith('.jpg')]
        if existing_files:
            print(f"Loading hashes for {len(existing_files)} existing images...")
            for existing_img_name in tqdm(existing_files):
                try:
                    with Image.open(os.path.join(class_dir, existing_img_name)) as existing_img:
                        hashes.append(imagehash.phash(existing_img))
                except:
                    continue

        count = len(existing_files)
        
        for i, query in enumerate(queries):
            if count >= MAX_IMAGES_PER_CLASS:
                break
                
            temp_dir = os.path.join(BASE_DIR, f"{cls}_temp_{i}")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                
            print(f"Searching for: {query}")
            os.makedirs(temp_dir, exist_ok=True)
            
            try:
                # Use our custom downloader!
                crawler = BingImageCrawler(downloader_cls=NoWatermarkDownloader, storage={'root_dir': temp_dir})
                # Request a larger batch since many will be filtered out
                crawler.crawl(keyword=query, max_num=250)
            except Exception as e:
                print(f"Crawler error for {query}: {e}")

            if not os.path.exists(temp_dir):
                continue
                
            temp_files = os.listdir(temp_dir)
            if not temp_files:
                try:
                    shutil.rmtree(temp_dir)
                except:
                    pass
                continue
                
            print(f"Processing {len(temp_files)} downloaded images for {query}...")
            for img_name in temp_files:
                if count >= MAX_IMAGES_PER_CLASS:
                    break
                
                img_path = os.path.join(temp_dir, img_name)
                try:
                    img = Image.open(img_path).convert("RGB")
                    if img.size[0] < MIN_SIZE or img.size[1] < MIN_SIZE:
                        continue
                    if is_duplicate(img, hashes):
                        continue
                        
                    img = img.resize(IMG_SIZE)
                    # Use absolute count for filename
                    save_path = os.path.join(class_dir, f"{count}.jpg")
                    img.save(save_path, "JPEG", quality=90)
                    count += 1
                except:
                    continue
            
            try:
                shutil.rmtree(temp_dir)
            except:
                pass

        print(f"Saved {count} unique images for {cls}")


# -------------------------
# TRAIN/VAL/TEST SPLIT
# -------------------------
def split_dataset():
    for split in ["train", "val", "test"]:
        for cls in CLASSES:
            os.makedirs(os.path.join(FINAL_DIR, split, cls), exist_ok=True)

    for cls in CLASSES:
        class_dir = os.path.join(BASE_DIR, cls)
        if not os.path.exists(class_dir):
            continue
            
        images = [f for f in os.listdir(class_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
        
        if len(images) < 10:
            print(f"Skipping {cls}: only {len(images)} images found (need at least 10 for split)")
            continue

        train, temp = train_test_split(images, test_size=0.2, random_state=42)
        val, test = train_test_split(temp, test_size=0.5, random_state=42)

        for split_name, split_data in zip(
            ["train", "val", "test"],
            [train, val, test]
        ):
            for img_name in split_data:
                src = os.path.join(class_dir, img_name)
                dst = os.path.join(FINAL_DIR, split_name, cls, img_name)
                shutil.copy(src, dst)

    print("\nDataset split complete.")


# -------------------------
# RUN PIPELINE
# -------------------------
if __name__ == "__main__":
    build_raw_dataset()
    split_dataset()
    print("\nDONE: dataset_clean_final ready.")
