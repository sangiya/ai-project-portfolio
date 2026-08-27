"""A local, single-user web UI over the capstone planning and tracking tools.

No auth, no persistence beyond a scratch JSON file, no multi-tenancy -- a
developer/learning tool run on one machine. FastAPI serves both the JSON
endpoints and a single static HTML/JS page directly.

Progress marked through the UI is written to a fresh scratch file per app
instance, under the OS temp folder, rather than the CLI's default
``.portfolio_progress.json`` -- so running the demo server never overwrites
a user's real tracked progress, and repeated test runs never see progress
left over from a previous run.
"""

from __future__ import annotations

import tempfile
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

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

__all__ = ["create_app"]


class MarkRequest(BaseModel):
    week: int
    done: bool
    note: str = ""


_PAGE = (
    """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AI Project Portfolio</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; color: #18181b; }
  h1 { font-size: 1.25rem; }
  h2 { font-size: 1rem; margin-top: 2.5rem; border-top: 1px solid #e4e4e7; padding-top: 1.5rem; }
  select, input { font-size: 0.85rem; padding: 0.4rem; border: 1px solid #d4d4d8; border-radius: 6px; margin-top: 0.3rem; }
  button { background: #18181b; color: white; border: none; border-radius: 6px; padding: 0.4rem 0.9rem; cursor: pointer; font-size: 0.85rem; margin-top: 0.5rem; margin-right: 0.4rem; }
  button:hover { background: #3f3f46; }
  .card { border: 1px solid #e4e4e7; border-radius: 8px; padding: 0.75rem 1rem; margin-top: 0.75rem; font-size: 0.85rem; }
  .milestone { display: flex; align-items: center; gap: 0.6rem; padding: 0.4rem 0; border-bottom: 1px solid #f4f4f5; }
  .milestone.done { color: #047857; }
  .bar { background: #e4e4e7; border-radius: 6px; height: 10px; overflow: hidden; margin-top: 0.5rem; }
  .bar-fill { background: #047857; height: 100%; }
  pre { font-size: 0.78rem; background: #fafafa; border: 1px solid #e4e4e7; border-radius: 6px; padding: 0.6rem; overflow-x: auto; white-space: pre-wrap; }
</style>
</head>
<body>
<h1>AI Project Portfolio</h1>

<h2>Capstone</h2>
<select id="project-select"></select>
<div class="card" id="project-detail"></div>

<h2>Milestone progress</h2>
<div class="bar"><div class="bar-fill" id="progress-bar" style="width:0%"></div></div>
<div id="milestones"></div>
<div class="card">
  <label>Week</label> <input id="mark-week" type="number" min="1" value="1" style="width:4rem;">
  <label>Note</label> <input id="mark-note" style="width:16rem;">
  <button onclick="markMilestone(true)">Mark done</button>
  <button onclick="markMilestone(false)">Mark not done</button>
</div>

<h2>Checklist</h2>
<div id="checklist"></div>

<h2>Recommend by focus</h2>
<input id="focus-input" value="rag" placeholder="rag, agent, or copilot">
<button onclick="runRecommend()">Recommend</button>
<pre id="recommend-result"></pre>

<h2>Pitch and resume bullets</h2>
<button onclick="loadPitch()">Render pitch</button>
<button onclick="loadResume()">Generate resume bullets</button>
<pre id="pitch-result"></pre>

<script>
async function get(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'request failed');
  return data;
}

async function post(url, body) {
  const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'request failed');
  return data;
}

let currentSlug = null;

async function loadProjects() {
  const projects = await get('/api/projects');
  const select = document.getElementById('project-select');
  select.innerHTML = '';
  projects.forEach(p => { const o = document.createElement('option'); o.value = p.slug; o.textContent = p.title; select.appendChild(o); });
  select.onchange = () => selectProject(select.value);
  currentSlug = projects[0].slug;
  select.value = currentSlug;
  await selectProject(currentSlug);
}

async function selectProject(slug) {
  currentSlug = slug;
  const project = await get(`/api/projects/${slug}`);
  document.getElementById('project-detail').innerHTML =
    `<strong>${project.title}</strong><p>${project.problem}</p>` +
    `<div><strong>Users:</strong> ${project.users.join(', ')}</div>` +
    `<div><strong>Stack:</strong> ${project.stack.join(', ')}</div>` +
    `<div><strong>Modules:</strong> ${project.modules.join(', ')}</div>`;
  await loadProgress();
  await loadChecklist();
}

async function loadProgress() {
  const data = await get(`/api/progress/${currentSlug}`);
  document.getElementById('progress-bar').style.width = `${Math.round(data.completion * 100)}%`;
  const container = document.getElementById('milestones');
  container.innerHTML = '';
  data.milestones.forEach(m => {
    const div = document.createElement('div');
    div.className = 'milestone' + (m.done ? ' done' : '');
    div.textContent = `week ${m.week}: ${m.milestone}` + (m.note ? ` -- ${m.note}` : '');
    container.appendChild(div);
  });
}

async function markMilestone(done) {
  const week = Number(document.getElementById('mark-week').value);
  const note = document.getElementById('mark-note').value;
  await post(`/api/progress/${currentSlug}/mark`, { week, done, note });
  await loadProgress();
}

async function loadChecklist() {
  const items = await get(`/api/projects/${currentSlug}/checklist`);
  const container = document.getElementById('checklist');
  container.innerHTML = '';
  items.forEach(item => {
    const div = document.createElement('div');
    div.className = 'card';
    div.innerHTML = `<strong>${item.item}</strong><div>${item.why}</div>`;
    container.appendChild(div);
  });
}

async function runRecommend() {
  const focus = document.getElementById('focus-input').value;
  const data = await get(`/api/recommend?focus=${encodeURIComponent(focus)}`);
  document.getElementById('recommend-result').textContent = `${data.slug}: ${data.title}\\n${data.summary}`;
}

async function loadPitch() {
  const data = await get(`/api/projects/${currentSlug}/pitch`);
  document.getElementById('pitch-result').textContent = data.pitch;
}

async function loadResume() {
  const data = await get(`/api/projects/${currentSlug}/resume`);
  document.getElementById('pitch-result').textContent = data.bullets.map(b => `- ${b}`).join('\\n');
}

loadProjects();
</script>
</body>
</html>
"""
)


def create_app() -> FastAPI:
    app = FastAPI(title="AI Project Portfolio")
    progress_path = Path(tempfile.gettempdir()) / f"ai-project-portfolio-web-progress-{uuid.uuid4().hex}.json"
    tracker = ProgressTracker(progress_path)

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return _PAGE

    @app.get("/api/projects")
    def projects() -> list[dict[str, str]]:
        return list_projects()

    @app.get("/api/projects/{slug}")
    def project(slug: str) -> dict[str, Any]:
        try:
            return get_project(slug).as_dict()
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/projects/{slug}/milestones")
    def milestones(slug: str) -> list[dict[str, Any]]:
        try:
            return milestone_plan(get_project(slug))
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/projects/{slug}/checklist")
    def checklist(slug: str) -> list[dict[str, str]]:
        try:
            return portfolio_checklist(get_project(slug))
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/projects/{slug}/pitch")
    def pitch(slug: str) -> dict[str, str]:
        try:
            return {"pitch": render_pitch(get_project(slug))}
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/projects/{slug}/resume")
    def resume(slug: str) -> dict[str, list[str]]:
        try:
            return {"bullets": generate_resume_bullets(get_project(slug))}
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.get("/api/recommend")
    def recommend(focus: str) -> dict[str, Any]:
        return recommend_project(focus).as_dict()

    @app.get("/api/progress/{slug}")
    def progress(slug: str) -> dict[str, Any]:
        try:
            project_obj = get_project(slug)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {
            "project": project_obj.slug,
            "completion": tracker.completion(project_obj),
            "milestones": [status.as_dict() for status in tracker.status(project_obj)],
        }

    @app.post("/api/progress/{slug}/mark")
    def mark(slug: str, request: MarkRequest) -> dict[str, Any]:
        try:
            project_obj = get_project(slug)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        tracker.mark(slug, request.week, request.done, request.note)
        return {
            "project": project_obj.slug,
            "completion": tracker.completion(project_obj),
            "milestones": [status.as_dict() for status in tracker.status(project_obj)],
        }

    return app
