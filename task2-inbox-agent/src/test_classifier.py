
import json
from email_classifier import classify_email

with open("../data/customer_emails.json", "r", encoding="utf-8") as file:
    emails = json.load(file)

for email in emails:
    result = classify_email(email)

    print(
        result["email_id"],
        "| Category:", result["category"],
        "| Priority:", result["priority"]
    )

print("\nTotal emails classified:", len(emails))