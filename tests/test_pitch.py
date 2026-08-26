from __future__ import annotations

from ai_project_portfolio.pitch import render_pitch
from ai_project_portfolio.projects import CAPSTONES

PROJECT = CAPSTONES["rag-eval-dashboard"]


class TestRenderPitch:
    def test_starts_with_a_title_heading(self) -> None:
        output = render_pitch(PROJECT)
        assert output.startswith(f"# {PROJECT.title}")

    def test_includes_the_summary_and_problem(self) -> None:
        output = render_pitch(PROJECT)
        assert PROJECT.summary in output
        assert "## Problem" in output
        assert PROJECT.problem in output

    def test_lists_every_user(self) -> None:
        output = render_pitch(PROJECT)
        for user in PROJECT.users:
            assert f"- {user}" in output

    def test_lists_every_stack_item(self) -> None:
        output = render_pitch(PROJECT)
        for item in PROJECT.stack:
            assert f"- {item}" in output

    def test_lists_every_module(self) -> None:
        output = render_pitch(PROJECT)
        for module in PROJECT.modules:
            assert f"- {module}" in output

    def test_lists_every_interview_signal_under_its_own_heading(self) -> None:
        output = render_pitch(PROJECT)
        assert "## Why This Matters For Interviews" in output
        for signal in PROJECT.interview_signals:
            assert f"- {signal}" in output
