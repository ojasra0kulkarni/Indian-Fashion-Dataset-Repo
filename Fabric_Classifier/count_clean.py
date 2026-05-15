import os
base = r"o:\Antigravity_Projects\Clothes_Classification\dataset_clean_raw"
for cls in os.listdir(base):
    cls_path = os.path.join(base, cls)
    if os.path.isdir(cls_path) and not cls.endswith("_temp"):
        images = [f for f in os.listdir(cls_path) if f.endswith('.jpg')]
        print(f"{cls}: {len(images)} clean images")
