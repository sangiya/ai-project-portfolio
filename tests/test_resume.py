from __future__ import annotations

from ai_project_portfolio.projects import CAPSTONES
from ai_project_portfolio.resume import generate_resume_bullets

PROJECT = CAPSTONES["professional-copilot"]


class TestGenerateResumeBullets:
    def test_first_bullet_names_the_project_and_summary(self) -> None:
        bullets = generate_resume_bullets(PROJECT)
        assert bullets[0] == f"Built {PROJECT.title} -- {PROJECT.summary}"

    def test_one_bullet_per_interview_signal_follows(self) -> None:
        bullets = generate_resume_bullets(PROJECT)
        assert len(bullets) == 1 + len(PROJECT.interview_signals)
        for signal, bullet in zip(PROJECT.interview_signals, bullets[1:], strict=True):
            assert bullet == f"Demonstrated: {signal}"
