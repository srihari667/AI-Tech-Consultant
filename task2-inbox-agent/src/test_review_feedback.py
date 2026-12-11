
from review.review_manager import review_draft
from feedback.feedback_manager import save_feedback

draft = "Hello, thank you for contacting us."

# Test approval
approved = review_draft(
    "EMAIL001", draft, "approved"
)
save_feedback(approved)

# Test editing
edited = review_draft(
    "EMAIL002",
    draft,
    "edited",
    edited_draft="Hello, we have updated your request."
)
save_feedback(edited)

# Test rejection
rejected = review_draft(
    "EMAIL003", draft, "rejected"
)
save_feedback(rejected)

print("Approval:", approved["decision"])
print("Editing:", edited["decision"])
print("Rejection:", rejected["decision"])
print("All review tests completed.")
