# ResumeMatch AI — AI Resume + Job-Match Platform

Upload a resume, paste a job description, and get an explainable match score,
missing-skill analysis, tailored suggestions, and a Kanban application tracker —
with a skill-gap roadmap across all your target jobs.

**Demo:** sign in with `demo@demo` / `demo1234` (prefilled in the UI) to explore
with a seeded sample resume, 3 jobs and applications.

## Features
- **Resume parsing** — PDF/DOCX/TXT upload or paste; extracts contact info, links,
  150+ skills (taxonomy with aliases, e.g. `k8s` → Kubernetes), sections,
  years of experience, education.
- **ATS score** — 0–100 with breakdown: contact info, standard sections,
  quantified impact, action verbs, length, skills, formatting risks + concrete tips.
- **Job parsing** — required skills, seniority, minimum years from any JD text.
- **Match engine** — weighted blend of skill overlap (60%), TF-IDF cosine
  similarity (25%) and keyword coverage (15%); matched/missing skill chips,
  keyword gaps, section-level scores, bullet-rewrite suggestions and a
  generated tailored summary.
- **Application tracker** — Kanban pipeline (saved → applied → screening →
  interview → offer / rejected), notes, deadlines, match score per application.
- **Skill-gap roadmap** — most-missing skills across your analyzed jobs, ranked.
- **Auth & safety** — JWT auth, PBKDF2 password hashing, per-user data isolation,
  in-memory rate limiting, 5MB upload cap.

## Architecture
```mermaid
flowchart LR
  UI[Single-page dashboard] -->|REST + JWT| API[FastAPI]
  API --> P[Resume/JD parser]
  API --> M[Match engine<br/>TF-IDF + skill taxonomy]
  API --> DB[(SQLAlchemy<br/>SQLite / Postgres)]
  P --> S[150+ skill taxonomy<br/>with aliases]
  M -.->|optional, env-gated| LLM[LLM provider<br/>LLM_PROVIDER]
```

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload   # http://localhost:8000
python -m pytest -q
```

## API examples
```bash
TOKEN=$(curl -s -X POST localhost:8000/v1/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"demo@demo","password":"demo1234"}' | python3 -c "import json,sys;print(json.load(sys.stdin)['token'])")
curl -X POST localhost:8000/v1/resumes/upload -H "Authorization: Bearer $TOKEN" -F file=@resume.pdf
curl -X POST localhost:8000/v1/jobs -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"title":"Backend Engineer","company":"FinEdge","description":"Python, FastAPI, PostgreSQL, Docker..."}'
curl -X POST localhost:8000/v1/match -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"resume_id":1,"job_id":1}'
curl localhost:8000/v1/stats -H "Authorization: Bearer $TOKEN"
```

## Deploy (Render, free)
`render.yaml` blueprint included: New → Blueprint → this repo. Set
`DATABASE_URL` to a free Neon Postgres for persistence (SQLite otherwise,
which resets on redeploy). `JWT_SECRET` is auto-generated.

## Honest limitations
- **Local NLP, no LLM by default.** Matching uses TF-IDF + a curated skill
  taxonomy — fast, free, private, explainable, but it cannot judge semantic
  equivalence beyond aliases or rewrite bullets creatively. The code has an
  env-gated plug-in point (`LLM_PROVIDER`) for adding an LLM later.
- Skill extraction is dictionary-based; niche/new tools not in the taxonomy
  are missed (keyword-gap analysis partially compensates).
- ATS score is a heuristic model of common ATS/recruiter signals, not any
  specific vendor's algorithm.
- Rate limiting is in-memory (single instance); move to Redis for scale.
- CI: GitHub Actions workflow to be added (train/test on push) — not included
  in this push due to integration permissions.

## Interview talking points
- Why TF-IDF + taxonomy over embeddings/LLM: cost, latency, privacy,
  explainability; how you'd upgrade (sentence embeddings, LLM rewrites).
- Weighted score design and calibration; precision vs recall of skill extraction.
- Parsing messy real-world PDFs/DOCX; section detection heuristics.
- Multi-tenancy: per-user isolation on every query; JWT + PBKDF2 choices.
- Product thinking: skill-gap roadmap turns one-off matches into a learning plan.
