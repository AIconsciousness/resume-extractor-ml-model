
import re, json, math
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
from pathlib import Path

# Optional deps guarded
try:
    import spacy
    _NLP = spacy.load("en_core_web_sm")
except Exception:
    _NLP = None

try:
    import yake
    _YAKE = yake.KeywordExtractor(lan="en", n=1, top=20)
except Exception:
    _YAKE = None

try:
    from rapidfuzz import process, fuzz
    _FUZZ = True
except Exception:
    _FUZZ = False

DEGREE_WORDS = ["b.tech","btech","b.e","be","b.e.","bachelor","m.tech","mtech","m.e","me","m.e.","master",
                "phd","bsc","msc","diploma","b.arch","mca","bca"]
TITLE_WORDS = ["intern","engineer","developer","analyst","manager","consultant","researcher","scientist","lead","architect"]

def _clean(text: str) -> str:
    text = text.replace("\r","")
    # Collapse funky spaces
    text = re.sub(r"[ \t]+", " ", text)
    # Keep line breaks
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def extract_emails(text: str) -> List[str]:
    return list(dict.fromkeys(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)))

def extract_phones(text: str) -> List[str]:
    # Handles Indian and international formats
    phones = re.findall(r"(\+?\d[\d\-() ]{8,}\d)", text)
    # Clean
    cleaned = []
    for p in phones:
        q = re.sub(r"[^\d+]", "", p)
        if len(re.sub(r"\D","", q)) >= 10:
            cleaned.append(q)
    # Deduplicate preserving order
    seen = set()
    out = []
    for p in cleaned:
        if p not in seen:
            out.append(p); seen.add(p)
    return out

def extract_links(text: str) -> Dict[str, List[str]]:
    urls = re.findall(r"(https?://[^\s)]+)", text, flags=re.I)
    urls = list(dict.fromkeys(urls))
    social = {"linkedin": [], "github": [], "portfolio": [], "other": []}
    for u in urls:
        lu = u.lower()
        if "linkedin.com" in lu:
            social["linkedin"].append(u)
        elif "github.com" in lu:
            social["github"].append(u)
        elif any(x in lu for x in ["portfolio","about","behance","dribbble","medium.com","notion.site","hashnode","vercel.app","netlify.app"]):
            social["portfolio"].append(u)
        else:
            social["other"].append(u)
    return social

def extract_name(text: str) -> Optional[str]:
    # Heuristics: first non-empty line with 2-4 words, or spaCy PERSON
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    candidate = None
    if lines:
        head = lines[0]
        if 2 <= len(head.split()) <= 4 and not re.search(r"curriculum|resume|cv", head, re.I):
            candidate = re.sub(r"[^A-Za-z .'-]", "", head).strip(" .-")
    if _NLP:
        doc = _NLP(" ".join(lines[:4]))
        persons = [ent.text for ent in doc.ents if ent.label_=="PERSON"]
        if persons:
            # Prefer the longest person-like span
            p = sorted(persons, key=lambda s: len(s), reverse=True)[0]
            return p.strip()
    return candidate

def extract_locations(text: str) -> List[str]:
    if _NLP:
        doc = _NLP(text[:2000])
        locs = [ent.text for ent in doc.ents if ent.label_ in ("GPE","LOC")]
        # Unique
        out = []
        for x in locs:
            if x not in out:
                out.append(x)
        return out[:5]
    # Fallback: look for common city terms
    m = re.findall(r"\b([A-Z][a-z]+,?\s?[A-Z][a-z]+|[A-Z][a-z]+)\b", text[:1000])
    return list(dict.fromkeys(m))[:5]

def _window(text: str, keyword: str, win: int=200) -> str:
    pos = text.lower().find(keyword.lower())
    if pos == -1:
        return ""
    start = max(0, pos - win)
    end = min(len(text), pos + len(keyword) + win)
    return text[start:end]

def extract_summary(text: str) -> str:
    # Take the top of the resume before "Experience"/"Education" headers
    t = text.strip()
    # Find headings
    cut = len(t)
    for h in ["experience","education","skills","projects","work history"]:
        p = re.search(rf"\b{h}\b", t, flags=re.I)
        if p:
            cut = min(cut, p.start())
    block = t[:cut].strip()
    # Remove contact lines
    block = re.sub(r"(?i)(email|phone|linkedin|github).*\n", "", block)
    # Keep first 3-4 lines
    lines = [l.strip() for l in block.split("\n") if l.strip()]
    return " ".join(lines[:4])[:600]

def extract_education(text: str) -> List[Dict[str, Any]]:
    seg = _window(text, "education", 800) or text
    lines = seg.split("\n")
    edu = []
    for ln in lines:
        l = ln.strip()
        if any(dw in l.lower() for dw in DEGREE_WORDS):
            # Try year
            years = re.findall(r"(20\d{2}|19\d{2})", l)
            degree = l
            edu.append({"raw": degree, "years": list(dict.fromkeys(years))})
    # Deduplicate by raw
    seen = set(); out=[]
    for e in edu:
        if e["raw"] not in seen:
            out.append(e); seen.add(e["raw"])
    return out[:6]

def extract_experience(text: str) -> List[Dict[str, Any]]:
    seg = _window(text, "experience", 2000) or text
    blocks = re.split(r"\n\s*\n", seg)
    exp = []
    for b in blocks:
        if len(b) < 30: 
            continue
        # Look for title words + company (capitalized words sequence)
        title = None
        for tw in TITLE_WORDS:
            if re.search(rf"\b{tw}\b", b, re.I):
                title = tw; break
        # Duration
        dur = re.findall(r"((Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\s*[-–]\s*(Present|\w+[a-z]*\s+\d{4}))", b, re.I)
        if title or dur:
            exp.append({"raw": " ".join(b.split()), "duration_spans": [d[0] for d in dur]})
    return exp[:8]

def extract_certifications(text: str) -> List[str]:
    seg = _window(text, "certifications", 800) or _window(text, "courses", 800) or text
    lines = [l.strip("•- ").strip() for l in seg.split("\n") if l.strip()]
    certs = [l for l in lines if any(k in l.lower() for k in ["certificate","certification","course","udemy","coursera","nptel","edx"])]
    # Unique
    out=[]; seen=set()
    for c in certs:
        if c not in seen:
            out.append(c); seen.add(c)
    return out[:10]

def extract_projects(text: str) -> List[str]:
    seg = _window(text, "projects", 1200) or text
    lines = [l.strip("•- ").strip() for l in seg.split("\n") if l.strip()]
    projs = [l for l in lines if len(l) > 20 and any(k in l.lower() for k in ["project","app","system","model","analysis","design"])]
    out=[]; seen=set()
    for p in projs:
        if p not in seen:
            out.append(p); seen.add(p)
    return out[:10]

def extract_keywords(text: str) -> List[str]:
    if _YAKE:
        try:
            keys = [k[0] for k in _YAKE.extract_keywords(text[:4000])]
            return keys[:20]
        except Exception:
            pass
    # Fallback: top frequent meaningful words
    words = re.findall(r"[A-Za-z]{3,}", text.lower())
    stop = set("""the and for with from that this have has are was were will your you our their not but about than into over under into as per via upon within shall would could should can use used using able ableto skill skills
    """.split())
    freq = {}
    for w in words:
        if w in stop:
            continue
        freq[w] = freq.get(w,0)+1
    return [w for w,_ in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:20]]

def match_skills(text: str, vocab: Dict[str, List[str]]) -> Dict[str, List[str]]:
    t = text.lower()
    found = {k: [] for k in vocab}
    for bucket, terms in vocab.items():
        hits = set()
        for term in terms:
            term_l = term.lower()
            if term_l in t:
                hits.add(term)
            elif _FUZZ:
                # Fuzzy contains on chunks to catch minor typos
                score = process.extractOne(term_l, [t], scorer=fuzz.partial_ratio)
                if score and score[1] >= 90:
                    hits.add(term)
        found[bucket] = sorted(hits, key=lambda s: s.lower())
    return found

def extract_all(text: str, vocab: Dict[str, List[str]]) -> Dict[str, Any]:
    t = _clean(text)
    return {
        "name": extract_name(t),
        "emails": extract_emails(t),
        "phones": extract_phones(t),
        "links": extract_links(t),
        "locations": extract_locations(t),
        "summary": extract_summary(t),
        "education": extract_education(t),
        "experience": extract_experience(t),
        "projects": extract_projects(t),
        "certifications": extract_certifications(t),
        "skills": match_skills(t, vocab),
        "keywords": extract_keywords(t),
        "char_count": len(t)
    }

def cli_extract(path: str, vocab_path: str="skills_vocab.json") -> Dict[str, Any]:
    from parsers import read_any
    txt, ext = read_any(path)
    vocab = json.loads(Path(vocab_path).read_text(encoding="utf-8"))
    return {"source_file": path, "ext": ext, "result": extract_all(txt, vocab)}
