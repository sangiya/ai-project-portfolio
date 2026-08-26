"""Persisted progress tracking for capstone milestones.

Turns the static ``milestone_plan`` into something with actual state: mark
a week done, attach a note, and later ask how far along a capstone is.
State lives in a single JSON file on disk, keyed by project slug and week
number, so multiple capstones can be tracked from the same file without
a database.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .projects import Capstone

__all__ = ["MilestoneStatus", "ProgressTracker"]

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class MilestoneStatus:
    """One week's milestone, merged with its tracked completion state."""

    week: int
    milestone: str
    done: bool
    note: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "week": self.week,
            "milestone": self.milestone,
            "done": self.done,
            "note": self.note,
        }


class ProgressTracker:
    """Tracks milestone completion for capstones in a JSON file on disk."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def _load(self) -> dict[str, dict[str, dict[str, Any]]]:
        if not self.path.exists():
            return {}
        return dict(json.loads(self.path.read_text(encoding="utf-8")))

    def _save(self, data: dict[str, dict[str, dict[str, Any]]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def mark(self, project_slug: str, week: int, done: bool, note: str = "") -> None:
        """Record completion state for one week of one project."""
        data = self._load()
        project_state = data.setdefault(project_slug, {})
        project_state[str(week)] = {"done": done, "note": note}
        self._save(data)
        logger.info("Marked %s week %d done=%s", project_slug, week, done)

    def status(self, project: Capstone) -> list[MilestoneStatus]:
        """Merge ``project``'s milestone plan with tracked completion state.

        Weeks that were never marked default to not done with no note,
        rather than being omitted -- the caller always gets one entry per
        milestone in the plan.
        """
        tracked = self._load().get(project.slug, {})
        statuses: list[MilestoneStatus] = []
        for index, milestone in enumerate(project.milestones, start=1):
            entry = tracked.get(str(index), {})
            statuses.append(
                MilestoneStatus(
                    week=index,
                    milestone=milestone,
                    done=bool(entry.get("done", False)),
                    note=str(entry.get("note", "")),
                )
            )
        return statuses

    def completion(self, project: Capstone) -> float:
        """Fraction of ``project``'s milestones marked done, from 0.0 to 1.0."""
        statuses = self.status(project)
        if not statuses:
            return 0.0
        done_count = sum(1 for status in statuses if status.done)
        return done_count / len(statuses)
