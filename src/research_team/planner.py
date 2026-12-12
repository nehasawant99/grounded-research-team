class PlanError(ValueError):
    """Raised when a generated task plan fails validation or bounds."""


def parse_plan(questions: list[str], max_tasks: int = 5) -> list[dict]:
    """Normalize sub-questions into task dicts T1..Tn within max_tasks."""
    if max_tasks < 1:
        raise PlanError("max_tasks must be at least 1")
    if not isinstance(questions, list):
        raise PlanError("questions must be a list")

    tasks: list[dict] = []
    seen: set[str] = set()

    for raw in questions:
        if not isinstance(raw, str):
            continue
        cleaned = " ".join(raw.strip().split())
        if not cleaned:
            continue
        key = cleaned.casefold()
        if key in seen:
            continue
        seen.add(key)
        tasks.append({"id": f"T{len(tasks) + 1}", "question": cleaned})
        if len(tasks) > max_tasks:
            raise PlanError(f"plan exceeded max_tasks ({max_tasks})")

    if not tasks:
        raise PlanError("plan must contain at least one valid question")

    return tasks