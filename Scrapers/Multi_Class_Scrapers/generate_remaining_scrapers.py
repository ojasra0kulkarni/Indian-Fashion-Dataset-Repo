import os

CLASSES = {
    "tshirt_polo": [
        "polo tshirt men collar", "collared polo tshirt", "polo tshirt casual", "polo tshirt slim fit",
        "mens polo shirts", "branded polo tshirts for men", "classic polo t-shirt", "solid polo neck t-shirt"
    ],
    "shirt_formal": [
        "formal shirt men office", "office wear formal shirt", "slim fit formal shirt",
        "mens formal shirts for wedding", "plain formal shirts for men", "branded formal shirts"
    ],
    "sherwani": [
        "mens sherwani wedding", "embroidered sherwani men", "indian groom sherwani", "royal sherwani",
        "wedding sherwani for groom", "designer sherwani for men", "jodhpuri sherwani"
    ],
    "indo_western_gown": [
        "indo western gown women ethnic", "ethnic fusion gown", "indian indo western gown", "bridal indo western gown",
        "party wear indo western gown", "designer ethnic gown for women", "reception gown ethnic"
    ],
    "footwear_sneakers": [
        "sneakers men", "sneakers women", "casual sneakers", "sports sneakers",
        "white sneakers for men", "high top sneakers", "running sneakers men"
    ],
    "footwear_formal": [
        "formal shoes men", "oxford shoes", "derby shoes", "leather formal shoes",
        "brogue shoes men", "black formal shoes", "lace up formal shoes"
    ],
    "footwear_sandals": [
        "sandals men", "sandals women", "casual sandals",
        "leather sandals for men", "flat sandals for women", "strap sandals"
    ],
    "footwear_ethnic": [
        "jutti mojari kolhapuri", "ethnic footwear india", "traditional jutti men women",
        "mens mojari for sherwani", "punjabi jutti for women", "kolhapuri chappal"
    ],
    "watch": [
        "wrist watch men", "wrist watch women", "analog watch", "digital watch",
        "leather strap watch", "metal chain watch", "smart watch casual"
    ],
    "belt": [
        "leather belt men", "belt women", "casual belt",
        "formal leather belt", "branded belts for men", "reversible belt"
    ],
    "tie": [
        "neck tie men", "silk tie", "formal tie",
        "printed tie for men", "solid color necktie", "wedding tie"
    ],
    "bag": [
        "handbag women", "backpack", "sling bag", "tote bag",
        "leather handbag", "laptop backpack", "travel duffel bag"
    ],
    "sunglasses": [
        "sunglasses men", "sunglasses women", "aviator sunglasses", "wayfarer sunglasses",
        "polarized sunglasses", "round sunglasses", "uv protection sunglasses"
    ],
    "kurta_set": [
        "kurta set women", "kurta suit set", "kurta palazzo set", "kurta with dupatta set",
        "designer kurta set", "ethnic kurta set for women", "cotton kurta set"
    ]
}

TEMPLATE = """\
import os
import time
import random
import hashlib
import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from bs4 import BeautifulSoup
from pathlib import Path

CLASS_NAME = "{class_name}"
QUERIES = {queries}
TARGET_DOWNLOADS = 2500
MIN_DOWNLOADS = 2000
MAX_THREADS = 5

# Directories
SCRAPED_DIR = Path("scraped") / CLASS_NAME
LOG_DIR = Path("logs")

SCRAPED_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Setup Logging
logging.basicConfig(
    filename=LOG_DIR / f"{{CLASS_NAME}}.log",
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

HEADERS = {{
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}}

def get_hash(content):
    return hashlib.md5(content).hexdigest()

def download_image(url, img_hash_set, stats, lock):
    try:
        # Polite scraping delay (0.5 - 1.5 seconds)
        time.sleep(random.uniform(0.5, 1.5))
        
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            with lock: stats["failed"] += 1
            return False
            
        content = resp.content
        # Skip small images (<10KB)
        if len(content) < 10240:
            with lock: stats["skipped"] += 1
            return False
            
        img_hash = get_hash(content)
        
        # Thread-safe duplicate check and counter increment
        with lock:
            if img_hash in img_hash_set:
                stats["duplicates"] += 1
                return False
            img_hash_set.add(img_hash)
            stats["downloaded"] += 1
            current = stats["downloaded"]
            
        # Save strictly as .jpg
        filename = f"{{CLASS_NAME}}_{{img_hash[:10]}}.jpg"
        filepath = SCRAPED_DIR / filename
        
        with open(filepath, 'wb') as f:
            f.write(content)
            
        if current % 50 == 0:
            msg = f"[{{CLASS_NAME}}] Progress: Downloaded image #{{current}}"
            print(msg)
            logging.info(msg)
                
        return True
    except requests.exceptions.RequestException as e:
        with lock: stats["failed"] += 1
        err_msg = f"[{{CLASS_NAME}}] ERROR: Failed to download {{url[:60]}}... | Reason: {{e}}"
        logging.error(err_msg)
        return False
    except Exception as e:
        with lock: stats["failed"] += 1
        return False

def scrape_class():
    print(f"=====================================")
    print(f" Starting scraper for: {{CLASS_NAME}} ")
    print(f"=====================================")
    logging.info(f"Starting scraper for {{CLASS_NAME}}")
    
    img_hash_set = set()
    stats = {{"downloaded": 0, "skipped": 0, "duplicates": 0, "failed": 0}}
    lock = threading.Lock()
    
    # Load existing hashes to prevent duplicates on restart
    print(f"Pre-loading existing images for deduplication...")
    for file in SCRAPED_DIR.iterdir():
        if file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            try:
                with open(file, 'rb') as f:
                    img_hash_set.add(get_hash(f.read()))
            except: pass
            
    stats["downloaded"] = len(img_hash_set)
    print(f"Loaded {{stats['downloaded']}} existing images.")
    logging.info(f"Loaded {{stats['downloaded']}} existing images.")
    
    if stats["downloaded"] >= TARGET_DOWNLOADS:
        print(f"Target of {{TARGET_DOWNLOADS}} already reached. Exiting.")
        return

    image_urls = set()
    print("Discovering image URLs...")
    
    for query in QUERIES:
        for page in range(1, 51):  # Fetch up to 50 pages per query
            sources = [
                ("Amazon", f"https://www.amazon.in/s?k={{query.replace(' ', '+')}}&page={{page}}"),
                ("Flipkart", f"https://www.flipkart.com/search?q={{query.replace(' ', '+')}}&page={{page}}"),
                ("Snapdeal", f"https://www.snapdeal.com/search?keyword={{query.replace(' ', '+')}}&sort=rlvncy"),
                ("Ajio", f"https://www.ajio.com/search/?text={{query.replace(' ', '%20')}}"),
                ("Myntra", f"https://www.myntra.com/{{query.replace(' ', '-')}}?p={{page}}")
            ]
            
            for site_name, src in sources:
                try:
                    if page == 1 or site_name in ["Amazon", "Flipkart", "Myntra"]: 
                        print(f"  [DISCOVERY] Searching {{site_name}} (Page {{page}}) for '{{query}}'...")
                        resp = requests.get(src, headers=HEADERS, timeout=10)
                        soup = BeautifulSoup(resp.content, 'html.parser')
                        for img in soup.find_all('img'):
                            img_url = img.get('src') or img.get('data-src') or img.get('data-original')
                            if img_url and img_url.startswith('http'):
                                # Basic noise filtering
                                if not any(noise in img_url.lower() for noise in ['logo', 'icon', 'sprite', 'pixel', 'gif', 'svg']):
                                    image_urls.add(img_url)
                except Exception as e:
                    logging.error(f"Failed to fetch page {{src}}: {{e}}")
                    
            if len(image_urls) >= TARGET_DOWNLOADS * 2.5: # Buffer
                break
                
    print(f"Discovered {{len(image_urls)}} potential image URLs. Starting ThreadPool (Max {{MAX_THREADS}})...")
    logging.info(f"Discovered {{len(image_urls)}} potential image URLs.")
    
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = []
        for url in image_urls:
            if stats["downloaded"] >= TARGET_DOWNLOADS:
                break
            futures.append(executor.submit(download_image, url, img_hash_set, stats, lock))
            
        for future in as_completed(futures):
            if stats["downloaded"] >= TARGET_DOWNLOADS:
                break
                
    print("\\n================ FINAL REPORT ================")
    print(f"Class: {{CLASS_NAME}}")
    print(f"Total Downloaded (Valid): {{stats['downloaded']}}")
    print(f"Total Skipped (<10KB): {{stats['skipped']}}")
    print(f"Duplicates Removed: {{stats['duplicates']}}")
    print(f"Failed Downloads: {{stats['failed']}}")
    
    if stats['downloaded'] >= TARGET_DOWNLOADS:
        print(f"Status: SUCCESS - Full target ({{TARGET_DOWNLOADS}}) achieved.")
    elif stats['downloaded'] >= MIN_DOWNLOADS:
        print(f"Status: PARTIAL SUCCESS - Minimum target ({{MIN_DOWNLOADS}}) achieved, but short of full target.")
    else:
        print(f"Status: FAILED - Short of minimum target ({{MIN_DOWNLOADS}}).")
    print("==============================================")
    
    logging.info(f"Finished scraping {{CLASS_NAME}}. Final count: {{stats['downloaded']}}")

if __name__ == "__main__":
    scrape_class()
"""

# Ensure the output directory exists
os.makedirs("o:/Antigravity_Projects/Mega_Clothing_Project/scrapers", exist_ok=True)

for class_name, queries in CLASSES.items():
    script_content = TEMPLATE.format(class_name=class_name, queries=queries)
    with open(f"o:/Antigravity_Projects/Mega_Clothing_Project/scrapers/scrape_{class_name}.py", "w") as f:
        f.write(script_content)

print(f"Successfully generated {len(CLASSES)} scripts in the 'scrapers/' directory.")
