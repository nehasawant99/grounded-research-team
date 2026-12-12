import json
from .budget import Budget, BudgetExceeded
from .checker import check_report
from .handoff import handoff
from .memory import Memory
from .planner import parse_plan
from .tools import ToolBox

DEMO_CORPUS = {
    "shared memory": {
        "url": "http://www.example.com/shared-memory/?utm_source=demo&b=2&a=1#sec",
        "title": "Shared Memory Architecture Notes",
        "quote": "Canonical URLs map duplicate links to one source while deduplicating repeated quotes.",
    },
    "budget guards": {
        "url": "https://docs.example.org/budgets/?ref=home",
        "title": "Token and Call Budget Controls",
        "quote": "Pre-call budget checks enforce total, call, and per-role caps before model execution.",
    },
}


def run_demo(topic: str = "shared memory and budget guards") -> dict:
    budget = Budget(total_tokens=20000, per_role={"researcher": 8000, "writer": 6000}, max_calls=10)
    memory = Memory()
    toolbox = ToolBox(
        tools={
            "lookup_notes": lambda key: DEMO_CORPUS.get(
                key,
                {
                    "url": "https://example.com/fallback",
                    "title": "Fallback Reference",
                    "quote": "Grounded notes keep multi-agent summaries tied to verifiable quotes.",
                },
            )
        },
        max_calls_per_agent=5,
    )

    tasks = parse_plan(
        [
            "How does shared memory normalize URLs and deduplicate quotes?",
            "How do budget checks protect multi-agent runs?",
        ],
        max_tasks=4,
    )

    keys = ["shared memory", "budget guards"]
    for idx, task in enumerate(tasks):
        agent_name = f"researcher:{task['id']}"
        try:
            budget.check(agent_name)
        except BudgetExceeded:
            break

        def worker(ctx: dict, k: str = keys[idx % len(keys)], tid: str = task["id"], ag: str = agent_name) -> dict:
            res = toolbox.call(ag, "lookup_notes", {"key": k})
            item = res["data"]
            return {
                "task_id": tid,
                "agent": ag,
                "claim": ctx["question"],
                "quote": item["quote"],
                "url": item["url"],
                "title": item["title"],
            }

        note_payload = handoff(worker, {"question": task["question"]}, retries=1)
        memory.add(note_payload)
        budget.charge(agent_name, 120)

    source_lookup = {
        src["id"]: {"quotes": [n["quote"] for n in memory.notes if n["source"] == src["id"]]}
        for src in memory.source_list()
    }

    report = (
        "Canonical URLs map duplicate links to one source while deduplicating repeated quotes. [S1] "
        "Pre-call budget checks enforce total, call, and per-role caps before model execution. [S2]"
    )
    check = check_report(report, source_lookup, min_overlap=0.3)

    return {
        "topic": topic,
        "sources": memory.source_list(),
        "notes_count": len(memory.notes),
        "check": check,
        "budget_summary": budget.summary(),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))