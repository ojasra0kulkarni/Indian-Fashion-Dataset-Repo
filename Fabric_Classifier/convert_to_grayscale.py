import os
from PIL import Image

source_dir = r"o:\Antigravity_Projects\Clothes_Classification\dataset_merged_split"
dest_dir = r"o:\Antigravity_Projects\Clothes_Classification\dataset_merged_split_grayscale"

print("Starting grayscale conversion...")

total_files = 0
for root, dirs, files in os.walk(source_dir):
    # Determine the relative path to recreate in the destination
    rel_path = os.path.relpath(root, source_dir)
    target_path = os.path.join(dest_dir, rel_path)
    
    os.makedirs(target_path, exist_ok=True)
    
    for file in files:
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            src_file = os.path.join(root, file)
            dst_file = os.path.join(target_path, file)
            
            try:
                with Image.open(src_file) as img:
                    # Convert to grayscale
                    gray_img = img.convert('L')
                    gray_img.save(dst_file)
                total_files += 1
            except Exception as e:
                print(f"Error converting {src_file}: {e}")

print(f"\nConversion complete! {total_files} images saved to {dest_dir}")
