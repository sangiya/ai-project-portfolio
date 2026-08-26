from ai_project_portfolio.cli import main


def test_info_json(capsys) -> None:
    assert main(["info", "--json"]) == 0
    assert '"status": "active"' in capsys.readouterr().out


def test_roadmap_text(capsys) -> None:
    assert main(["roadmap"]) == 0
    assert "Month 1: Foundations and RAG" in capsys.readouterr().out


def test_projects_json(capsys) -> None:
    assert main(["projects", "--json"]) == 0
    output = capsys.readouterr().out
    assert '"slug": "rag-eval-dashboard"' in output


def test_show_json(capsys) -> None:
    assert main(["show", "--project", "professional-copilot", "--json"]) == 0
    output = capsys.readouterr().out
    assert '"title": "AI Copilot for Professionals With Memory"' in output


def test_show_text(capsys) -> None:
    assert main(["show", "--project", "rag-eval-dashboard"]) == 0
    output = capsys.readouterr().out
    assert "problem:" in output
    assert "stack:" in output


def test_milestones_text(capsys) -> None:
    assert main(["milestones", "--project", "rag-eval-dashboard"]) == 0
    output = capsys.readouterr().out
    assert "week 1:" in output


def test_checklist_text(capsys) -> None:
    assert main(["checklist", "--project", "rag-eval-dashboard"]) == 0
    output = capsys.readouterr().out
    assert "README with architecture diagram" in output


def test_recommend_json(capsys) -> None:
    assert main(["recommend", "--focus", "rag", "--json"]) == 0
    output = capsys.readouterr().out
    assert '"slug": "rag-eval-dashboard"' in output


def test_track_and_progress(tmp_path, capsys) -> None:
    progress_file = str(tmp_path / "progress.json")
    assert (
        main(
            [
                "track",
                "--project",
                "rag-eval-dashboard",
                "--week",
                "1",
                "--done",
                "--note",
                "Loaded corpus",
                "--progress-file",
                progress_file,
            ]
        )
        == 0
    )
    track_output = capsys.readouterr().out
    assert "marked rag-eval-dashboard week 1 done=True" in track_output

    assert (
        main(["progress", "--project", "rag-eval-dashboard", "--progress-file", progress_file]) == 0
    )
    progress_output = capsys.readouterr().out
    assert "25% complete" in progress_output
    assert "[x] week 1:" in progress_output
    assert "note: Loaded corpus" in progress_output


def test_progress_json(tmp_path, capsys) -> None:
    progress_file = str(tmp_path / "progress.json")
    assert (
        main(
            [
                "progress",
                "--project",
                "rag-eval-dashboard",
                "--progress-file",
                progress_file,
                "--json",
            ]
        )
        == 0
    )
    output = capsys.readouterr().out
    assert '"completion": 0.0' in output


def test_pitch_command(capsys) -> None:
    assert main(["pitch", "--project", "rag-eval-dashboard"]) == 0
    output = capsys.readouterr().out
    assert "# RAG With Reranking and Eval Dashboard" in output


def test_resume_command(capsys) -> None:
    assert main(["resume", "--project", "rag-eval-dashboard"]) == 0
    output = capsys.readouterr().out
    assert output.startswith("- Built RAG With Reranking and Eval Dashboard")
