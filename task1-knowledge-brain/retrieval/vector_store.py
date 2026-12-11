
import json
import hashlib
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)


# =====================================================
# 1. PROJECT SETTINGS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

CHUNKS_FILE = (
    PROJECT_DIR / "ingestion" / "chunks.jsonl"
)

IMAGE_CONTEXT_FILE = (
    PROJECT_DIR / "multimodal" / "image_context.jsonl"
)

DATABASE_DIR = (
    PROJECT_DIR / "retrieval" / "chroma_db"
)

COLLECTION_NAME = "brilliant_directories_knowledge"

MODEL_NAME = "all-MiniLM-L6-v2"

BATCH_SIZE = 100


# =====================================================
# 2. DATABASE CONNECTION
# =====================================================

def get_database():

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    client = chromadb.PersistentClient(
        path=str(DATABASE_DIR)
    )

    embedding_function = (
        SentenceTransformerEmbeddingFunction(
            model_name=MODEL_NAME
        )
    )

    return client, embedding_function


# =====================================================
# 3. UNIQUE ID GENERATION
# =====================================================

def generate_unique_id(chunk):

    article_url = str(
        chunk.get(
            "article_url",
            chunk.get("url", "")
        )
    )

    original_id = str(
        chunk.get("chunk_id", "")
    )

    content = str(
        chunk.get("content", "")
    )

    unique_text = (
        article_url + "|" +
        original_id + "|" +
        content
    )

    unique_hash = hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()

    return "chunk_" + unique_hash


# =====================================================
# 4. LOAD ARTICLE CHUNKS
# =====================================================

def load_article_chunks():

    if not CHUNKS_FILE.exists():

        raise FileNotFoundError(
            f"Article chunks not found: {CHUNKS_FILE}"
        )

    chunks = []

    with open(
        CHUNKS_FILE,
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

                chunk = json.loads(line)

            except json.JSONDecodeError:

                print(
                    "Invalid article JSON line:",
                    line_number
                )

                continue

            content = str(
                chunk.get("content", "")
            ).strip()

            original_id = str(
                chunk.get("chunk_id", "")
            ).strip()

            if not content or not original_id:
                continue

            chunk["_database_id"] = (
                generate_unique_id(chunk)
            )

            chunk["content_type"] = "article"
            chunk["image_url"] = ""

            chunks.append(chunk)

    print(
        "Article chunks loaded:",
        len(chunks)
    )

    return chunks


# =====================================================
# 5. LOAD IMAGE OCR RECORDS
# =====================================================

def load_image_chunks():

    image_chunks = []

    if not IMAGE_CONTEXT_FILE.exists():

        print(
            "Image context file not found:",
            IMAGE_CONTEXT_FILE
        )

        return image_chunks

    with open(
        IMAGE_CONTEXT_FILE,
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
                    "Invalid image JSON line:",
                    line_number
                )

                continue

            article_title = str(
                image.get(
                    "article_title",
                    "Support article image"
                )
            )

            image_url = str(
                image.get("image_url", "")
            )

            alt_text = str(
                image.get("alt_text", "")
            ).strip()

            nearby_text = str(
                image.get("nearby_text", "")
            ).strip()

            ocr_text = str(
                image.get("ocr_text", "")
            ).strip()

            # Combine image information into searchable text.

            content_parts = []

            if article_title:
                content_parts.append(
                    "Article title: " + article_title
                )

            if alt_text:
                content_parts.append(
                    "Image description: " + alt_text
                )

            if nearby_text:
                content_parts.append(
                    "Nearby article text: " + nearby_text
                )

            if ocr_text:
                content_parts.append(
                    "Text extracted from image: " + ocr_text
                )

            content = "\n".join(content_parts).strip()

            if not content:
                continue

            unique_text = (
                image_url + "|" + content
            )

            image_hash = hashlib.sha256(
                unique_text.encode("utf-8")
            ).hexdigest()

            image_chunk = {

                "article_id": str(
                    image.get("article_id", "")
                ),

                "article_title": article_title,

                "article_url": str(
                    image.get("article_url", "")
                ),

                "chunk_id": (
                    "image_ocr_" + image_hash[:16]
                ),

                "chunk_index": 0,

                "total_chunks": 1,

                "content": content,

                "content_type": "image_ocr",

                "image_url": image_url,

                "_database_id": (
                    "image_" + image_hash
                )
            }

            image_chunks.append(image_chunk)

    print(
        "Image OCR records loaded:",
        len(image_chunks)
    )

    return image_chunks


# =====================================================
# 6. LOAD ALL KNOWLEDGE RECORDS
# =====================================================

def load_chunks():

    article_chunks = load_article_chunks()

    image_chunks = load_image_chunks()

    all_chunks = article_chunks + image_chunks

    # Remove duplicate database IDs.

    unique_chunks = []
    seen_ids = set()

    duplicate_count = 0

    for chunk in all_chunks:

        database_id = chunk["_database_id"]

        if database_id in seen_ids:

            duplicate_count += 1
            continue

        seen_ids.add(database_id)

        unique_chunks.append(chunk)

    print("\nCHUNK VALIDATION")
    print("-" * 50)

    print(
        "Article records:",
        len(article_chunks)
    )

    print(
        "Image OCR records:",
        len(image_chunks)
    )

    print(
        "Total unique records:",
        len(unique_chunks)
    )

    print(
        "Duplicates skipped:",
        duplicate_count
    )

    return unique_chunks


# =====================================================
# 7. PREPARE CHROMADB METADATA
# =====================================================

def prepare_metadata(chunk):

    return {

        "article_id": str(
            chunk.get("article_id", "")
        ),

        "article_title": str(
            chunk.get(
                "article_title",
                "Unknown article"
            )
        ),

        "article_url": str(
            chunk.get("article_url", "")
        ),

        "chunk_id": str(
            chunk.get("chunk_id", "")
        ),

        "database_id": str(
            chunk["_database_id"]
        ),

        "chunk_index": int(
            chunk.get("chunk_index", 0)
        ),

        "total_chunks": int(
            chunk.get("total_chunks", 0)
        ),

        "content_type": str(
            chunk.get("content_type", "article")
        ),

        "image_url": str(
            chunk.get("image_url", "")
        )
    }


# =====================================================
# 8. BUILD VECTOR DATABASE
# =====================================================

def create_vector_database():

    print("\n" + "=" * 60)
    print("BUILDING KNOWLEDGE BRAIN VECTOR DATABASE")
    print("=" * 60)

    # Load and validate everything before changing database.

    chunks = load_chunks()

    if not chunks:

        raise ValueError(
            "No valid article or image chunks found."
        )

    client, embedding_function = get_database()

    existing_collections = [
        collection.name
        for collection in client.list_collections()
    ]

    # Rebuild the collection with articles and image OCR.

    if COLLECTION_NAME in existing_collections:

        print("\nRemoving previous collection...")

        client.delete_collection(
            name=COLLECTION_NAME
        )

    collection = client.create_collection(

        name=COLLECTION_NAME,

        embedding_function=embedding_function,

        metadata={
            "description": (
                "Brilliant Directories articles and image OCR knowledge"
            ),
            "embedding_model": MODEL_NAME
        }
    )

    print("\nCollection created successfully.")

    # Insert records in batches.

    for start in range(
        0,
        len(chunks),
        BATCH_SIZE
    ):

        batch = chunks[
            start:start + BATCH_SIZE
        ]

        ids = [
            chunk["_database_id"]
            for chunk in batch
        ]

        documents = [
            chunk["content"]
            for chunk in batch
        ]

        metadatas = [
            prepare_metadata(chunk)
            for chunk in batch
        ]

        collection.upsert(

            ids=ids,

            documents=documents,

            metadatas=metadatas
        )

        completed = min(
            start + BATCH_SIZE,
            len(chunks)
        )

        print(
            f"Stored {completed} / {len(chunks)} records"
        )

    print("\n" + "=" * 60)
    print("VECTOR DATABASE CREATED SUCCESSFULLY")
    print("=" * 60)

    print(
        "Embedding model:",
        MODEL_NAME
    )

    print(
        "Collection:",
        COLLECTION_NAME
    )

    print(
        "Records stored:",
        collection.count()
    )

    print(
        "Database location:",
        DATABASE_DIR
    )

    return collection


# =====================================================
# 9. SEARCH KNOWLEDGE DATABASE
# =====================================================

def search_knowledge(
    question: str,
    number_of_results: int = 3
):

    if not question or not question.strip():
        return []

    if not 1 <= number_of_results <= 10:

        raise ValueError(
            "Number of results must be between 1 and 10."
        )

    client, embedding_function = get_database()

    try:

        collection = client.get_collection(

            name=COLLECTION_NAME,

            embedding_function=embedding_function
        )

    except Exception as error:

        raise RuntimeError(
            "Knowledge database not found. "
            "Run vector_store.py first."
        ) from error

    total_records = collection.count()

    if total_records == 0:
        return []

    result_count = min(
        number_of_results,
        total_records
    )

    results = collection.query(

        query_texts=[question],

        n_results=result_count,

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    search_results = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, document in enumerate(documents):

        metadata = metadatas[index]

        search_results.append({

            "article_title": metadata.get(
                "article_title",
                ""
            ),

            "article_url": metadata.get(
                "article_url",
                ""
            ),

            "article_id": metadata.get(
                "article_id",
                ""
            ),

            "chunk_id": metadata.get(
                "chunk_id",
                ""
            ),

            "chunk_index": metadata.get(
                "chunk_index",
                0
            ),

            "content_type": metadata.get(
                "content_type",
                "article"
            ),

            "image_url": metadata.get(
                "image_url",
                ""
            ),

            "content": document,

            "distance": round(
                float(distances[index]),
                4
            )
        })

    return search_results


# =====================================================
# 10. DISPLAY SEARCH RESULTS
# =====================================================

def display_search_results(question):

    print("\nQuestion:", question)

    results = search_knowledge(
        question,
        number_of_results=3
    )

    if not results:

        print("\nNo matching information found.")
        return

    print("\n" + "=" * 60)
    print("KNOWLEDGE SEARCH RESULTS")
    print("=" * 60)

    for index, result in enumerate(
        results,
        start=1
    ):

        print(f"\nRESULT {index}")
        print("-" * 60)

        print(
            "Article:",
            result["article_title"]
        )

        print(
            "Type:",
            result["content_type"]
        )

        print(
            "Source:",
            result["article_url"]
        )

        print(
            "Image URL:",
            result["image_url"]
        )

        print(
            "Chunk ID:",
            result["chunk_id"]
        )

        print(
            "Distance:",
            result["distance"]
        )

        print("\nContent:")
        print(result["content"][:700])


# =====================================================
# 11. VERIFY DATABASE
# =====================================================

def verify_database():

    client, embedding_function = get_database()

    collection = client.get_collection(

        name=COLLECTION_NAME,

        embedding_function=embedding_function
    )

    total_records = collection.count()

    image_results = collection.get(

        where={
            "content_type": "image_ocr"
        },

        include=[
            "metadatas"
        ],

        limit=100
    )

    image_count = len(image_results["ids"])

    article_results = collection.get(

        where={
            "content_type": "article"
        },

        include=[
            "metadatas"
        ],

        limit=100
    )

    article_count = len(article_results["ids"])

    print("\nDATABASE VERIFICATION")
    print("-" * 50)

    print(
        "Collection:",
        collection.name
    )

    print(
        "Total stored records:",
        total_records
    )

    print(
        "Image OCR records (up to 100 shown):",
        image_count
    )

    print(
        "Article records (up to 100 shown):",
        article_count
    )

    print(
        "Embedding model:",
        MODEL_NAME
    )

    if image_count > 0:

        print("\nIMAGE OCR EXAMPLES")

        for metadata in image_results["metadatas"][:3]:

            print(
                "Article:",
                metadata.get("article_title")
            )

            print(
                "Image URL:",
                metadata.get("image_url")
            )

    else:

        print(
            "\nWARNING: No image OCR records found."
        )


# =====================================================
# 12. PROGRAM ENTRY POINT
# =====================================================

if __name__ == "__main__":

    create_vector_database()

    verify_database()

    display_search_results(
        "Can I send a mass email campaign?"
    )
