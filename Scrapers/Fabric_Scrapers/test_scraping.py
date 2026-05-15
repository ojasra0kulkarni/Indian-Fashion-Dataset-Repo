import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}

def fetch_image_urls(query):
    url = f"https://duckduckgo.com/?q={quote(query)}&iax=images&ia=images"
    print(f"Fetching: {url}")
    res = requests.get(url, headers=HEADERS)
    print(f"Status: {res.status_code}")
    # print(f"Content snippet: {res.text[:500]}")
    soup = BeautifulSoup(res.text, "html.parser")
    imgs = soup.find_all("img")
    print(f"Found {len(imgs)} img tags")
    urls = [img.get("src") for img in imgs if img.get("src")]
    for u in urls[:5]:
        print(f"  URL: {u}")
    return urls

fetch_image_urls("denim texture macro")
