import os

BASE_DIR = r"o:\Antigravity_Projects\Clothes_Classification\dataset_raw"

if not os.path.exists(BASE_DIR):
    print(f"Directory {BASE_DIR} does not exist.")
else:
    for cls in os.listdir(BASE_DIR):
        cls_path = os.path.join(BASE_DIR, cls)
        if os.path.isdir(cls_path) and not cls.endswith("_temp"):
            images = [f for f in os.listdir(cls_path) if f.lower().endswith('.jpg')]
            print(f"{cls}: {len(images)} images")
