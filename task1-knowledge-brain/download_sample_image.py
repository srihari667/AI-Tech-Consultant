import json
import requests
from pathlib import Path

input_file = Path("ingestion/articles.jsonl")
output_file = Path("multimodal/sample_image")

with input_file.open("r", encoding="utf-8") as file:
    for line in file:
        article = json.loads(line)
        images = article.get("images", [])

        if images and images[0].get("image_url"):
            image = images[0]

            url = image["image_url"]

            print("Article:", article.get("title"))
            print("Image description:", image.get("alt_text"))
            print("Nearby text:", image.get("nearby_text"))

            response = requests.get(url, timeout=30)
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            extension = ".png" if "png" in content_type else ".jpg"

            output_path = output_file.with_suffix(extension)
            output_path.write_bytes(response.content)

            print("\nImage downloaded successfully!")
            print("Saved at:", output_path)
            break
    else:
        print("No downloadable image found.")