"""Advanced resume vs job description analyzer.
Features: keyword match score, missing keywords, skill extraction, JSON report.
"""
import argparse, json, re
from collections import Counter
SKILLS = ["python","java","javascript","typescript","react","node.js","express","sql","mongodb",
"machine learning","deep learning","computer vision","opencv","pytorch","tensorflow","aws","docker",
"git","rest api","data structures","algorithms","genai","llm","rag","cyber security"]
def normalize(text): return re.sub(r"\s+", " ", text.lower())
def extract_skills(text):
    t = normalize(text)
    return [s for s in SKILLS if s in t]
def analyze(resume, jd):
    r_skills, j_skills = extract_skills(resume), extract_skills(jd)
    matched = [s for s in j_skills if s in r_skills]
    missing = [s for s in j_skills if s not in r_skills]
    score = round(100 * len(matched) / max(len(j_skills), 1), 1)
    return {"match_score_percent": score, "matched_skills": matched,
            "missing_skills": missing, "resume_skills": r_skills}
if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Resume vs JD analyzer")
    p.add_argument("resume"); p.add_argument("job"); p.add_argument("--json", action="store_true")
    a = p.parse_args()
    result = analyze(open(a.resume).read(), open(a.job).read())
    print(json.dumps(result, indent=2) if a.json else
          f"Match: {result['match_score_percent']}%\nMatched: {', '.join(result['matched_skills'])}\nMissing: {', '.join(result['missing_skills']) or 'none'}")
