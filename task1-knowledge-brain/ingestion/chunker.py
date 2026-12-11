
import json
import hashlib
import re
from pathlib import Path
from typing import Any


# =====================================================
# 1. FILE LOCATIONS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "articles.jsonl"
OUTPUT_FILE = BASE_DIR / "chunks.jsonl"

IMAGE_CONTEXT_FILE = (
    BASE_DIR.parent / "multimodal" / "image_context.jsonl"
)


# =====================================================
# 2. CHUNK SETTINGS
# =====================================================

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MIN_CHUNK_WORDS = 20


# =====================================================
# 3. CREATE STABLE ARTICLE ID
# =====================================================

def create_article_id(article_url: str, title: str) -> str:

    identifier = article_url or title

    return hashlib.sha256(
        identifier.encode("utf-8")
    ).hexdigest()[:12]


# =====================================================
# 4. CLEAN TEXT
# =====================================================

def clean_text(text: Any) -> str:

    if not text:
        return ""

    if not isinstance(text, str):
        text = str(text)

    text = re.sub(
        r"\bLink:\s*https?://\S+",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =====================================================
# 5. GET ARTICLE TEXT
# =====================================================

def get_article_text(article: dict) -> str:
    """
    Support both old and new crawler field names.
    New crawler uses 'content'.
    Older records may use 'article_text'.
    """

    content = clean_text(article.get("content", ""))

    if not content:
        content = clean_text(
            article.get("article_text", "")
        )

    # Fallback: reconstruct text from extracted sections.
    if not content:

        sections = []

        for paragraph in article.get("paragraphs", []):

            if isinstance(paragraph, str):
                sections.append(paragraph)

        for items in article.get("lists", []):

            if isinstance(items, list):
                sections.extend(
                    str(item) for item in items
                )

        for table in article.get("tables", []):

            if isinstance(table, list):

                for row in table:

                    if isinstance(row, list):
                        sections.append(
                            " | ".join(str(cell) for cell in row)
                        )

        content = clean_text(" ".join(sections))

    return content


# =====================================================
# 6. SPLIT TEXT INTO SENTENCES
# =====================================================

def split_sentences(text: str) -> list[str]:

    text = clean_text(text)

    if not text:
        return []

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


# =====================================================
# 7. SPLIT TEXT INTO CHUNKS
# =====================================================

def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be smaller than chunk size."
        )

    sentences = split_sentences(text)

    chunks = []
    current_sentences = []
    current_word_count = 0

    for sentence in sentences:

        words = sentence.split()
        word_count = len(words)

        # Split unusually long sentences.
        if word_count > chunk_size:

            if current_sentences:

                chunks.append(
                    " ".join(current_sentences)
                )

                current_sentences = []
                current_word_count = 0

            start = 0

            while start < word_count:

                end = start + chunk_size

                chunks.append(
                    " ".join(words[start:end])
                )

                if end >= word_count:
                    break

                start = end - overlap

            continue

        # Add sentence if it fits.
        if current_word_count + word_count <= chunk_size:

            current_sentences.append(sentence)
            current_word_count += word_count

        else:

            # Save previous chunk.
            if current_sentences:

                chunks.append(
                    " ".join(current_sentences)
                )

            # Keep overlap from previous chunk.
            previous_words = " ".join(
                current_sentences
            ).split()

            overlap_words = (
                previous_words[-overlap:]
                if overlap > 0
                else []
            )

            current_sentences = []

            if overlap_words:

                current_sentences.append(
                    " ".join(overlap_words)
                )

            current_sentences.append(sentence)

            current_word_count = (
                len(overlap_words) + word_count
            )

    if current_sentences:

        chunks.append(
            " ".join(current_sentences)
        )

    return [
        chunk
        for chunk in chunks
        if len(chunk.split()) >= MIN_CHUNK_WORDS
    ]


# =====================================================
# 8. ADD HEADING CONTEXT
# =====================================================

def add_heading_context(
    article: dict,
    chunk_text: str
) -> str:

    headings = article.get("headings", [])

    heading_texts = []

    for heading in headings:

        if isinstance(heading, dict):
            heading_value = heading.get("text", "")
        else:
            heading_value = str(heading)

        if heading_value.strip():
            heading_texts.append(heading_value.strip())

    if heading_texts:

        heading_context = (
            "Article headings: "
            + " | ".join(heading_texts[:10])
        )

        return heading_context + "\n\n" + chunk_text

    return chunk_text


# =====================================================
# 9. PROCESS ONE ARTICLE
# =====================================================

def process_article(article: dict) -> list[dict]:

    title = article.get(
        "title",
        "Untitled article"
    )

    article_url = article.get("url", "")

    article_text = get_article_text(article)

    if len(article_text.split()) < MIN_CHUNK_WORDS:
        return []

    article_id = create_article_id(
        article_url,
        title
    )

    text_chunks = split_text(article_text)

    chunk_records = []

    total_chunks = len(text_chunks)

    for index, chunk_text in enumerate(
        text_chunks,
        start=1
    ):

        content_with_context = add_heading_context(
            article,
            chunk_text
        )

        chunk_id = f"{article_id}_chunk_{index}"

        chunk_records.append({

            "chunk_id": chunk_id,

            "article_id": article_id,

            "article_title": title,

            "article_url": article_url,

            "chunk_index": index,

            "total_chunks": total_chunks,

            "content": content_with_context,

            "content_hash": article.get(
                "content_hash",
                ""
            ),

            "images": article.get(
                "images",
                []
            ),

            "metadata": article.get(
                "metadata",
                {}
            )

        })

    return chunk_records


# =====================================================
# 10. CREATE IMAGE OCR CHUNKS
# =====================================================

def create_image_chunks() -> list[dict]:
    """
    Read OCR image context and convert it into
    searchable knowledge chunks.
    """

    image_chunks = []

    if not IMAGE_CONTEXT_FILE.exists():

        print("\nImage context file not found.")
        print("Skipping image OCR chunks.")

        return image_chunks

    seen_ids = set()

    with IMAGE_CONTEXT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(
            file,
            start=1
        ):

            if not line.strip():
                continue

            try:
                image = json.loads(line)

            except json.JSONDecodeError:

                print(
                    f"Invalid image JSON at line {line_number}"
                )

                continue

            if not isinstance(image, dict):
                continue

            title = image.get(
                "article_title",
                "Untitled article"
            )

            image_url = image.get(
                "image_url",
                ""
            )

            alt_text = image.get(
                "alt_text",
                ""
            )

            nearby_text = image.get(
                "nearby_text",
                ""
            )

            ocr_text = image.get(
                "ocr_text",
                ""
            )

            # Combine image information.
            content = "\n".join([

                f"Article title: {title}",

                f"Image description: {alt_text}",

                f"Nearby article text: {nearby_text}",

                f"Text extracted from screenshot: {ocr_text}"

            ])

            content = clean_text(content)

            if len(content.split()) < 5:
                continue

            # Generate a stable and unique image chunk ID.
            unique_source = (
                f"{title}|{image_url}|{content}"
            )

            image_id = hashlib.sha256(
                unique_source.encode("utf-8")
            ).hexdigest()[:16]

            chunk_id = f"image_{image_id}"

            if chunk_id in seen_ids:
                continue

            seen_ids.add(chunk_id)

            article_id = create_article_id(
                image_url,
                title
            )

            image_chunks.append({

                "chunk_id": chunk_id,

                "article_id": article_id,

                "article_title": title,

                "article_url": image.get(
                    "article_url",
                    ""
                ),

                "chunk_index": 1,

                "total_chunks": 1,

                "content": content,

                "content_hash": hashlib.sha256(
                    content.encode("utf-8")
                ).hexdigest(),

                "images": [image],

                "metadata": {

                    "content_type": "image_ocr",

                    "image_url": image_url

                }

            })

    return image_chunks


# =====================================================
# 11. PROCESS ALL ARTICLES
# =====================================================

def create_chunks():

    print("\nStarting article chunking...")
    print("=" * 60)

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Article file not found: {INPUT_FILE}"
        )

    all_chunks = []

    article_count = 0
    skipped_articles = 0
    total_records = 0

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(
            file,
            start=1
        ):

            if not line.strip():
                continue

            try:
                article = json.loads(line)

            except json.JSONDecodeError:

                print(
                    f"Invalid JSON at line {line_number}"
                )

                skipped_articles += 1
                continue

            if not isinstance(article, dict):

                skipped_articles += 1
                continue

            total_records += 1

            article_chunks = process_article(article)

            if not article_chunks:

                skipped_articles += 1
                continue

            article_count += 1

            all_chunks.extend(article_chunks)

            print(
                f"Processed article {article_count}: "
                f"{article.get('title', 'Untitled')}"
            )

    # =================================================
    # 12. ADD IMAGE OCR CHUNKS
    # =================================================

    print("\nProcessing image OCR context...")

    image_chunks = create_image_chunks()

    all_chunks.extend(image_chunks)

    print(
        "Image OCR chunks added:",
        len(image_chunks)
    )

    # =================================================
    # 13. SAVE CHUNKS
    # =================================================

    temporary_file = OUTPUT_FILE.with_suffix(
        ".jsonl.tmp"
    )

    with temporary_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        for chunk in all_chunks:

            file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False
                ) + "\n"
            )

    temporary_file.replace(OUTPUT_FILE)

    # =================================================
    # 14. DISPLAY SUMMARY
    # =================================================

    print("\n" + "=" * 60)
    print("ARTICLE AND IMAGE CHUNKING COMPLETED")
    print("=" * 60)

    print("Total article records:", total_records)

    print("Articles processed:", article_count)

    print("Articles skipped:", skipped_articles)

    print("Image OCR chunks:", len(image_chunks))

    print("Total chunks created:", len(all_chunks))

    print("Chunk size:", CHUNK_SIZE, "words")

    print("Chunk overlap:", CHUNK_OVERLAP, "words")

    print("\nSaved file:", OUTPUT_FILE)

    if all_chunks:

        print("\nFIRST CHUNK PREVIEW")
        print("-" * 60)

        print(
            "Chunk ID:",
            all_chunks[0]["chunk_id"]
        )

        print(
            "Article:",
            all_chunks[0]["article_title"]
        )

        print(
            "Source:",
            all_chunks[0]["article_url"]
        )

        print("\nContent:")

        print(
            all_chunks[0]["content"][:500]
        )

        print("-" * 60)


# =====================================================
# 15. PROGRAM ENTRY POINT
# =====================================================

if __name__ == "__main__":

    create_chunks()
