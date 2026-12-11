import json
from pathlib import Path

file_path = Path("ingestion/articles.jsonl")

total_articles = 0
articles_with_images = 0
total_images = 0

with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        article = json.loads(line)
        total_articles += 1

        images = article.get("images", [])

        if images:
            articles_with_images += 1
            total_images += len(images)

print("Total articles:", total_articles)
print("Articles containing images:", articles_with_images)
print("Total images collected:", total_images)