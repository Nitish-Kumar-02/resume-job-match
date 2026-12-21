import os, json
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timezone

DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./app.db")
if DATABASE_URL.startswith("postgres://"): DATABASE_URL=DATABASE_URL.replace("postgres://","postgresql://",1)
engine=create_engine(DATABASE_URL, connect_args={"check_same_thread":False} if DATABASE_URL.startswith("sqlite") else {})
Session=sessionmaker(bind=engine, autoflush=False)
Base=declarative_base()
def now(): return datetime.now(timezone.utc)

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True); email=Column(String,unique=True,index=True)
    password_hash=Column(String); created_at=Column(DateTime,default=now)
class Resume(Base):
    __tablename__="resumes"
    id=Column(Integer,primary_key=True); user_id=Column(Integer,ForeignKey("users.id"),index=True)
    filename=Column(String); text=Column(Text); parsed=Column(Text); ats=Column(Text)
    created_at=Column(DateTime,default=now)
    def parsed_json(self): return json.loads(self.parsed or "{}")
    def ats_json(self): return json.loads(self.ats or "{}")
class Job(Base):
    __tablename__="jobs"
    id=Column(Integer,primary_key=True); user_id=Column(Integer,ForeignKey("users.id"),index=True)
    title=Column(String); company=Column(String); description=Column(Text); parsed=Column(Text)
    created_at=Column(DateTime,default=now)
    def parsed_json(self): return json.loads(self.parsed or "{}")
class Analysis(Base):
    __tablename__="analyses"
    id=Column(Integer,primary_key=True); user_id=Column(Integer,ForeignKey("users.id"),index=True)
    resume_id=Column(Integer,ForeignKey("resumes.id")); job_id=Column(Integer,ForeignKey("jobs.id"))
    score=Column(Float); result=Column(Text); created_at=Column(DateTime,default=now)
class Application(Base):
    __tablename__="applications"
    id=Column(Integer,primary_key=True); user_id=Column(Integer,ForeignKey("users.id"),index=True)
    job_id=Column(Integer,ForeignKey("jobs.id"),nullable=True)
    title=Column(String); company=Column(String); status=Column(String,default="saved")
    notes=Column(Text,default=""); deadline=Column(String,nullable=True); match_score=Column(Float,nullable=True)
    created_at=Column(DateTime,default=now); updated_at=Column(DateTime,default=now,onupdate=now)

def init_db(): Base.metadata.create_all(engine)
def get_db():
    db=Session()
    try: yield db
    finally: db.close()
