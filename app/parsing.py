import re, io
from .skills import extract_skills

SECTION_HEADERS = {
 "summary":["summary","profile","objective","about me","professional summary"],
 "experience":["experience","work experience","professional experience","employment","work history"],
 "education":["education","academic","qualification"],
 "skills":["skills","technical skills","core competencies","technologies","tech stack"],
 "projects":["projects","personal projects","key projects"],
 "certifications":["certifications","certificates","courses"],
 "achievements":["achievements","awards","accomplishments"],
}
ACTION_VERBS = set("built developed designed implemented led created improved reduced increased automated deployed architected engineered launched optimized delivered managed mentored shipped integrated migrated refactored tested analyzed wrote maintained owned drove scaled".split())

def extract_text(filename, data: bytes) -> str:
    name=(filename or "").lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        r=PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in r.pages)
    if name.endswith(".docx"):
        import docx
        d=docx.Document(io.BytesIO(data))
        parts=[p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    return data.decode("utf-8", errors="ignore")

def parse_resume(text):
    lines=[l.strip() for l in text.splitlines()]
    nonempty=[l for l in lines if l]
    email=(re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text) or [None])[0] if re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text) else None
    phone_m=re.search(r'(\+?\d[\d\s\-()]{8,}\d)', text)
    links=re.findall(r'(https?://[^\s)]+|(?:linkedin|github)\.com/[^\s)]+)', text, re.I)
    # name: first short line without @/digits, title-case-ish
    name=None
    for l in nonempty[:5]:
        if "@" not in l and not re.search(r'\d',l) and 2<=len(l.split())<=4 and len(l)<40:
            name=l.title() if l.isupper() else l; break
    # sections
    sections={}; current=None
    for l in lines:
        low=l.lower().strip(" :#-*")
        hit=None
        for sec, heads in SECTION_HEADERS.items():
            if low in heads or any(low==h or low.startswith(h+" ") and len(low)<35 for h in heads):
                hit=sec; break
        if hit:
            current=hit; sections.setdefault(current,[]); continue
        if current and l: sections[current].append(l)
    sections={k:"\n".join(v) for k,v in sections.items() if v}
    skills=extract_skills(text)
    # experience years: explicit "X years" or date ranges
    years=None
    m=re.findall(r'(\d+(?:\.\d+)?)\+?\s*years?(?:\s+of)?\s+(?:experience|exp)', text, re.I)
    if m: years=max(float(x) for x in m)
    else:
        ranges=re.findall(r'(20\d{2})\s*[-–—]\s*(20\d{2}|present|current)', text, re.I)
        total=0
        for a,b in ranges:
            end=2026 if b.lower() in ("present","current") else int(b)
            total+=max(0,end-int(a))
        if total: years=float(min(total,40))
    edu=[]
    for kw in ["b.tech","btech","bachelor","m.tech","mtech","master","b.e","b.sc","bsc","m.sc","msc","phd","mba","bca","mca","diploma"]:
        if kw in text.lower(): edu.append(kw.upper())
    words=len(text.split())
    bullets=[l for l in nonempty if l.startswith(("•","-","*","–")) or len(l)>40]
    quantified=sum(1 for l in bullets if re.search(r'\d+\s*(%|x|k|users|ms|seconds|hours|requests|\+)',l,re.I) or re.search(r'\$\s?\d',l))
    verb_hits=sum(1 for w in re.findall(r'[a-z]+',text.lower()) if w in ACTION_VERBS)
    return {
        "name":name,"email":email,"phone":phone_m.group(1).strip() if phone_m else None,
        "links":links[:6],"skills":sorted(skills,key=lambda s:-skills[s]),
        "skill_counts":skills,"sections":list(sections.keys()),"section_text":sections,
        "years_experience":years,"education":sorted(set(edu)),"word_count":words,
        "quantified_bullets":quantified,"action_verbs":verb_hits,
    }

def ats_score(parsed, text):
    parts={}
    contact=0
    if parsed["email"]: contact+=40
    if parsed["phone"]: contact+=30
    if parsed["links"]: contact+=30
    parts["contact_info"]=contact
    want=["experience","education","skills","projects","summary"]
    parts["sections"]=round(100*sum(1 for s in want if s in parsed["sections"])/len(want))
    parts["quantified_impact"]=min(100, parsed["quantified_bullets"]*20)
    parts["action_verbs"]=min(100, parsed["action_verbs"]*10)
    wc=parsed["word_count"]
    parts["length"]=100 if 350<=wc<=900 else (70 if 200<=wc<=1200 else 40)
    parts["skills"]=min(100, len(parsed["skills"])*6)
    risks=[]
    if "\t" in text: risks.append("Tabs/tables may confuse some ATS parsers")
    if len(re.findall(r'[^\x00-\x7F]',text))>40: risks.append("Many special characters/icons detected")
    if not parsed["email"]: risks.append("No email found")
    if "experience" not in parsed["sections"]: risks.append("No clear Experience section heading")
    if "skills" not in parsed["sections"]: risks.append("No clear Skills section heading")
    parts["formatting"]=max(30,100-18*len(risks))
    weights={"contact_info":.15,"sections":.2,"quantified_impact":.2,"action_verbs":.1,"length":.1,"skills":.15,"formatting":.1}
    total=round(sum(parts[k]*weights[k] for k in weights))
    tips=[]
    if parts["quantified_impact"]<60: tips.append("Add numbers to bullets (%, users, latency, revenue) — quantified impact is the #1 ATS/recruiter signal.")
    if parts["sections"]<80: tips.append("Use standard headings: Summary, Experience, Skills, Projects, Education.")
    if parts["skills"]<60: tips.append("List more concrete tools/technologies in a Skills section.")
    if parts["action_verbs"]<60: tips.append("Start bullets with action verbs: Built, Led, Reduced, Automated, Shipped.")
    if parts["length"]<100: tips.append("Aim for 350–900 words (1–2 pages).")
    if contact<100: tips.append("Add email, phone and LinkedIn/GitHub links at the top.")
    return {"score":total,"breakdown":parts,"risks":risks,"tips":tips}

SENIORITY=[("principal",r'\bprincipal\b'),("staff",r'\bstaff\b'),("lead",r'\b(lead|manager|head of)\b'),
 ("senior",r'\b(senior|sr\.?|5\+|6\+|7\+|8\+)\b'),("mid",r'\b(mid|3\+|4\+)\b'),
 ("junior",r'\b(junior|jr\.?|entry|fresher|0-2|1\+)\b'),("intern",r'\bintern\b')]

def parse_job(text):
    skills=extract_skills(text)
    seniority="mid"
    for label,pat in SENIORITY:
        if re.search(pat,text,re.I): seniority=label; break
    yrs=re.search(r'(\d+)\+?\s*(?:-|to)?\s*\d*\s*years?',text,re.I)
    return {"skills":sorted(skills,key=lambda s:-skills[s]),"skill_counts":skills,
            "seniority":seniority,"min_years":int(yrs.group(1)) if yrs else None}
