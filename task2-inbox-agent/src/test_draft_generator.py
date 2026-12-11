
from email_classifier import classify_email
from knowledge_client.client import ask_knowledge_brain
from drafting.draft_generator import generate_draft
import json

with open("../data/customer_emails.json", "r", encoding="utf-8") as file:
    emails = json.load(file)

# Test the first customer email
email = emails[0]

classification = classify_email(email)

knowledge_result = ask_knowledge_brain(email["body"])

draft_result = generate_draft(email, knowledge_result)

print("EMAIL ID:", email["email_id"])
print("CATEGORY:", classification["category"])
print("PRIORITY:", classification["priority"])
print("\nGENERATED EMAIL DRAFT:")
print(draft_result["draft"])
print("\nSTATUS:", draft_result["status"])
print("\nSOURCES:", draft_result["sources"])
