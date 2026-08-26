from __future__ import annotations

from ai_project_portfolio.progress import ProgressTracker
from ai_project_portfolio.projects import CAPSTONES

PROJECT = CAPSTONES["rag-eval-dashboard"]


class TestProgressTrackerStatus:
    def test_unmarked_project_reports_every_milestone_as_not_done(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        statuses = tracker.status(PROJECT)
        assert len(statuses) == len(PROJECT.milestones)
        assert all(not status.done for status in statuses)
        assert all(status.note == "" for status in statuses)

    def test_status_preserves_milestone_text_and_week_order(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        statuses = tracker.status(PROJECT)
        assert [status.week for status in statuses] == [1, 2, 3, 4]
        assert statuses[0].milestone == PROJECT.milestones[0]

    def test_marking_a_week_done_is_reflected_in_status(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        tracker.mark(PROJECT.slug, 1, done=True, note="Loaded corpus")
        statuses = tracker.status(PROJECT)
        assert statuses[0].done is True
        assert statuses[0].note == "Loaded corpus"
        assert statuses[1].done is False

    def test_marking_persists_across_tracker_instances(self, tmp_path) -> None:
        path = tmp_path / "progress.json"
        ProgressTracker(path).mark(PROJECT.slug, 2, done=True)
        reloaded = ProgressTracker(path)
        assert reloaded.status(PROJECT)[1].done is True

    def test_marking_one_project_does_not_affect_another(self, tmp_path) -> None:
        other_project = CAPSTONES["agentic-research-assistant"]
        path = tmp_path / "progress.json"
        tracker = ProgressTracker(path)
        tracker.mark(PROJECT.slug, 1, done=True)
        assert all(not status.done for status in tracker.status(other_project))

    def test_re_marking_a_week_overwrites_the_previous_state(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        tracker.mark(PROJECT.slug, 1, done=True, note="first pass")
        tracker.mark(PROJECT.slug, 1, done=False, note="reverted")
        status = tracker.status(PROJECT)[0]
        assert status.done is False
        assert status.note == "reverted"


class TestProgressTrackerCompletion:
    def test_completion_is_zero_when_nothing_is_marked(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        assert tracker.completion(PROJECT) == 0.0

    def test_completion_reflects_the_fraction_of_done_milestones(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        tracker.mark(PROJECT.slug, 1, done=True)
        tracker.mark(PROJECT.slug, 2, done=True)
        assert tracker.completion(PROJECT) == 0.5

    def test_completion_is_one_when_every_milestone_is_done(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        for week in range(1, len(PROJECT.milestones) + 1):
            tracker.mark(PROJECT.slug, week, done=True)
        assert tracker.completion(PROJECT) == 1.0


class TestMilestoneStatusAsDict:
    def test_as_dict_includes_every_field(self, tmp_path) -> None:
        tracker = ProgressTracker(tmp_path / "progress.json")
        tracker.mark(PROJECT.slug, 1, done=True, note="n")
        payload = tracker.status(PROJECT)[0].as_dict()
        assert payload == {"week": 1, "milestone": PROJECT.milestones[0], "done": True, "note": "n"}
