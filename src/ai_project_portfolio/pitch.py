"""Render a Markdown project pitch from a capstone blueprint.

Turns the structured :class:`~ai_project_portfolio.projects.Capstone` data
into the document a reviewer or recruiter actually reads -- one artifact
generated from the single source of truth instead of a README written and
maintained by hand alongside it.
"""

from __future__ import annotations

from .projects import Capstone

__all__ = ["render_pitch"]


def render_pitch(project: Capstone) -> str:
    """Render ``project`` as a complete Markdown pitch document."""
    lines: list[str] = [f"# {project.title}", "", project.summary, ""]
    lines += ["## Problem", "", project.problem]

    lines += ["", "## Users", ""]
    lines += [f"- {user}" for user in project.users]

    lines += ["", "## Stack", ""]
    lines += [f"- {item}" for item in project.stack]

    lines += ["", "## Modules", ""]
    lines += [f"- {module}" for module in project.modules]

    lines += ["", "## Why This Matters For Interviews", ""]
    lines += [f"- {signal}" for signal in project.interview_signals]

    lines.append("")
    return "\n".join(lines)
