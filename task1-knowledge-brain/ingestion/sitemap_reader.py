
import asyncio
import httpx
import xml.etree.ElementTree as ET
from pathlib import Path


# Brilliant Directories sitemap URL
SITEMAP_URL = (
    "https://support.brilliantdirectories.com/support/sitemap.xml"
)

# Find the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# File where all article URLs will be saved
OUTPUT_FILE = PROJECT_ROOT / "task1-knowledge-brain" / "ingestion" / "article_urls.txt"


async def read_sitemap():
    print("=" * 60)
    print("BRILLIANT DIRECTORIES - SITEMAP READER")
    print("=" * 60)

    headers = {
        "User-Agent": "AI-Tech-Consultant-KnowledgeCrawler/1.0"
    }

    try:
        print("\nConnecting to Brilliant Directories...")

        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers=headers
        ) as client:

            response = await client.get(SITEMAP_URL)

            print("HTTP Status:", response.status_code)

            response.raise_for_status()

            # Parse sitemap XML
            root = ET.fromstring(response.content)

            # Extract all URLs
            urls = [
                element.text.strip()
                for element in root.findall(".//{*}loc")
                if element.text and element.text.strip()
            ]

            # Remove duplicate URLs while preserving order
            urls = list(dict.fromkeys(urls))

            print("\nTotal unique URLs found:", len(urls))

            # Create output folder if it does not exist
            OUTPUT_FILE.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Save all URLs
            with open(
                OUTPUT_FILE,
                "w",
                encoding="utf-8"
            ) as file:

                for url in urls:
                    file.write(url + "\n")

            print("\nAll article URLs saved successfully!")
            print("Saved file:", OUTPUT_FILE)

            # Display first 10 URLs
            print("\nFIRST 10 ARTICLE URLS")
            print("-" * 60)

            for number, url in enumerate(urls[:10], start=1):
                print(f"{number}. {url}")

            print("\n" + "=" * 60)
            print("SITEMAP READING COMPLETED")
            print("=" * 60)

    except httpx.HTTPStatusError as error:
        print("\nWebsite returned an HTTP error:", error)

    except httpx.RequestError as error:
        print("\nCould not connect to the website:", error)

    except ET.ParseError as error:
        print("\nCould not read the sitemap XML:", error)

    except OSError as error:
        print("\nCould not save the article URLs:", error)


if __name__ == "__main__":
    asyncio.run(read_sitemap())
