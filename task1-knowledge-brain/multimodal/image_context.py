
"""
Image Context Inspector
Checks images collected from Brilliant Directories articles.
"""

import json
from pathlib import Path
from typing import Any
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ==========================================
# 1. FILE LOCATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "ingestion" / "articles.jsonl"


# ==========================================
# 2. FIND IMAGE DATA
# ==========================================

def find_images(data: Any) -> list[dict]:

    found_images = []

    if isinstance(data, dict):

        # An image may be stored as a dictionary.
        if any(
            key in data
            for key in ("src", "url", "image_url", "image")
        ):
            found_images.append(data)

        # Look inside nested dictionaries and lists.
        for value in data.values():
            found_images.extend(find_images(value))

    elif isinstance(data, list):

        for item in data:
            found_images.extend(find_images(item))

    return found_images


# ==========================================
# 3. INSPECT ARTICLE IMAGES
# ==========================================

def inspect_images():

    if not INPUT_FILE.exists():
        print("ERROR: Article file not found:")
        print(INPUT_FILE)
        return

    article_count = 0
    total_images = 0

    print("\n" + "=" * 60)
    print("IMAGE CONTEXT INSPECTION")
    print("=" * 60)

    with open(INPUT_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            try:
                article = json.loads(line)
            except json.JSONDecodeError:
                print("WARNING: Skipping invalid JSON line.")
                continue

            article_count += 1

            title = article.get("title", "Untitled article")
            images = find_images(article.get("images", []))

            if not images:
                continue

            print("\nARTICLE:", title)
            print("-" * 60)

            for index, image in enumerate(images, start=1):

                if isinstance(image, str):
                    image_url = image
                    alt_text = ""
                    caption = ""
                else:
                    image_url = (
                        image.get("src")
                        or image.get("url")
                        or image.get("image_url")
                        or image.get("image")
                        or ""
                    )

                    alt_text = (
                        image.get("alt")
                        or image.get("alt_text")
                        or ""
                    )

                    caption = (
                        image.get("caption")
                        or image.get("description")
                        or ""
                    )

                print(f"\nImage {index}")
                print("URL:", image_url or "Not available")
                print("Alt text:", alt_text or "Not available")
                print("Caption/description:", caption or "Not available")

                total_images += 1

    # ======================================
    # 4. SUMMARY
    # ======================================

    print("\n" + "=" * 60)
    print("IMAGE INSPECTION SUMMARY")
    print("=" * 60)

    print("Articles inspected:", article_count)
    print("Images found:", total_images)

    if total_images == 0:
        print("No image records found in the images fields.")

    print("\nInspection completed.")


# ==========================================
# 5. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    inspect_images()
