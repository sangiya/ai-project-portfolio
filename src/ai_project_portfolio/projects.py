"""Capstone blueprints for the portfolio repo."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class Capstone:
    slug: str
    title: str
    summary: str
    problem: str
    users: tuple[str, ...]
    stack: tuple[str, ...]
    modules: tuple[str, ...]
    milestones: tuple[str, ...]
    interview_signals: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        payload = asdict(self)
        for key in ("users", "stack", "modules", "milestones", "interview_signals"):
            payload[key] = list(payload[key])
        return payload


CAPSTONES: Final[dict[str, Capstone]] = {
    "rag-eval-dashboard": Capstone(
        slug="rag-eval-dashboard",
        title="RAG With Reranking and Eval Dashboard",
        summary=(
            "A document-grounded assistant that surfaces retrieval quality and answer faithfulness."
        ),
        problem=(
            "Most RAG demos answer questions but do not prove whether the answer was "
            "grounded or the retriever was configured well."
        ),
        users=("AI engineer recruiter", "technical interviewer", "internal knowledge worker"),
        stack=("Python", "RAG engine", "reranker", "evaluation metrics", "dashboard UI"),
        modules=(
            "document ingestion",
            "chunking configuration",
            "hybrid retrieval and reranking",
            "answer generation",
            "evaluation dashboard",
        ),
        milestones=(
            "Load and chunk a small document corpus.",
            "Add retrieval and reranking with measurable scores.",
            "Track hit rate, MRR, and groundedness-style checks.",
            "Expose results in a simple dashboard or report view.",
        ),
        interview_signals=(
            "Understands retrieval quality rather than prompt-only tuning.",
            "Can explain metrics and dataset tradeoffs.",
            "Knows how to verify citations and answer grounding.",
        ),
    ),
    "agentic-research-assistant": Capstone(
        slug="agentic-research-assistant",
        title="Agentic Research Assistant With Citations and Guardrails",
        summary=(
            "A tool-using assistant that gathers sources, summarizes them, and applies "
            "safety checks."
        ),
        problem=(
            "Many agent demos browse and summarize, but they rarely show controlled tool "
            "use, source handling, and safety boundaries together."
        ),
        users=("knowledge worker", "analyst", "engineering manager"),
        stack=(
            "Python",
            "tool-calling agent",
            "web or local search",
            "guardrails",
            "citation formatter",
        ),
        modules=(
            "task planner",
            "source retrieval",
            "citation collector",
            "prompt-injection defense",
            "final answer composer",
        ),
        milestones=(
            "Define a bounded tool-calling loop.",
            "Add source collection and citation formatting.",
            "Reject unsafe or prompt-injected content paths.",
            "Record trace output for debugging and demos.",
        ),
        interview_signals=(
            "Can reason about tool safety and bounded loops.",
            "Can explain why citations matter in production assistants.",
            "Shows debugging mindset through traces and stop reasons.",
        ),
    ),
    "professional-copilot": Capstone(
        slug="professional-copilot",
        title="AI Copilot for Professionals With Memory",
        summary=(
            "A document-aware copilot that answers questions, summarizes uploads, and "
            "retains useful long-term context."
        ),
        problem=(
            "A practical copilot must combine retrieval, memory, task summarization, and "
            "polished user experience rather than one-off prompts."
        ),
        users=("operations lead", "sales manager", "founder", "support team"),
        stack=("Python", "RAG", "memory strategy", "agent orchestration", "chat UI or API"),
        modules=(
            "file upload and parsing",
            "memory policy",
            "question answering",
            "task summarization",
            "session or user profile management",
        ),
        milestones=(
            "Support document upload and retrieval over those documents.",
            "Choose and justify a memory strategy.",
            "Add summarization and follow-up question handling.",
            "Package the copilot as a deployable demo.",
        ),
        interview_signals=(
            "Can distinguish short-term memory from persistent memory.",
            "Can explain user-facing product tradeoffs, not only model internals.",
            "Demonstrates system integration across multiple AI patterns.",
        ),
    ),
}
