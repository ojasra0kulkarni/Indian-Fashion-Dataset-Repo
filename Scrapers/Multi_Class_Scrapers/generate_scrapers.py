import os

CLASSES = {
    "blouse": ["women blouse", "designer blouse", "saree blouse", "readymade blouse"],
    "crop_top": ["crop top women", "designer crop top", "casual crop top"],
    "kurta": ["kurta men", "kurta women", "cotton kurta"],
    "kurta_set": ["kurta set women", "kurta suit set"],
    "saree": ["saree women", "silk saree", "cotton saree", "party wear saree"],
    "lehenga_set": ["lehenga choli women", "bridal lehenga", "party wear lehenga"],
    "anarkali": ["anarkali suit women", "anarkali dress", "cotton anarkali"],
    "salwar": ["salwar kameez women", "salwar suit"],
    "churidar": ["churidar suit women", "churidar set"],
    "palazzo": ["palazzo pants women", "palazzo suit"],
    "dhoti": ["dhoti pants men", "dhoti kurta men", "dhoti pants women"],
    "lungi": ["lungi men", "cotton lungi"],
    "nehru_jacket": ["nehru jacket men", "ethnic jacket men"],
    "sherwani": ["sherwani men", "wedding sherwani"],
    "indo_western_gown": ["indo western gown women", "indo western dress"]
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

CLASS_NAME = "{class_name}"
QUERIES = {queries}
TARGET_DOWNLOADS = 1500
MAX_THREADS = 5

# Directories
SCRAPED_DIR = os.path.join("scraped", CLASS_NAME)
LOG_DIR = "logs"

os.makedirs(SCRAPED_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Setup Logging
logging.basicConfig(
    filename=os.path.join(LOG_DIR, f"{{CLASS_NAME}}.log"),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

HEADERS = {{
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}}

def get_hash(content):
    return hashlib.md5(content).hexdigest()

def download_image(url, img_hash_set, counter, lock):
    try:
        # Polite scraping delay (1-3 seconds)
        time.sleep(random.uniform(1, 3))
        
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            return False
            
        content = resp.content
        # Skip small images (<10KB)
        if len(content) < 10240:
            return False
            
        img_hash = get_hash(content)
        
        # Thread-safe duplicate check and counter increment
        with lock:
            if img_hash in img_hash_set:
                return False
            img_hash_set.add(img_hash)
            counter[0] += 1
            current = counter[0]
            
        # Save strictly as .jpg
        filename = f"{{CLASS_NAME}}_{{img_hash[:10]}}.jpg"
        filepath = os.path.join(SCRAPED_DIR, filename)
        
        with open(filepath, 'wb') as f:
            f.write(content)
            
        msg = f"[{{CLASS_NAME}}] SUCCESS: Downloaded image #{{current}} | URL: {{url[:60]}}..."
        print(msg)
        logging.info(msg)
                
        return True
    except Exception as e:
        err_msg = f"[{{CLASS_NAME}}] ERROR: Failed to download {{url[:60]}}... | Reason: {{e}}"
        print(err_msg)
        logging.error(err_msg)
        return False

def scrape_class():
    print(f"=====================================")
    print(f" Starting scraper for: {{CLASS_NAME}} ")
    print(f"=====================================")
    logging.info(f"Starting scraper for {{CLASS_NAME}}")
    
    img_hash_set = set()
    counter = [0]
    lock = threading.Lock()
    
    # Load existing hashes to prevent duplicates on restart
    print(f"Pre-loading existing images for deduplication...")
    for file in os.listdir(SCRAPED_DIR):
        if file.lower().endswith(('.jpg', '.jpeg', '.png')):
            try:
                with open(os.path.join(SCRAPED_DIR, file), 'rb') as f:
                    img_hash_set.add(get_hash(f.read()))
            except: pass
            
    counter[0] = len(img_hash_set)
    print(f"Loaded {{counter[0]}} existing images.")
    logging.info(f"Loaded {{counter[0]}} existing images.")
    
    if counter[0] >= TARGET_DOWNLOADS:
        print(f"Target of {{TARGET_DOWNLOADS}} already reached. Exiting.")
        return

    image_urls = set()
    print("Discovering image URLs...")
    
    for query in QUERIES:
        for page in range(1, 26):  # Fetch up to 25 pages per query
            sources = [
                ("Amazon", f"https://www.amazon.in/s?k={{query.replace(' ', '+')}}&page={{page}}"),
                ("Flipkart", f"https://www.flipkart.com/search?q={{query.replace(' ', '+')}}&page={{page}}"),
                ("Ajio", f"https://www.ajio.com/search/?text={{query.replace(' ', '%20')}}"),
                ("Myntra", f"https://www.myntra.com/{{query.replace(' ', '-')}}")
            ]
            
            for site_name, src in sources:
                try:
                    if page == 1 or site_name in ["Amazon", "Flipkart"]: 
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
                    
            if len(image_urls) >= TARGET_DOWNLOADS * 2: # Get plenty of buffer
                break
                
    print(f"Discovered {{len(image_urls)}} potential image URLs. Starting ThreadPool (Max {{MAX_THREADS}})...")
    logging.info(f"Discovered {{len(image_urls)}} potential image URLs.")
    
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = []
        for url in image_urls:
            if counter[0] >= TARGET_DOWNLOADS:
                break
            futures.append(executor.submit(download_image, url, img_hash_set, counter, lock))
            
        for future in as_completed(futures):
            if counter[0] >= TARGET_DOWNLOADS:
                break
                
    print(f"Finished scraping {{CLASS_NAME}}. Final count: {{counter[0]}}")
    logging.info(f"Finished scraping {{CLASS_NAME}}. Final count: {{counter[0]}}")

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
