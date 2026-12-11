
import json

with open("../data/evaluation_results.json", "r", encoding="utf-8") as file:
    results = json.load(file)

with_sources = sum(
    1 for item in results
    if item.get("source_count", 0) > 0
)

without_sources = len(results) - with_sources

print("Total emails:", len(results))
print("Emails with sources:", with_sources)
print("Emails without sources:", without_sources)

print("\nEmails without sources:")

for item in results:
    if item.get("source_count", 0) == 0:
        print(item["email_id"])
