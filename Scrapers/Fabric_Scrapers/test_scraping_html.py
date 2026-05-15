import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}

def fetch_image_urls(query):
    # Use the HTML-only version of DuckDuckGo
    url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
    print(f"Fetching: {url}")
    res = requests.get(url, headers=HEADERS)
    print(f"Status: {res.status_code}")
    soup = BeautifulSoup(res.text, "html.parser")
    # In the HTML version, images are in results
    imgs = soup.find_all("img")
    print(f"Found {len(imgs)} img tags")
    urls = []
    for img in imgs:
        src = img.get("src")
        if src and "external-content" in src:
            # DDG proxies images in the HTML version
            urls.append(src)
    
    print(f"Extracted {len(urls)} potential image URLs")
    for u in urls[:5]:
        print(f"  URL: {u}")
    return urls

fetch_image_urls("denim texture macro")
