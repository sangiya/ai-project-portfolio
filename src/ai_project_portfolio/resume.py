"""Generate resume-ready bullet points from a capstone blueprint.

Turns a capstone's summary and interview signals into short, resume-style
bullet lines -- the last step in going from "I built something" to
"here is the sentence that goes on my resume."
"""

from __future__ import annotations

from .projects import Capstone

__all__ = ["generate_resume_bullets"]


def generate_resume_bullets(project: Capstone) -> list[str]:
    """Turn ``project``'s summary and interview signals into resume bullets."""
    bullets = [f"Built {project.title} -- {project.summary}"]
    bullets.extend(f"Demonstrated: {signal}" for signal in project.interview_signals)
    return bullets
