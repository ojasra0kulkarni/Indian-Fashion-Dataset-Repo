import os
from pathlib import Path

# Dataset Configuration
DATASET_PATH = Path(r"o:\Antigravity_Projects\Mega_Clothing_Project\consolidated_dataset")
REJECTED_PATH = Path(r"o:\Antigravity_Projects\Mega_Clothing_Project\rejected_images")

# App Configuration
HOST = "127.0.0.1"
PORT = 8000
DEBUG = True

# Ensure paths exist
os.makedirs(REJECTED_PATH, exist_ok=True)

CLASS_DESCRIPTIONS = {
    "tshirt_basic": {
        "definition": "Standard round or V-neck t-shirt without a collar.",
        "features": ["No collar", "Short or long sleeves", "Jersey fabric"],
        "mistakes": ["Often confused with tshirt_polo (which has a collar) or crop_tops."]
    },
    "tshirt_polo": {
        "definition": "T-shirt with a collar and typically a few buttons at the neck.",
        "features": ["Collar", "Placket with buttons", "Pique or jersey fabric"],
        "mistakes": ["Confused with basic t-shirts or casual shirts."]
    },
    "kurta": {
        "definition": "Loose collarless shirt worn in many regions of South Asia.",
        "features": ["Long length", "Side slits", "Collarless or Mandarin collar"],
        "mistakes": ["Confused with sherwani (heavier/structured) or long shirts."]
    },
    "dress": {
        "definition": "One-piece garment with a skirt of any length.",
        "features": ["Single piece", "Top and skirt combined"],
        "mistakes": ["Confused with anarkali (Indian style) or long tops."]
    },
    "anarkali": {
        "definition": "Indian ethnic dress featuring a long, frock-style top and slim-fit bottoms.",
        "features": ["Large flare from waist", "Ethnic embroidery", "Often silk/cotton"],
        "mistakes": ["Confused with western dresses or flared kurtas."]
    },
    "indo_western_gown": {
        "definition": "Floor-length gown combining Indian aesthetics with western silhouettes.",
        "features": ["Floor length", "Western cut", "Indian embellishments"],
        "mistakes": ["Often confused with regular dresses or sarees."]
    },
    "footwear_ethnic": {
        "definition": "Traditional Indian footwear like Juttis, Mojaris, or Kolhapuris.",
        "features": ["Handcrafted look", "Leather/Fabric", "Indian patterns"],
        "mistakes": ["Confused with regular sandals or formal shoes."]
    }
}
