import json

with open("ingestion/articles.jsonl", "r", encoding="utf-8") as file:
    for line in file:
        article = json.loads(line)
        images = article.get("images", [])

        if images:
            print("Article:", article.get("title"))
            print("First image record:")
            print(json.dumps(images[0], indent=2))
            break