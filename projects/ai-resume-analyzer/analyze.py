"""Score resume text against a job description by keyword overlap."""
import re, sys
def words(text):
    return set(re.findall(r"[a-z][a-z+#.]{1,}", text.lower()))
def score(resume, jd):
    r, j = words(resume), words(jd)
    matched = sorted(r & j)
    return round(100 * len(matched) / max(len(j), 1), 1), matched
if __name__ == "__main__":
    resume = open(sys.argv[1]).read(); jd = open(sys.argv[2]).read()
    s, m = score(resume, jd)
    print(f"Match score: {s}%\nMatched keywords: {', '.join(m)}")
