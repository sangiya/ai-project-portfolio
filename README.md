# ai-project-portfolio

Capstone planning, progress tracking, and portfolio packaging for
production-style AI projects: pick a capstone, track weekly milestone
completion against real state on disk, and generate the pitch document and
resume bullets from the same source of truth.

## Why it exists

- **Milestone tracking is real state, not a static plan.** `milestone_plan`
  describes the weeks; `ProgressTracker` persists which weeks are actually
  done, with notes, to a JSON file -- so `progress` reports genuine
  completion percentage instead of just re-printing the plan.
- **The pitch document and resume bullets are generated, not hand-written.**
  `render_pitch` and `generate_resume_bullets` both derive from the same
  `Capstone` blueprint that drives `show` and `checklist` -- one source of
  truth instead of a README that drifts from the project data it describes.
- **Three capstone blueprints cover the three portfolio-defining patterns.**
  `rag-eval-dashboard` (retrieval quality), `agentic-research-assistant`
  (tool use and safety), and `professional-copilot` (memory and product
  integration) are deliberately distinct enough that picking one is a real
  scoping decision, not a coin flip.

## Architecture

```
ai_project_portfolio/
├── curriculum.py    Month-by-month learning roadmap data
├── projects.py         Capstone blueprints (Capstone, CAPSTONES)
├── planner.py              Lookup/recommendation helpers over the blueprints
├── progress.py                 Persisted milestone completion (ProgressTracker)
├── pitch.py                        Capstone -> Markdown pitch document
├── resume.py                           Capstone -> resume bullet points
├── web.py                                  Local web UI (optional [web] extra)
└── cli.py                                     Command-line entry point
```

## Install

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

```powershell
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

No runtime dependencies. Add `[web]` to the extras above (e.g.
`.[dev,web]`) for the local web UI covered below.

## Usage

### Web UI

```bash
ai-project-portfolio serve
```

Opens `http://127.0.0.1:8000`: pick a capstone, watch its milestone
progress bar update as you check weeks done, browse the packaging
checklist, get a focus-area recommendation, and render the pitch document
or resume bullets on demand -- the same `planner.py`/`progress.py`/
`pitch.py`/`resume.py` functions the CLI already exposes. Progress marked
through the UI is written to a fresh scratch file per server run, never
the CLI's default `.portfolio_progress.json`, so the demo never overwrites
real tracked progress.

### Pick and inspect a capstone

```bash
ai-project-portfolio projects
ai-project-portfolio show --project rag-eval-dashboard
ai-project-portfolio recommend --focus agent
ai-project-portfolio milestones --project rag-eval-dashboard
ai-project-portfolio checklist --project rag-eval-dashboard
```

### Track real progress

```bash
ai-project-portfolio track --project rag-eval-dashboard --week 1 --done --note "Loaded a 20-doc corpus"
ai-project-portfolio progress --project rag-eval-dashboard
```

```
RAG With Reranking and Eval Dashboard: 50% complete
[x] week 1: Load and chunk a small document corpus.
      note: Loaded a 20-doc corpus
[x] week 2: Add retrieval and reranking with measurable scores.
[ ] week 3: Track hit rate, MRR, and groundedness-style checks.
[ ] week 4: Expose results in a simple dashboard or report view.
```

### Generate portfolio artifacts

```bash
ai-project-portfolio pitch --project rag-eval-dashboard    # Markdown pitch doc
ai-project-portfolio resume --project rag-eval-dashboard   # resume bullets
```

### Library

```python
from ai_project_portfolio import CAPSTONES, ProgressTracker, render_pitch

project = CAPSTONES["rag-eval-dashboard"]
tracker = ProgressTracker(".portfolio_progress.json")
tracker.mark(project.slug, week=1, done=True, note="Loaded corpus")
print(tracker.completion(project))
print(render_pitch(project))
```

## Design notes

**Progress state is keyed by project slug and week number in one JSON file.**
Multiple capstones can be tracked from the same file without a database;
`ProgressTracker.status` always returns one entry per milestone in the plan,
defaulting unmarked weeks to not-done rather than omitting them.

**`AppSpec`-style validation lives in the blueprint, not the CLI.** `recommend_project`
normalizes free-text focus areas (`"rag"`, `"eval"`, `"agent"`, `"safety"`, ...)
to one of the three capstones rather than requiring an exact slug match, since
a recruiter-facing "what should I build" flow should tolerate loose input.

**Pitch and resume generation share the blueprint, not each other's output.**
Both read directly from `Capstone` fields so that editing `projects.py` is
the only place a capstone's story needs to change.

## Development

```bash
pytest                    # 39 tests, no network required
ruff check src tests
ruff format --check src tests
mypy                      # strict
```

## License

MIT © sangiya
