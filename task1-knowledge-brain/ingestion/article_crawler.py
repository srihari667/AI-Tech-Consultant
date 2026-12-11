
"""
Brilliant Directories Knowledge Brain
Daily Sitemap-Based Article Crawler

Features:
- Downloads and parses the live sitemap.
- Supports sitemap indexes and sitemap URL lists.
- Detects new, updated, unchanged and removed articles.
- Reprocesses only new or changed articles (using sitemap lastmod).
- Removes deleted articles from the saved knowledge source.
- Prevents duplicate article records.
- Uses polite delays, retries and progress checkpoints.
- Extracts article text, headings, lists, tables and images.
"""

from __future__ import annotations

import json
import re
import time
import xml.etree.ElementTree as ET

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ============================================================
# 1. SETTINGS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ARTICLES_FILE = BASE_DIR / "articles.jsonl"
MANIFEST_FILE = BASE_DIR / "crawl_manifest.json"

BASE_URL = "https://support.brilliantdirectories.com"
SITEMAP_URL = f"{BASE_URL}/support/sitemap.xml"

REQUEST_DELAY = 1.5
REQUEST_TIMEOUT = 30

# None means process every new or changed article.
TARGET_ARTICLES = None

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 "
        "(compatible; KnowledgeBrainResearchBot/1.0)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml",
}


# ============================================================
# 2. HTTP SESSION
# ============================================================

def create_session() -> requests.Session:
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update(HEADERS)

    return session


# ============================================================
# 3. HELPERS
# ============================================================

def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def save_json(path: Path, data: dict[str, Any]) -> None:
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    temporary_path.replace(path)


def is_article_url(url: str) -> bool:
    parsed = urlparse(url)

    return (
        parsed.scheme in ("http", "https")
        and parsed.netloc.lower()
        == urlparse(BASE_URL).netloc.lower()
        and re.fullmatch(
            r"/support/solutions/articles/[^/]+/?",
            parsed.path
        ) is not None
    )


# ============================================================
# 4. READ SITEMAP
# ============================================================

def read_sitemap(
    session: requests.Session,
    sitemap_url: str,
    visited: set[str] | None = None,
) -> dict[str, str]:
    """
    Read a sitemap or sitemap index.

    Returns:
        {article_url: last_modified_date}
    """

    if visited is None:
        visited = set()

    if sitemap_url in visited:
        return {}

    visited.add(sitemap_url)

    print("\nReading sitemap:", sitemap_url)

    response = session.get(
        sitemap_url,
        timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()

    root = ET.fromstring(response.content)

    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    sitemap_data = {}

    # Sitemap index: read each child sitemap.
    child_sitemaps = root.findall("sm:sitemap", namespace)

    if child_sitemaps:
        for child in child_sitemaps:
            loc = child.find("sm:loc", namespace)

            if loc is None or not loc.text:
                continue

            child_url = loc.text.strip()

            child_data = read_sitemap(
                session,
                child_url,
                visited
            )

            sitemap_data.update(child_data)

        return sitemap_data

    # Normal sitemap: read page URLs.
    for item in root.findall("sm:url", namespace):
        loc = item.find("sm:loc", namespace)
        lastmod = item.find("sm:lastmod", namespace)

        if loc is None or not loc.text:
            continue

        article_url = urldefrag(loc.text.strip()).url

        if not is_article_url(article_url):
            continue

        modified_date = (
            lastmod.text.strip()
            if lastmod is not None and lastmod.text
            else ""
        )

        sitemap_data[article_url] = modified_date

    return sitemap_data


def load_sitemap_urls(
    session: requests.Session
) -> dict[str, str]:
    sitemap_data = read_sitemap(session, SITEMAP_URL)

    if not sitemap_data:
        raise ValueError(
            "No article URLs found. Sitemap refresh stopped."
        )

    print(
        "\nTotal article URLs found:",
        len(sitemap_data)
    )

    return sitemap_data


# ============================================================
# 5. LOAD EXISTING DATA
# ============================================================

def load_manifest() -> dict[str, Any]:
    if not MANIFEST_FILE.exists():
        return {
            "completed_urls": [],
            "failed_urls": [],
            "last_updated": None,
        }

    try:
        with MANIFEST_FILE.open("r", encoding="utf-8") as file:
            manifest = json.load(file)

        if not isinstance(manifest, dict):
            raise ValueError("Invalid manifest format")

        manifest.setdefault("completed_urls", [])
        manifest.setdefault("failed_urls", [])

        return manifest

    except (json.JSONDecodeError, OSError, ValueError):
        print("Warning: Manifest could not be read.")
        return {
            "completed_urls": [],
            "failed_urls": [],
            "last_updated": None,
        }


def load_existing_articles() -> dict[str, dict]:
    """Load saved articles using URL as the unique key."""

    articles = {}

    if not ARTICLES_FILE.exists():
        return articles

    with ARTICLES_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            try:
                article = json.loads(line)
                url = article.get("url")

                if url and is_article_url(url):
                    articles[url] = article

            except (json.JSONDecodeError, TypeError):
                continue

    return articles


def save_all_articles(articles: dict[str, dict]) -> None:
    """Rewrite article data without duplicate URLs."""

    temporary_file = ARTICLES_FILE.with_suffix(".jsonl.tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        for article in articles.values():
            file.write(
                json.dumps(article, ensure_ascii=False) + "\n"
            )

    temporary_file.replace(ARTICLES_FILE)


# ============================================================
# 6. FIND ARTICLE CONTENT
# ============================================================

def find_article_container(soup: BeautifulSoup):
    selectors = [
        "article",
        ".solution-body",
        ".article-body",
        ".solution-content",
        ".article-content",
        "#article-body",
        ".content",
        "main",
    ]

    for selector in selectors:
        container = soup.select_one(selector)

        if container and len(container.get_text(strip=True)) > 100:
            return container

    return soup.body or soup


# ============================================================
# 7. EXTRACT ARTICLE INFORMATION
# ============================================================

def extract_article(
    html: str,
    url: str,
    sitemap_lastmod: str,
) -> dict[str, Any]:

    soup = BeautifulSoup(html, "html.parser")

    # Remove unrelated page elements.
    for element in soup.select(
        "script, style, noscript, iframe, svg, nav, footer, header"
    ):
        element.decompose()

    container = find_article_container(soup)

    # Article title.
    title_element = (
        soup.select_one("h1")
        or soup.select_one(".article-title")
        or soup.select_one(".solution-title")
        or soup.title
    )

    title = clean_text(
        title_element.get_text(" ", strip=True)
        if title_element else ""
    )

    if not title:
        title = url.rstrip("/").split("/")[-1]

    # Headings.
    headings = []

    for heading in container.select("h1, h2, h3, h4, h5, h6"):
        heading_text = clean_text(
            heading.get_text(" ", strip=True)
        )

        if heading_text:
            headings.append(heading_text)

    # Paragraphs.
    paragraphs = []

    for paragraph in container.find_all("p"):
        paragraph_text = clean_text(
            paragraph.get_text(" ", strip=True)
        )

        if paragraph_text:
            paragraphs.append(paragraph_text)

    # Lists.
    lists = []

    for list_element in container.find_all(["ul", "ol"]):
        items = []

        for item in list_element.find_all("li", recursive=False):
            item_text = clean_text(
                item.get_text(" ", strip=True)
            )

            if item_text:
                items.append(item_text)

        if items:
            lists.append(items)

    # Tables.
    tables = []

    for table in container.find_all("table"):
        rows = []

        for row in table.find_all("tr"):
            cells = [
                clean_text(cell.get_text(" ", strip=True))
                for cell in row.find_all(["th", "td"])
            ]

            if any(cells):
                rows.append(cells)

        if rows:
            tables.append(rows)

    # Images and nearby context.
    images = []

    for image in container.find_all("img"):
        image_src = (
            image.get("src")
            or image.get("data-src")
            or image.get("data-original")
            or image.get("data-lazy-src")
        )

        if not image_src:
            continue

        image_url = urljoin(url, image_src)

        if urlparse(image_url).scheme not in ("http", "https"):
            continue

        nearby_text = ""

        if image.parent:
            nearby_text = clean_text(
                image.parent.get_text(" ", strip=True)
            )[:500]

        images.append({
            "image_url": image_url,
            "alt_text": clean_text(image.get("alt", "")),
            "nearby_text": nearby_text,
        })

    # Full article content.
    article_text = clean_text(
        container.get_text(" ", strip=True)
    )

    # Metadata.
    metadata = {}

    for meta in soup.find_all("meta"):
        key = meta.get("name") or meta.get("property")
        value = meta.get("content")

        if key and value:
            metadata[key] = clean_text(value)

    return {
        "title": title,
        "url": url,
        "content": article_text,
        "headings": headings,
        "paragraphs": paragraphs,
        "lists": lists,
        "tables": tables,
        "images": images,
        "metadata": metadata,
        "sitemap_lastmod": sitemap_lastmod,
        "crawled_at": current_timestamp(),
    }


# ============================================================
# 8. DOWNLOAD ONE ARTICLE
# ============================================================

def download_article(
    session: requests.Session,
    url: str,
    sitemap_lastmod: str,
) -> dict[str, Any]:

    response = session.get(
        url,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    content_type = response.headers.get(
        "Content-Type", ""
    ).lower()

    if "html" not in content_type:
        raise ValueError(
            f"Unexpected content type: {content_type}"
        )

    article = extract_article(
        response.text,
        url,
        sitemap_lastmod
    )

    if len(article["content"]) < 50:
        raise ValueError(
            "Article content is empty or too short."
        )

    return article


# ============================================================
# 9. DAILY SITEMAP COMPARISON
# ============================================================

def crawl_articles() -> None:

    print("\n" + "=" * 60)
    print("BRILLIANT DIRECTORIES DAILY KNOWLEDGE REFRESH")
    print("=" * 60)

    session = create_session()

    try:
        # Read the live sitemap first.
        sitemap_data = load_sitemap_urls(session)

        # Load previous data.
        manifest = load_manifest()
        articles = load_existing_articles()

        sitemap_urls = set(sitemap_data.keys())
        saved_urls = set(articles.keys())

        # Identify removed articles.
        removed_urls = saved_urls - sitemap_urls

        # Remove articles no longer present in sitemap.
        for url in removed_urls:
            articles.pop(url, None)

        if removed_urls:
            print("\nRemoved articles:", len(removed_urls))

            for url in sorted(removed_urls):
                print("REMOVED:", url)

        # Identify new and changed articles.
        new_urls = []
        changed_urls = []
        unchanged_urls = []

        for url, sitemap_lastmod in sitemap_data.items():

            if url not in articles:
                new_urls.append(url)

            elif (
                articles[url].get("sitemap_lastmod", "")
                != sitemap_lastmod
            ):
                changed_urls.append(url)

            else:
                unchanged_urls.append(url)

        print("\nSITEMAP COMPARISON")
        print("-" * 50)
        print("New articles:", len(new_urls))
        print("Updated articles:", len(changed_urls))
        print("Unchanged articles:", len(unchanged_urls))
        print("Removed articles:", len(removed_urls))

        # Save removals before downloading anything.
        save_all_articles(articles)

        # URLs requiring ingestion.
        urls_to_process = new_urls + changed_urls

        if TARGET_ARTICLES is not None:
            urls_to_process = urls_to_process[:TARGET_ARTICLES]

        completed_urls = set(articles.keys())
        failed_urls = set()

        downloaded = 0
        failed = 0

        # Download only new and changed pages.
        for index, url in enumerate(urls_to_process, start=1):

            print(
                f"\n[{index}/{len(urls_to_process)}] Processing:"
            )
            print(url)

            try:
                article = download_article(
                    session,
                    url,
                    sitemap_data[url]
                )

                # Replace existing record or add new record.
                articles[url] = article

                # Save immediately for restart safety.
                save_all_articles(articles)

                completed_urls.add(url)
                failed_urls.discard(url)
                downloaded += 1

                print("SUCCESS:", article["title"])
                print("Text characters:", len(article["content"]))
                print("Images found:", len(article["images"]))

            except Exception as error:
                failed += 1
                failed_urls.add(url)

                print("ERROR:", str(error))
                print("This article will be retried next run.")

            # Save progress after each URL.
            manifest["completed_urls"] = sorted(completed_urls)
            manifest["failed_urls"] = sorted(failed_urls)
            manifest["last_updated"] = current_timestamp()
            manifest["last_sitemap_url_count"] = len(sitemap_data)

            save_json(MANIFEST_FILE, manifest)

            time.sleep(REQUEST_DELAY)

        # Final save.
        save_all_articles(articles)

        manifest["completed_urls"] = sorted(completed_urls)
        manifest["failed_urls"] = sorted(failed_urls)
        manifest["last_updated"] = current_timestamp()
        manifest["last_sitemap_url_count"] = len(sitemap_data)

        save_json(MANIFEST_FILE, manifest)

        # Final summary.
        print("\n" + "=" * 60)
        print("DAILY REFRESH SUMMARY")
        print("=" * 60)

        print("New articles:", len(new_urls))
        print("Updated articles:", len(changed_urls))
        print("Unchanged articles:", len(unchanged_urls))
        print("Removed articles:", len(removed_urls))
        print("Successfully downloaded:", downloaded)
        print("Failed downloads:", failed)
        print("Total saved articles:", len(articles))

        print("\nArticle file:", ARTICLES_FILE)
        print("Manifest file:", MANIFEST_FILE)
        print("\nSITEMAP CRAWL COMPLETED.")

    finally:
        session.close()


# ============================================================
# 10. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    crawl_articles()
