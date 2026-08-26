"""AI Project Portfolio."""

from .cli import main
from .curriculum import LEARNING_SOURCE, PHASES
from .pitch import render_pitch
from .planner import (
    get_project,
    list_projects,
    milestone_plan,
    portfolio_checklist,
    recommend_project,
)
from .progress import MilestoneStatus, ProgressTracker
from .projects import CAPSTONES, Capstone
from .resume import generate_resume_bullets

__all__ = [
    "CAPSTONES",
    "LEARNING_SOURCE",
    "PHASES",
    "Capstone",
    "MilestoneStatus",
    "ProgressTracker",
    "generate_resume_bullets",
    "get_project",
    "list_projects",
    "main",
    "milestone_plan",
    "portfolio_checklist",
    "recommend_project",
    "render_pitch",
]
