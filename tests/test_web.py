from fastapi.testclient import TestClient

from ai_project_portfolio.web import create_app


def _client() -> TestClient:
    return TestClient(create_app())


class TestIndex:
    def test_serves_html(self) -> None:
        response = _client().get("/")
        assert response.status_code == 200
        assert "AI Project Portfolio" in response.text


class TestProjects:
    def test_lists_capstones(self) -> None:
        response = _client().get("/api/projects")
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 3
        assert {"rag-eval-dashboard", "agentic-research-assistant", "professional-copilot"} == {
            p["slug"] for p in body
        }

    def test_shows_one_capstone(self) -> None:
        response = _client().get("/api/projects/rag-eval-dashboard")
        assert response.status_code == 200
        assert response.json()["title"] == "RAG With Reranking and Eval Dashboard"

    def test_404_for_unknown_project(self) -> None:
        response = _client().get("/api/projects/not-a-real-project")
        assert response.status_code == 404


class TestPitchAndResume:
    def test_renders_a_pitch_document(self) -> None:
        response = _client().get("/api/projects/professional-copilot/pitch")
        assert response.status_code == 200
        assert "# AI Copilot for Professionals With Memory" in response.json()["pitch"]

    def test_generates_resume_bullets(self) -> None:
        response = _client().get("/api/projects/professional-copilot/resume")
        assert response.status_code == 200
        bullets = response.json()["bullets"]
        assert len(bullets) > 1
        assert bullets[0].startswith("Built AI Copilot for Professionals With Memory")


class TestRecommend:
    def test_recommends_rag_for_a_retrieval_focus(self) -> None:
        response = _client().get("/api/recommend", params={"focus": "retrieval"})
        assert response.status_code == 200
        assert response.json()["slug"] == "rag-eval-dashboard"


class TestProgress:
    def test_marking_a_week_done_updates_completion(self) -> None:
        client = _client()
        before = client.get("/api/progress/agentic-research-assistant").json()
        assert before["completion"] == 0.0

        mark_response = client.post(
            "/api/progress/agentic-research-assistant/mark",
            json={"week": 1, "done": True, "note": "bounded tool loop working"},
        )
        assert mark_response.status_code == 200
        body = mark_response.json()
        assert body["completion"] > 0.0
        first_week = next(m for m in body["milestones"] if m["week"] == 1)
        assert first_week["done"] is True
        assert first_week["note"] == "bounded tool loop working"

    def test_404_when_marking_an_unknown_project(self) -> None:
        response = _client().post(
            "/api/progress/not-a-real-project/mark", json={"week": 1, "done": True}
        )
        assert response.status_code == 404
