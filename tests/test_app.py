import os, sys
os.environ["DATABASE_URL"] = "sqlite:///./test_app.db"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.parsing import parse_resume, ats_score, parse_job
from app.matching import match
from app.seed import SAMPLE_RESUME, SAMPLE_JOBS

@pytest.fixture(scope="module")
def client():
    if os.path.exists("test_app.db"): os.remove("test_app.db")
    with TestClient(app) as c: yield c

@pytest.fixture(scope="module")
def auth(client):
    r = client.post("/v1/auth/login", json={"email": "demo@demo", "password": "demo1234"})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["token"]}

def test_health(client):
    assert client.get("/health").json()["status"] == "ok"

def test_auth_register_login(client):
    r = client.post("/v1/auth/register", json={"email": "a@b.com", "password": "secret123"})
    assert r.status_code == 200 and r.json()["token"]
    assert client.post("/v1/auth/login", json={"email": "a@b.com", "password": "wrong"}).status_code == 401
    assert client.get("/v1/resumes").status_code == 401

def test_parse_resume():
    p = parse_resume(SAMPLE_RESUME)
    assert p["email"] == "nitish@example.com"
    assert "Python" in p["skills"] and "React" in p["skills"] and "FastAPI" in p["skills"]
    assert p["years_experience"] == 3
    assert "experience" in p["sections"] and "skills" in p["sections"]
    assert p["quantified_bullets"] >= 3

def test_ats_score_range_and_tips():
    a = ats_score(parse_resume(SAMPLE_RESUME), SAMPLE_RESUME)
    assert 60 <= a["score"] <= 100 and set(a["breakdown"]) >= {"contact_info", "sections", "skills"}
    weak = ats_score(parse_resume("John\nI did stuff at a company for a while and helped the team with tasks."), "John stuff")
    assert weak["score"] < a["score"] and weak["tips"]

def test_parse_job():
    j = parse_job(SAMPLE_JOBS[0][2])
    assert "FastAPI" in j["skills"] and "Kubernetes" in j["skills"]
    assert j["seniority"] == "senior"

def test_match_sanity():
    p, j = parse_resume(SAMPLE_RESUME), parse_job(SAMPLE_JOBS[0][2])
    m = match(SAMPLE_RESUME, p, SAMPLE_JOBS[0][2], j)
    assert 40 <= m["score"] <= 100
    assert "FastAPI" in m["matched_skills"]
    assert any(x["skill"] == "Kubernetes" for x in m["missing_skills"])
    assert m["suggestions"] and m["tailored_summary"]
    # irrelevant JD scores lower
    chef = "Head Chef needed. French cuisine, knife skills, menu planning, kitchen management, food safety, 10 years experience."
    m2 = match(SAMPLE_RESUME, p, chef, parse_job(chef))
    assert m2["score"] < m["score"]

def test_resume_job_match_flow(client, auth):
    r = client.post("/v1/resumes/text", json={"text": SAMPLE_RESUME}, headers=auth)
    assert r.status_code == 200 and r.json()["ats"]["score"] > 0
    rid = r.json()["id"]
    j = client.post("/v1/jobs", json={"title": "Backend", "company": "X", "description": SAMPLE_JOBS[0][2]}, headers=auth)
    assert j.status_code == 200
    m = client.post("/v1/match", json={"resume_id": rid, "job_id": j.json()["id"]}, headers=auth)
    assert m.status_code == 200 and 0 <= m.json()["score"] <= 100

def test_upload_txt(client, auth):
    r = client.post("/v1/resumes/upload", files={"file": ("cv.txt", SAMPLE_RESUME, "text/plain")}, headers=auth)
    assert r.status_code == 200 and "Python" in r.json()["skills"]

def test_applications_crud_and_stats(client, auth):
    a = client.post("/v1/applications", json={"title": "SDE", "company": "Acme"}, headers=auth).json()
    assert a["status"] == "saved"
    p = client.patch(f"/v1/applications/{a['id']}", json={"status": "interview"}, headers=auth)
    assert p.json()["status"] == "interview"
    assert client.patch(f"/v1/applications/{a['id']}", json={"status": "nope"}, headers=auth).status_code == 422
    s = client.get("/v1/stats", headers=auth).json()
    assert s["total_applications"] >= 4 and s["avg_match_score"] is not None
    assert s["top_missing_skills"]
    assert client.delete(f"/v1/applications/{a['id']}", headers=auth).status_code == 200

def test_demo_seeded(client, auth):
    assert len(client.get("/v1/resumes", headers=auth).json()) >= 1
    assert len(client.get("/v1/jobs", headers=auth).json()) >= 3
    assert client.get("/").status_code == 200
