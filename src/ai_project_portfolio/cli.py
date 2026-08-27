"""Command-line entry point for ai-project-portfolio."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .curriculum import LEARNING_SOURCE, PHASES
from .pitch import render_pitch
from .planner import (
    get_project,
    list_projects,
    milestone_plan,
    portfolio_checklist,
    recommend_project,
)
from .progress import ProgressTracker
from .resume import generate_resume_bullets

_DEFAULT_PROGRESS_FILE = ".portfolio_progress.json"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-project-portfolio",
        description="Polished end-to-end capstones for agentic AI portfolio work",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    info = subcommands.add_parser("info", help="print repo metadata")
    info.add_argument("--json", action="store_true")

    roadmap = subcommands.add_parser("roadmap", help="print month-by-month roadmap")
    roadmap.add_argument("--json", action="store_true")

    projects = subcommands.add_parser("projects", help="list capstone options")
    projects.add_argument("--json", action="store_true")

    show = subcommands.add_parser("show", help="show one capstone blueprint")
    show.add_argument("--project", required=True)
    show.add_argument("--json", action="store_true")

    milestones = subcommands.add_parser("milestones", help="show weekly milestones for a capstone")
    milestones.add_argument("--project", required=True)
    milestones.add_argument("--json", action="store_true")

    checklist = subcommands.add_parser("checklist", help="show portfolio packaging checklist")
    checklist.add_argument("--project", required=True)
    checklist.add_argument("--json", action="store_true")

    recommend = subcommands.add_parser("recommend", help="recommend a capstone from a focus area")
    recommend.add_argument("--focus", required=True)
    recommend.add_argument("--json", action="store_true")

    track = subcommands.add_parser("track", help="mark a milestone week done or not done")
    track.add_argument("--project", required=True)
    track.add_argument("--week", required=True, type=int)
    track.add_argument("--done", action=argparse.BooleanOptionalAction, required=True)
    track.add_argument("--note", default="")
    track.add_argument("--progress-file", default=_DEFAULT_PROGRESS_FILE)

    progress = subcommands.add_parser("progress", help="show tracked milestone progress")
    progress.add_argument("--project", required=True)
    progress.add_argument("--progress-file", default=_DEFAULT_PROGRESS_FILE)
    progress.add_argument("--json", action="store_true")

    pitch = subcommands.add_parser("pitch", help="render a Markdown pitch document")
    pitch.add_argument("--project", required=True)

    resume = subcommands.add_parser("resume", help="generate resume bullet points")
    resume.add_argument("--project", required=True)

    serve_cmd = subcommands.add_parser(
        "serve", help="run the local web UI (requires the [web] extra)"
    )
    serve_cmd.add_argument("--host", default="127.0.0.1")
    serve_cmd.add_argument("--port", type=int, default=8000)

    return parser


def _info_payload() -> dict[str, object]:
    return {
        "repo": "ai-project-portfolio",
        "learning_source": LEARNING_SOURCE,
        "phases": len(PHASES),
        "projects": len(list_projects()),
        "status": "active",
    }


def _run_track(args: argparse.Namespace) -> int:
    tracker = ProgressTracker(args.progress_file)
    tracker.mark(args.project, args.week, args.done, args.note)
    print(f"marked {args.project} week {args.week} done={args.done}")
    return 0


def _run_progress(args: argparse.Namespace) -> int:
    project = get_project(args.project)
    tracker = ProgressTracker(args.progress_file)
    statuses = tracker.status(project)
    completion = tracker.completion(project)
    if args.json:
        payload = {
            "project": project.slug,
            "completion": completion,
            "milestones": [status.as_dict() for status in statuses],
        }
        print(json.dumps(payload, indent=2))
        return 0
    print(f"{project.title}: {completion:.0%} complete")
    for status in statuses:
        marker = "x" if status.done else " "
        print(f"[{marker}] week {status.week}: {status.milestone}")
        if status.note:
            print(f"      note: {status.note}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    if args.command == "info":
        info_payload = _info_payload()
        if args.json:
            print(json.dumps(info_payload, indent=2))
            return 0
        print("AI Project Portfolio")
        print("reference:", info_payload["learning_source"])
        print("phases:", info_payload["phases"])
        print("projects:", info_payload["projects"])
        print("status:", info_payload["status"])
        return 0

    if args.command == "roadmap":
        if args.json:
            print(json.dumps([phase.as_dict() for phase in PHASES], indent=2))
            return 0
        for phase in PHASES:
            print(phase.name)
            print("  weeks:", ", ".join(phase.weeks))
            for focus in phase.focus:
                print(f"  - {focus}")
            print("  outcome:", phase.outcome)
            print()
        return 0

    if args.command == "projects":
        project_summaries = list_projects()
        if args.json:
            print(json.dumps(project_summaries, indent=2))
            return 0
        for summary in project_summaries:
            print(f"- {summary['slug']}: {summary['title']}")
            print(f"  {summary['summary']}")
        return 0

    if args.command == "show":
        capstone = get_project(args.project)
        if args.json:
            print(json.dumps(capstone.as_dict(), indent=2))
            return 0
        print(capstone.title)
        print("problem:", capstone.problem)
        print("users:", ", ".join(capstone.users))
        print("stack:", ", ".join(capstone.stack))
        print("modules:", ", ".join(capstone.modules))
        return 0

    if args.command == "milestones":
        milestone_items = milestone_plan(get_project(args.project))
        if args.json:
            print(json.dumps(milestone_items, indent=2))
            return 0
        for milestone_item in milestone_items:
            print(f"week {milestone_item['week']}: {milestone_item['milestone']}")
            print(f"  deliverable: {milestone_item['deliverable']}")
        return 0

    if args.command == "checklist":
        checklist_items = portfolio_checklist(get_project(args.project))
        if args.json:
            print(json.dumps(checklist_items, indent=2))
            return 0
        for checklist_item in checklist_items:
            print(f"- {checklist_item['item']}")
            print(f"  why: {checklist_item['why']}")
        return 0

    if args.command == "recommend":
        recommended = recommend_project(args.focus)
        if args.json:
            print(json.dumps(recommended.as_dict(), indent=2))
            return 0
        print(f"recommended: {recommended.slug}")
        print(recommended.title)
        print(recommended.summary)
        return 0

    if args.command == "track":
        return _run_track(args)

    if args.command == "progress":
        return _run_progress(args)

    if args.command == "pitch":
        print(render_pitch(get_project(args.project)))
        return 0

    if args.command == "resume":
        for bullet in generate_resume_bullets(get_project(args.project)):
            print(f"- {bullet}")
        return 0

    if args.command == "serve":
        try:
            import uvicorn

            from .web import create_app
        except ImportError:
            print(
                "the web UI needs the [web] extra: pip install 'ai-project-portfolio[web]'",
                file=sys.stderr,
            )
            return 1
        uvicorn.run(create_app(), host=args.host, port=args.port)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
