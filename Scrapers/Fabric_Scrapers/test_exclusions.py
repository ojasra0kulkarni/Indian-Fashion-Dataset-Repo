from icrawler.builtin import BingImageCrawler
import os

temp_dir = 'test_bing_exclusions'
os.makedirs(temp_dir, exist_ok=True)

query = "denim texture macro -site:shutterstock.com -site:alamy.com -site:dreamstime.com -stock -watermark"
print(f"Testing query: {query}")
crawler = BingImageCrawler(storage={'root_dir': temp_dir})
crawler.crawl(keyword=query, max_num=5)

print("Downloaded files:")
for f in os.listdir(temp_dir):
    print(f)
