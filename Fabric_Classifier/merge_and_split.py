import os
import shutil
import random
import hashlib
from pathlib import Path

# Configuration
base_dir = r"o:\Antigravity_Projects\Clothes_Classification"
output_dir = os.path.join(base_dir, "dataset_merged_split")
classes = ['denim', 'leather', 'silk', 'wool']
splits = {'train': 0.8, 'val': 0.1, 'test': 0.1}

def get_file_hash(filepath):
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            buf = f.read(65536)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(65536)
        return hasher.hexdigest()
    except Exception:
        return None

def main():
    # 1. Collect all images and deduplicate
    print("Collecting and deduplicating images...")
    class_images = {cls: [] for cls in classes}
    seen_hashes = set()
    
    # We want to skip the output directory if it exists
    skip_dirs = {output_dir.lower()}
    
    for root, dirs, files in os.walk(base_dir):
        # Filter out directories to skip
        dirs[:] = [d for d in dirs if os.path.join(root, d).lower() not in skip_dirs and d != ".git"]
        
        for file in files:
            if not file.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                continue
                
            filepath = os.path.join(root, file)
            path_lower = filepath.lower()
            
            # Determine class based on path
            assigned_cls = None
            for cls in classes:
                if cls in path_lower:
                    if assigned_cls is None:
                        assigned_cls = cls
                    else:
                        # Ambiguous (matches multiple classes), skip
                        assigned_cls = "ambiguous"
                        
            if assigned_cls in classes:
                file_hash = get_file_hash(filepath)
                if file_hash and file_hash not in seen_hashes:
                    seen_hashes.add(file_hash)
                    class_images[assigned_cls].append(filepath)

    # 2. Shuffle and split
    print("Splitting dataset...")
    for cls in classes:
        images = class_images[cls]
        random.shuffle(images)
        
        n_total = len(images)
        n_train = int(n_total * splits['train'])
        n_val = int(n_total * splits['val'])
        
        train_imgs = images[:n_train]
        val_imgs = images[n_train:n_train + n_val]
        test_imgs = images[n_train + n_val:]
        
        splits_dict = {
            'train': train_imgs,
            'val': val_imgs,
            'test': test_imgs
        }
        
        print(f"Class '{cls}': {n_total} unique images -> Train: {len(train_imgs)}, Val: {len(val_imgs)}, Test: {len(test_imgs)}")
        
        # 3. Copy files
        for split_name, split_imgs in splits_dict.items():
            split_dir = os.path.join(output_dir, split_name, cls)
            os.makedirs(split_dir, exist_ok=True)
            
            for i, img_path in enumerate(split_imgs):
                ext = Path(img_path).suffix
                new_filename = f"{cls}_{i+1:05d}{ext}"
                dest_path = os.path.join(split_dir, new_filename)
                shutil.copy2(img_path, dest_path)
                
    print(f"\nMerge and split complete! Data saved to: {output_dir}")

if __name__ == "__main__":
    main()
