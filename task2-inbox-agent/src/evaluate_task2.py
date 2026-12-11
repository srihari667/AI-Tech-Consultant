
import json
from collections import Counter

from email_classifier import classify_email
from knowledge_client.client import ask_knowledge_brain
from drafting.draft_generator import generate_draft

# Load all customer emails
with open("../data/customer_emails.json", "r", encoding="utf-8") as file:
    emails = json.load(file)

results = []
category_counts = Counter()
priority_counts = Counter()

for email in emails:
    try:
        # Classify email
        classification = classify_email(email)

        # Retrieve Knowledge Brain information
        knowledge_result = ask_knowledge_brain(email["body"])

        # Generate reply draft
        draft_result = generate_draft(email, knowledge_result)

        category = classification["category"]
        priority = classification["priority"]
        status = draft_result["status"]

        category_counts[category] += 1
        priority_counts[priority] += 1

        results.append({
            "email_id": email["email_id"],
            "category": category,
            "priority": priority,
            "draft_status": status,
            "source_count": len(draft_result.get("sources", [])),
            "success": True
        })

        print(email["email_id"], "|", category, "|", priority, "|", status)

    except Exception as error:
        results.append({
            "email_id": email["email_id"],
            "success": False,
            "error": str(error)
        })

# Save evaluation results
with open("../data/evaluation_results.json", "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

successful = sum(1 for item in results if item["success"])
failed = len(results) - successful

print("\n--- TASK 2 EVALUATION SUMMARY ---")
print("Total emails:", len(emails))
print("Successful:", successful)
print("Failed:", failed)

print("\nCategory counts:")
for category, count in category_counts.items():
    print(category, ":", count)

print("\nPriority counts:")
for priority, count in priority_counts.items():
    print(priority, ":", count)

print("\nResults saved to data/evaluation_results.json")
