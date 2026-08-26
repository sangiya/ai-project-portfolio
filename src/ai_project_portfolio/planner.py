"""Planning helpers for portfolio capstones."""

from __future__ import annotations

from .projects import CAPSTONES, Capstone


def list_projects() -> list[dict[str, str]]:
    return [
        {"slug": project.slug, "title": project.title, "summary": project.summary}
        for project in CAPSTONES.values()
    ]


def get_project(slug: str) -> Capstone:
    if slug not in CAPSTONES:
        raise ValueError(f"unknown project {slug!r}; expected one of {sorted(CAPSTONES)}")
    return CAPSTONES[slug]


def portfolio_checklist(project: Capstone) -> list[dict[str, str]]:
    return [
        {
            "item": "README with architecture diagram or section",
            "why": "Shows system thinking fast.",
        },
        {
            "item": "Runnable demo command or API entry point",
            "why": "Lets reviewers verify the project quickly.",
        },
        {"item": "Sample dataset or document corpus", "why": "Makes the demo reproducible."},
        {
            "item": "Trace, logs, or evaluation output",
            "why": "Demonstrates debugging discipline.",
        },
        {"item": "Safety or failure-mode note", "why": "Shows production maturity."},
        {
            "item": "Deployment note or Docker path",
            "why": "Shows the project is not notebook-only.",
        },
        {
            "item": "Short project walkthrough video",
            "why": "Improves recruiter and interviewer consumption.",
        },
        {
            "item": "Resume bullet draft",
            "why": "Turns the build into interview-ready storytelling.",
        },
    ]


def milestone_plan(project: Capstone) -> list[dict[str, object]]:
    plan: list[dict[str, object]] = []
    for index, milestone in enumerate(project.milestones, start=1):
        plan.append(
            {
                "week": index,
                "milestone": milestone,
                "deliverable": f"{project.slug}-week-{index}",
            }
        )
    return plan


def recommend_project(focus: str) -> Capstone:
    normalized = focus.lower()
    if normalized in {"rag", "retrieval", "eval", "evaluation"}:
        return CAPSTONES["rag-eval-dashboard"]
    if normalized in {"agent", "agents", "research", "safety"}:
        return CAPSTONES["agentic-research-assistant"]
    return CAPSTONES["professional-copilot"]
