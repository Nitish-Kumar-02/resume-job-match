import json, time, os
from collections import Counter, defaultdict
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .db import init_db, get_db, User, Resume, Job, Analysis, Application, Session as DBSession
from .auth import hash_pw, check_pw, make_token, current_user
from .parsing import extract_text, parse_resume, ats_score, parse_job
from .matching import match
from .seed import SAMPLE_RESUME, SAMPLE_JOBS

app = FastAPI(title="ResumeMatch AI", version="1.0.0")
_hits = defaultdict(list)
@app.middleware("http")
async def rate_limit(request: Request, call_next):
    ip = request.client.host if request.client else "?"
    now = time.time()
    _hits[ip] = [t for t in _hits[ip] if now - t < 60]
    if len(_hits[ip]) > 240:
        return JSONResponse({"detail": "Rate limit exceeded"}, status_code=429)
    _hits[ip].append(now)
    return await call_next(request)

def seed_demo(db):
    if db.query(User).filter_by(email="demo@demo").first(): return
    u = User(email="demo@demo", password_hash=hash_pw("demo1234")); db.add(u); db.commit(); db.refresh(u)
    parsed = parse_resume(SAMPLE_RESUME)
    r = Resume(user_id=u.id, filename="sample-resume.txt", text=SAMPLE_RESUME,
               parsed=json.dumps(parsed), ats=json.dumps(ats_score(parsed, SAMPLE_RESUME)))
    db.add(r); db.commit(); db.refresh(r)
    statuses = ["applied", "screening", "saved"]
    for (title, company, desc), status in zip(SAMPLE_JOBS, statuses):
        pj = parse_job(desc)
        j = Job(user_id=u.id, title=title, company=company, description=desc, parsed=json.dumps(pj))
        db.add(j); db.commit(); db.refresh(j)
        res = match(SAMPLE_RESUME, parsed, desc, pj)
        db.add(Analysis(user_id=u.id, resume_id=r.id, job_id=j.id, score=res["score"], result=json.dumps(res)))
        db.add(Application(user_id=u.id, job_id=j.id, title=title, company=company,
                           status=status, match_score=res["score"], notes="Seeded demo application"))
    db.commit()

@app.on_event("startup")
def startup():
    init_db()
    db = DBSession()
    try: seed_demo(db)
    finally: db.close()

@app.get("/health")
def health(): return {"status": "ok", "service": "resume-job-match"}

class AuthIn(BaseModel): email: str; password: str
@app.post("/v1/auth/register")
def register(body: AuthIn, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=body.email.lower()).first():
        raise HTTPException(409, "Email already registered")
    u = User(email=body.email.lower(), password_hash=hash_pw(body.password))
    db.add(u); db.commit(); db.refresh(u)
    return {"token": make_token(u), "email": u.email}
@app.post("/v1/auth/login")
def login(body: AuthIn, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(email=body.email.lower()).first()
    if not u or not check_pw(body.password, u.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return {"token": make_token(u), "email": u.email}

def resume_out(r):
    p, a = r.parsed_json(), r.ats_json()
    return {"id": r.id, "filename": r.filename, "name": p.get("name"), "email": p.get("email"),
            "phone": p.get("phone"), "links": p.get("links"), "skills": p.get("skills"),
            "sections": p.get("sections"), "years_experience": p.get("years_experience"),
            "education": p.get("education"), "word_count": p.get("word_count"), "ats": a}

def _save_resume(db, user, filename, text):
    if len(text.strip()) < 50: raise HTTPException(422, "Resume text too short / could not extract text")
    parsed = parse_resume(text)
    r = Resume(user_id=user.id, filename=filename, text=text,
               parsed=json.dumps(parsed), ats=json.dumps(ats_score(parsed, text)))
    db.add(r); db.commit(); db.refresh(r)
    return resume_out(r)

@app.post("/v1/resumes/upload")
async def upload_resume(file: UploadFile = File(...), user=Depends(current_user), db: Session = Depends(get_db)):
    data = await file.read()
    if len(data) > 5_000_000: raise HTTPException(413, "File too large (max 5MB)")
    try: text = extract_text(file.filename, data)
    except Exception as e: raise HTTPException(422, f"Could not parse file: {e}")
    return _save_resume(db, user, file.filename, text)

class ResumeTextIn(BaseModel): text: str; filename: str = "pasted-resume.txt"
@app.post("/v1/resumes/text")
def resume_text(body: ResumeTextIn, user=Depends(current_user), db: Session = Depends(get_db)):
    return _save_resume(db, user, body.filename, body.text)

@app.get("/v1/resumes")
def list_resumes(user=Depends(current_user), db: Session = Depends(get_db)):
    return [resume_out(r) for r in db.query(Resume).filter_by(user_id=user.id).order_by(Resume.id.desc()).all()]

class JobIn(BaseModel): title: str; company: str = ""; description: str
def job_out(j):
    p = j.parsed_json()
    return {"id": j.id, "title": j.title, "company": j.company, "description": j.description,
            "skills": p.get("skills"), "seniority": p.get("seniority"), "min_years": p.get("min_years")}
@app.post("/v1/jobs")
def create_job(body: JobIn, user=Depends(current_user), db: Session = Depends(get_db)):
    j = Job(user_id=user.id, title=body.title, company=body.company, description=body.description,
            parsed=json.dumps(parse_job(body.description)))
    db.add(j); db.commit(); db.refresh(j)
    return job_out(j)
@app.get("/v1/jobs")
def list_jobs(user=Depends(current_user), db: Session = Depends(get_db)):
    return [job_out(j) for j in db.query(Job).filter_by(user_id=user.id).order_by(Job.id.desc()).all()]

class MatchIn(BaseModel): resume_id: int; job_id: int
@app.post("/v1/match")
def do_match(body: MatchIn, user=Depends(current_user), db: Session = Depends(get_db)):
    r = db.query(Resume).filter_by(id=body.resume_id, user_id=user.id).first()
    j = db.query(Job).filter_by(id=body.job_id, user_id=user.id).first()
    if not r or not j: raise HTTPException(404, "Resume or job not found")
    res = match(r.text, r.parsed_json(), j.description, j.parsed_json())
    db.add(Analysis(user_id=user.id, resume_id=r.id, job_id=j.id, score=res["score"], result=json.dumps(res)))
    db.commit()
    return {"resume_id": r.id, "job_id": j.id, "job_title": j.title, "company": j.company, **res}

STATUSES = ["saved", "applied", "screening", "interview", "offer", "rejected"]
class AppIn(BaseModel):
    title: str; company: str = ""; status: str = "saved"; notes: str = ""
    deadline: str | None = None; job_id: int | None = None; match_score: float | None = None
def app_out(a):
    return {"id": a.id, "title": a.title, "company": a.company, "status": a.status, "notes": a.notes,
            "deadline": a.deadline, "job_id": a.job_id, "match_score": a.match_score}
@app.post("/v1/applications")
def create_app(body: AppIn, user=Depends(current_user), db: Session = Depends(get_db)):
    if body.status not in STATUSES: raise HTTPException(422, "Invalid status")
    a = Application(user_id=user.id, **body.model_dump()); db.add(a); db.commit(); db.refresh(a)
    return app_out(a)
@app.get("/v1/applications")
def list_apps(user=Depends(current_user), db: Session = Depends(get_db)):
    return [app_out(a) for a in db.query(Application).filter_by(user_id=user.id).order_by(Application.id.desc()).all()]
class AppPatch(BaseModel):
    status: str | None = None; notes: str | None = None; deadline: str | None = None
@app.patch("/v1/applications/{app_id}")
def patch_app(app_id: int, body: AppPatch, user=Depends(current_user), db: Session = Depends(get_db)):
    a = db.query(Application).filter_by(id=app_id, user_id=user.id).first()
    if not a: raise HTTPException(404, "Application not found")
    if body.status is not None:
        if body.status not in STATUSES: raise HTTPException(422, "Invalid status")
        a.status = body.status
    if body.notes is not None: a.notes = body.notes
    if body.deadline is not None: a.deadline = body.deadline
    db.commit(); return app_out(a)
@app.delete("/v1/applications/{app_id}")
def delete_app(app_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    a = db.query(Application).filter_by(id=app_id, user_id=user.id).first()
    if not a: raise HTTPException(404, "Application not found")
    db.delete(a); db.commit(); return {"deleted": app_id}

@app.get("/v1/stats")
def stats(user=Depends(current_user), db: Session = Depends(get_db)):
    apps = db.query(Application).filter_by(user_id=user.id).all()
    analyses = db.query(Analysis).filter_by(user_id=user.id).all()
    missing = Counter()
    for an in analyses:
        for m in json.loads(an.result).get("missing_skills", []):
            missing[m["skill"]] += 1
    return {
        "applications_by_status": {s: sum(1 for a in apps if a.status == s) for s in STATUSES},
        "total_applications": len(apps),
        "total_resumes": db.query(Resume).filter_by(user_id=user.id).count(),
        "total_jobs": db.query(Job).filter_by(user_id=user.id).count(),
        "avg_match_score": round(sum(a.score for a in analyses) / len(analyses), 1) if analyses else None,
        "top_missing_skills": [{"skill": s, "count": c} for s, c in missing.most_common(10)],
    }

STATIC = os.path.join(os.path.dirname(__file__), "static")
@app.get("/")
def index(): return FileResponse(os.path.join(STATIC, "index.html"))
app.mount("/static", StaticFiles(directory=STATIC), name="static")
