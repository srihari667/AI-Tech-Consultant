
def compare_scope(original_scope, updated_scope):
    """
    Compare original requirements with follow-up changes.
    """

    original_items = set(original_scope.get("project_requirements", []))
    updated_items = set(updated_scope.get("project_requirements", []))

    explicitly_removed = set(
        updated_scope.get("removed_requirements", [])
    )

    added = sorted(updated_items - original_items)
    removed = sorted(explicitly_removed)

    unchanged = sorted(original_items & updated_items)

    return {
        "added_requirements": added,
        "removed_requirements": removed,
        "unchanged_requirements": unchanged,
        "change_status": "Pending human review"
    }
