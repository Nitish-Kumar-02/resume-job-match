import os, hmac, hashlib, base64, json, time, secrets
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from .db import get_db, User

SECRET=os.getenv("JWT_SECRET","dev-secret-change-me")
def hash_pw(pw):
    salt=secrets.token_bytes(16)
    dk=hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,120_000)
    return base64.b64encode(salt).decode()+"$"+base64.b64encode(dk).decode()
def check_pw(pw, stored):
    try:
        salt,dk=[base64.b64decode(x) for x in stored.split("$")]
        return hmac.compare_digest(hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,120_000),dk)
    except Exception: return False
def _b64(d): return base64.urlsafe_b64encode(d).rstrip(b"=").decode()
def make_token(user):
    head=_b64(json.dumps({"alg":"HS256","typ":"JWT"}).encode())
    body=_b64(json.dumps({"sub":user.id,"email":user.email,"exp":int(time.time())+86400*7}).encode())
    sig=_b64(hmac.new(SECRET.encode(),f"{head}.{body}".encode(),hashlib.sha256).digest())
    return f"{head}.{body}.{sig}"
def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)):
    if not authorization.startswith("Bearer "): raise HTTPException(401,"Missing token")
    tok=authorization[7:]
    try:
        head,body,sig=tok.split(".")
        exp_sig=_b64(hmac.new(SECRET.encode(),f"{head}.{body}".encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(sig,exp_sig): raise ValueError
        payload=json.loads(base64.urlsafe_b64decode(body+"=="))
        if payload["exp"]<time.time(): raise ValueError
    except Exception: raise HTTPException(401,"Invalid token")
    user=db.get(User,payload["sub"])
    if not user: raise HTTPException(401,"User not found")
    return user
