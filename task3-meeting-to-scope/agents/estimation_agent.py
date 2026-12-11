
def estimate_project(scope):
    """
    Create developer tasks from actual project requirements.
    Hours remain unconfirmed until a developer reviews them.
    """

    tasks = []

    requirements = scope.get("project_requirements", [])

    for requirement in requirements:
        tasks.append({
            "task": requirement,
            "estimated_hours": None,
            "estimation_status": "Pending developer review",
            "assumption": "Developer must review the technical requirements before estimating."
        })

    return {
        "development_tasks": tasks,
        "total_estimated_hours": None,
        "estimation_status": "Pending human review",
        "note": "No development hours have been invented."
    }
