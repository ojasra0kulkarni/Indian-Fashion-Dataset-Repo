from fastapi import FastAPI, HTTPException, Body, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
import cv2
import numpy as np
from PIL import Image
import imagehash
from pathlib import Path
import config

app = FastAPI(title="Fashion Dataset Curation API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve dataset images
app.mount("/images", StaticFiles(directory=str(config.DATASET_PATH)), name="images")

# --- Models ---
class ImageInfo(BaseModel):
    filename: str
    class_name: str
    path: str
    url: str
    size: int
    resolution: str
    phash: Optional[str] = None

class MoveRequest(BaseModel):
    filename: str
    source_class: str
    dest_class: str

class CropRequest(BaseModel):
    filename: str
    class_name: str
    x: int
    y: int
    width: int
    height: int

# --- API Routes ---

@app.get("/api/classes")
def get_classes():
    classes = []
    for entry in os.scandir(config.DATASET_PATH):
        if entry.is_dir():
            count = len([f for f in os.listdir(entry.path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
            classes.append({
                "name": entry.name,
                "count": count,
                "description": config.CLASS_DESCRIPTIONS.get(entry.name, {"definition": "No description available."})
            })
    return sorted(classes, key=lambda x: x["name"])

@app.get("/api/images/{class_name}")
def get_class_images(class_name: str, limit: int = 100, offset: int = 0):
    class_path = config.DATASET_PATH / class_name
    if not class_path.exists():
        raise HTTPException(status_code=404, detail="Class not found")
    
    all_files = sorted([f for f in os.listdir(class_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
    paged_files = all_files[offset : offset + limit]
    
    images = []
    for filename in paged_files:
        file_path = class_path / filename
        stat = os.stat(file_path)
        
        # Get resolution (slow, maybe cache this in a real app)
        with Image.open(file_path) as img:
            resolution = f"{img.width}x{img.height}"
            
        images.append({
            "filename": filename,
            "class_name": class_name,
            "path": str(file_path),
            "url": f"/images/{class_name}/{filename}",
            "size": stat.st_size,
            "resolution": resolution
        })
    
    return {
        "total": len(all_files),
        "images": images
    }

@app.delete("/api/images/{class_name}/{filename}")
def delete_image(class_name: str, filename: str):
    file_path = config.DATASET_PATH / class_name / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Move to rejected instead of permanent delete for safety
    dest_path = config.REJECTED_PATH / f"{class_name}_{filename}"
    shutil.move(str(file_path), str(dest_path))
    return {"status": "success", "message": f"Moved to {config.REJECTED_PATH.name}"}

@app.post("/api/images/move")
def move_image(req: MoveRequest):
    src_path = config.DATASET_PATH / req.source_class / req.filename
    dest_dir = config.DATASET_PATH / req.dest_class
    dest_path = dest_dir / req.filename
    
    if not src_path.exists():
        raise HTTPException(status_code=404, detail="Source file not found")
    
    os.makedirs(dest_dir, exist_ok=True)
    shutil.move(str(src_path), str(dest_path))
    return {"status": "success"}

@app.post("/api/images/crop")
def crop_image(req: CropRequest):
    file_path = config.DATASET_PATH / req.class_name / req.filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Open and crop
    img = cv2.imread(str(file_path))
    if img is None:
        raise HTTPException(status_code=500, detail="Could not read image")
    
    cropped = img[req.y : req.y + req.height, req.x : req.x + req.width]
    cv2.imwrite(str(file_path), cropped) # Overwrite original
    
    return {"status": "success"}

@app.get("/api/stats")
def get_stats():
    total_images = 0
    class_stats = {}
    for entry in os.scandir(config.DATASET_PATH):
        if entry.is_dir():
            count = len([f for f in os.listdir(entry.path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
            class_stats[entry.name] = count
            total_images += count
            
    rejected_count = len(os.listdir(config.REJECTED_PATH)) if config.REJECTED_PATH.exists() else 0
    
    return {
        "total_images": total_images,
        "class_stats": class_stats,
        "rejected_count": rejected_count
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.HOST, port=config.PORT)
