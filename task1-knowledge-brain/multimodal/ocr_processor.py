
import json
import time
import requests
import pytesseract

from pathlib import Path
from PIL import Image
from io import BytesIO


# Tesseract installation location
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "ingestion" / "articles.jsonl"
OUTPUT_FILE = BASE_DIR / "multimodal" / "image_context.jsonl"

MAX_IMAGES = 10


def process_images():

    processed = 0
    failed = 0
    seen_urls = set()

    with open(INPUT_FILE, "r", encoding="utf-8") as source, \
         open(OUTPUT_FILE, "w", encoding="utf-8") as output:

        for line in source:

            if not line.strip():
                continue

            article = json.loads(line)

            title = article.get("title", "Untitled article")

            for image in article.get("images", []):

                if processed >= MAX_IMAGES:
                    break

                if not isinstance(image, dict):
                    continue

                url = image.get("image_url", "")

                if not url or url in seen_urls:
                    continue

                seen_urls.add(url)

                try:
                    response = requests.get(url, timeout=30)
                    response.raise_for_status()

                    img = Image.open(BytesIO(response.content))
                    img = img.convert("RGB")

                    extracted_text = pytesseract.image_to_string(
                        img,
                        config="--psm 6"
                    ).strip()

                    result = {
                        "article_title": title,
                        "image_url": url,
                        "alt_text": image.get("alt_text", ""),
                        "nearby_text": image.get("nearby_text", ""),
                        "ocr_text": extracted_text
                    }

                    output.write(
                        json.dumps(result, ensure_ascii=False) + "\n"
                    )
                    output.flush()

                    processed += 1

                    print(f"\nProcessed image: {processed}")
                    print("Article:", title)
                    print("OCR text:", extracted_text[:300])

                    time.sleep(1)

                except Exception as error:
                    failed += 1
                    print("Image processing failed:", str(error))

            if processed >= MAX_IMAGES:
                break

    print("\nIMAGE PROCESSING SUMMARY")
    print("Images processed:", processed)
    print("Images failed:", failed)
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    process_images()
