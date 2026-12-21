import re, os
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .skills import CATEGORY

STOP=set("the and for with you will our are this that from have has your work team years experience required requirements responsibilities skills ability strong knowledge including using use used develop development software engineer engineering role job candidate preferred plus etc who what all can".split())

def _keywords(text, n=40):
    words=[w for w in re.findall(r'[a-z][a-z+#.]{2,}',text.lower()) if w not in STOP]
    return Counter(words)

def match(resume_text, parsed_resume, job_text, parsed_job):
    # TF-IDF cosine over the pair (sublinear, bigrams)
    vec=TfidfVectorizer(stop_words="english", ngram_range=(1,2), sublinear_tf=True)
    try:
        m=vec.fit_transform([resume_text, job_text])
        cos=float(cosine_similarity(m[0],m[1])[0][0])
    except ValueError:
        cos=0.0
    job_skills=parsed_job["skill_counts"]; res_skills=set(parsed_resume["skills"])
    total_weight=sum(job_skills.values()) or 1
    matched=[s for s in parsed_job["skills"] if s in res_skills]
    missing=[s for s in parsed_job["skills"] if s not in res_skills]
    skill_score=sum(job_skills[s] for s in matched)/total_weight if job_skills else 0
    # keyword coverage
    jk=_keywords(job_text); rk=set(_keywords(resume_text))
    top_jk=[w for w,_ in jk.most_common(40)]
    kw_cov=sum(1 for w in top_jk if w in rk)/max(1,len(top_jk))
    keyword_gaps=[w for w in top_jk if w not in rk][:15]
    score=round(100*(0.60*skill_score+0.25*min(1,cos*2.5)+0.15*kw_cov))
    score=max(0,min(100,score))
    # section scores
    sec_scores={}
    for sec,txt in parsed_resume.get("section_text",{}).items():
        s=set(__import__("app.skills",fromlist=["extract_skills"]).extract_skills(txt)) if False else None
        from .skills import extract_skills
        ss=set(extract_skills(txt))
        sec_scores[sec]=round(100*len(ss & set(job_skills))/max(1,len(job_skills)))
    # suggestions
    suggestions=[]
    for s in missing[:5]:
        suggestions.append(f"Add evidence for {s}: e.g. 'Built a {s} feature/project that improved X by Y%' — only if true; otherwise add a small project using {s}.")
    if keyword_gaps:
        suggestions.append("Mirror JD language where honest: "+ ", ".join(keyword_gaps[:8])+".")
    if score<50:
        suggestions.append("Low overlap: tailor your summary and top bullets to this role's core skills before applying.")
    elif score<75:
        suggestions.append("Decent match: close the top 2–3 missing skills and quantify impact to stand out.")
    else:
        suggestions.append("Strong match: lead with your most relevant project and quantified wins.")
    # summary generator
    top_skills=", ".join([s for s in matched[:5]] or parsed_resume["skills"][:5])
    yrs=parsed_resume.get("years_experience")
    summary=(f"{'Engineer with '+str(int(yrs))+' years of experience' if yrs else 'Software engineer'} "
             f"skilled in {top_skills}. Proven record of shipping production systems and measurable impact; "
             f"excited to bring this experience to a {parsed_job['seniority']}-level role.")
    return {
        "score":score,
        "components":{"skill_overlap":round(100*skill_score),"tfidf_similarity":round(100*cos),
                      "keyword_coverage":round(100*kw_cov)},
        "matched_skills":matched,
        "missing_skills":[{"skill":s,"mentions":job_skills[s],"category":CATEGORY.get(s,"Other")} for s in missing],
        "keyword_gaps":keyword_gaps,
        "section_scores":sec_scores,
        "suggestions":suggestions,
        "tailored_summary":summary,
        "llm_provider": os.getenv("LLM_PROVIDER") or None,  # plug-in point; local NLP by default
    }
