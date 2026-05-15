import os
import imagehash
from PIL import Image
from typing import Dict, List
import config

def get_image_phash(file_path: str) -> str:
    try:
        with Image.open(file_path) as img:
            return str(imagehash.phash(img))
    except Exception as e:
        print(f"Error hashing {file_path}: {e}")
        return ""

def scan_for_duplicates(class_name: str) -> Dict[str, List[str]]:
    class_path = config.DATASET_PATH / class_name
    hashes = {}
    duplicates = {}
    
    for filename in os.listdir(class_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            path = class_path / filename
            h = get_image_phash(str(path))
            if h in hashes:
                if h not in duplicates:
                    duplicates[h] = [hashes[h]]
                duplicates[h].append(filename)
            else:
                hashes[h] = filename
                
    return duplicates
