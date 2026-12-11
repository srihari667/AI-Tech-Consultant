import chromadb

client = chromadb.PersistentClient(
    path="retrieval/chroma_db"
)

collections = client.list_collections()

for item in collections:
    collection = client.get_collection(item.name)

    print("\nCollection:", item.name)
    print("Total records:", collection.count())

    results = collection.get(
        where={"content_type": "image_ocr"},
        include=["metadatas"],
        limit=100
    )

    print("Image OCR records:", len(results["ids"]))

    for metadata in results["metadatas"][:3]:
        print("Article:", metadata.get("article_title"))
        print("Type:", metadata.get("content_type"))