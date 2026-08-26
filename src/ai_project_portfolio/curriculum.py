"""Curriculum data for the AI engineer portfolio repo."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Final

LEARNING_SOURCE: Final[str] = "Agentic_AI_Engineer_WeekWise_PlanSheet_2025 1.pdf"


@dataclass(frozen=True, slots=True)
class Phase:
    name: str
    weeks: tuple[str, ...]
    focus: tuple[str, ...]
    outcome: str

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["weeks"] = list(self.weeks)
        payload["focus"] = list(self.focus)
        return payload


PHASES: Final[tuple[Phase, ...]] = (
    Phase(
        name="Month 1: Foundations and RAG",
        weeks=("Week 1", "Week 2", "Week 3", "Week 4"),
        focus=(
            "Python setup, notebooks, Pandas, NumPy, and OOP refresh",
            "Prompt engineering, JSON outputs, and schema-based prompts",
            "Vector databases, embeddings, metadata filters, and rerankers",
            "Document ingestion, chunking, and PDF-grounded question answering",
        ),
        outcome="Produce a working RAG-style Q&A prototype with structured outputs.",
    ),
    Phase(
        name="Month 2: Agentic Systems",
        weeks=("Week 5", "Week 6", "Week 7", "Week 8"),
        focus=(
            "LangChain basics, memory models, and simple tool use",
            "LangGraph workflows and debugging patterns",
            "RAG agents and real-time graph-based applications",
            "CrewAI, Agno, MCP overview, and multi-agent coordination",
        ),
        outcome="Produce at least one agent that uses tools, memory, or workflow routing.",
    ),
    Phase(
        name="Month 3: Safety, Evals, and Deployment",
        weeks=("Week 9", "Week 10"),
        focus=(
            "Guardrails, evals, grounding, logging, and monitoring",
            "Serving through Ollama or APIs, Docker packaging, and cloud basics",
        ),
        outcome="Ship one recruiter-facing capstone with safety, evaluation, and deployability.",
    ),
)
