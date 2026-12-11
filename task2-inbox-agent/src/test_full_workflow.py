
import json

from email_classifier import classify_email
from knowledge_client.client import ask_knowledge_brain
from drafting.draft_generator import generate_draft
from review.review_manager import review_draft
from feedback.feedback_manager import save_feedback

# 1. Read customer emails
with open("../data/customer_emails.json", "r", encoding="utf-8") as file:
    emails = json.load(file)

email = emails[0]

# 2. Classify the email
classification = classify_email(email)

# 3. Retrieve information from Task 1
knowledge_result = ask_knowledge_brain(email["body"])

# 4. Generate a reply draft
draft_result = generate_draft(email, knowledge_result)

# 5. Simulate human approval for testing
review_result = review_draft(
    email_id=email["email_id"],
    draft=draft_result["draft"],
    decision="approved"
)

# 6. Save reviewer feedback
saved_feedback = save_feedback(review_result)

# Display results
print("\n--- TASK 2 COMPLETE WORKFLOW ---")
print("Email ID:", email["email_id"])
print("Category:", classification["category"])
print("Priority:", classification["priority"])
print("Draft status:", draft_result["status"])
print("Review decision:", saved_feedback["decision"])
print("Feedback saved successfully.")
