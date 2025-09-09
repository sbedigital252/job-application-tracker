import re
import json
import math
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Ensure NLTK stopwords are available
try:
    _ = stopwords.words('english')
except LookupError:
    nltk.download('stopwords')

STOP = set(stopwords.words('english'))

# Tailored skills based on Spencer Bird's resume
SKILL_HINTS = {
    'digital history','archival research','metadata','dublin core','ead','ead3','mods',
    'digital preservation','collection development','ocr','digitization','database management',
    'html','css','javascript','typescript','react','next.js','vite','python','tableau','power bi',
    'gis','leaflet','timeline.js','data analysis','visualization','instructional support',
    'writing','editing','proofreading','seo','project management','research','history','digital humanities'
}

REQ_SYNONYMS = {
    'bachelor': {'ba','b.a.','bachelors','undergraduate degree'},
    'masters': {'ma','m.a.','m.s.','ms'},
    'metadata': {'catalog','indexing','tagging','archival description'},
    'digital humanities': {'digital history','dh','digital cultural heritage'},
}

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z\-\+\./#0-9']+")

def tokenize(t: str):
    t = t.lower()
    return [w for w in TOKEN_RE.findall(t) if w not in STOP]

def tfidf_score(a: str, b: str) -> float:
    vec = TfidfVectorizer(tokenizer=tokenize, ngram_range=(1,2), min_df=1)
    X = vec.fit_transform([a or '', b or ''])
    sim = cosine_similarity(X[0:1], X[1:2])[0][0]
    return float(sim)

def extract_skills(t: str):
    t_low = (t or '').lower()
    found = sorted({s for s in SKILL_HINTS if s in t_low})
    return found

def keyword_boost(resume_text: str, job_text: str) -> float:
    r_toks = set(tokenize(resume_text or ''))
    j_toks = set(tokenize(job_text or ''))
    overlap = r_toks & j_toks
    skills_r = set(extract_skills(resume_text))
    skills_j = set(extract_skills(job_text))
    skill_overlap = skills_r & skills_j
    base = len(overlap) / max(1, len(j_toks))
    boost = 0.25 * len(skill_overlap)
    return min(1.0, base + boost)

def composite_score(resume_text: str, job_text: str) -> dict:
    tfidf = tfidf_score(resume_text, job_text)
    boost = keyword_boost(resume_text, job_text)
    score = round(100 * (0.65*tfidf + 0.35*boost), 2)
    return {
        'score': score,
        'tfidf': round(100*tfidf, 2),
        'boost': round(100*boost, 2)
    }

def diff_skills(resume_text: str, job_text: str):
    r = set(extract_skills(resume_text))
    j = set(extract_skills(job_text))
    return {
        'matched': sorted(r & j),
        'missing_on_resume': sorted(j - r),
        'extra_on_resume': sorted(r - j)
    }