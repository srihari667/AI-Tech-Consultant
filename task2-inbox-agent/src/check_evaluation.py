
import json

with open("../data/evaluation_results.json", "r", encoding="utf-8") as file:
    results = json.load(file)

print("Total records:", len(results))
print("Successful records:", sum(r["success"] for r in results))
print("Failed records:", sum(not r["success"] for r in results))

print("\nFirst 5 evaluation records:")
for result in results[:5]:
    print(result)
