"""Resume vs Job Description analyzer with boundary-aware skill matching and canonical skill graph."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from typing import Mapping, Sequence

CANONICAL_SKILLS: dict[str, dict[str, object]] = {
    "python": {"category": "languages", "aliases": ["python3"]},
    "java": {"category": "languages", "aliases": []},
    "javascript": {"category": "languages", "aliases": ["es6"]},
    "typescript": {"category": "languages", "aliases": []},
    "c++": {"category": "languages", "aliases": ["cpp"]},
    "go": {"category": "languages", "aliases": ["golang"]},
    "react": {"category": "frontend", "aliases": ["reactjs", "react.js"]},
    "node.js": {"category": "backend", "aliases": ["nodejs"]},
    "express": {"category": "backend", "aliases": ["expressjs"]},
    "fastapi": {"category": "backend", "aliases": []},
    "rest api": {"category": "backend", "aliases": ["restful api", "rest apis"]},
    "sql": {"category": "data", "aliases": []},
    "postgresql": {"category": "data", "aliases": ["postgres"]},
    "mongodb": {"category": "data", "aliases": ["mongo"]},
    "machine learning": {"category": "ai_ml", "aliases": ["ml"]},
    "deep learning": {"category": "ai_ml", "aliases": ["dl"]},
    "computer vision": {"category": "ai_ml", "aliases": ["cv"]},
    "opencv": {"category": "ai_ml", "aliases": []},
    "pytorch": {"category": "ai_ml", "aliases": []},
    "tensorflow": {"category": "ai_ml", "aliases": []},
    "genai": {"category": "ai_ml", "aliases": ["generative ai"]},
    "llm": {"category": "ai_ml", "aliases": ["llms", "large language models"]},
    "rag": {"category": "ai_ml", "aliases": ["retrieval augmented generation"]},
    "aws": {"category": "cloud_devops", "aliases": ["amazon web services"]},
    "docker": {"category": "cloud_devops", "aliases": []},
    "kubernetes": {"category": "cloud_devops", "aliases": ["k8s"]},
    "git": {"category": "cloud_devops", "aliases": []},
    "ci/cd": {"category": "cloud_devops", "aliases": ["cicd"]},
    "data structures": {"category": "cs_fundamentals", "aliases": ["dsa"]},
    "algorithms": {"category": "cs_fundamentals", "aliases": []},
    "cyber security": {"category": "security", "aliases": ["cybersecurity", "appsec"]},
}

SKILLS: list[str] = list(CANONICAL_SKILLS.keys())

SKILL_ALIASES: dict[str, str] = {}
for _canonical, _meta in CANONICAL_SKILLS.items():
    SKILL_ALIASES[_canonical] = _canonical
    for _alias in _meta["aliases"]:
        SKILL_ALIASES[_alias] = _canonical

_BOUNDARY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        canonical,
        re.compile(
            "|".join(
                rf"(?<![a-z0-9_+#.]){re.escape(term)}(?![a-z0-9_+#.])"
                for term in [_canonical, *_meta["aliases"]]
            )
        ),
    )
    for _canonical, _meta in CANONICAL_SKILLS.items()
    for canonical in [_canonical]
]


def normalize(text: str) -> str:
    """Normalize text to lowercase single-spaced form."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_skills(text: str) -> list[str]:
    """Extract canonical skills using boundary-aware matching to avoid substring false positives."""
    normalized = normalize(text)
    if not normalized:
        return []
    found: list[str] = []
    for canonical, pattern in _BOUNDARY_PATTERNS:
        if pattern.search(normalized):
            found.append(canonical)
    return found


def _build_category_breakdown(matched: Sequence[str], missing: Sequence[str]) -> dict[str, dict[str, list[str]]]:
    categories: dict[str, dict[str, list[str]]] = defaultdict(lambda: {"matched": [], "missing": []})
    for skill in matched:
        cat = str(CANONICAL_SKILLS[skill]["category"])
        categories[cat]["matched"].append(skill)
    for skill in missing:
        cat = str(CANONICAL_SKILLS[skill]["category"])
        categories[cat]["missing"].append(skill)
    return dict(categories)


def _resolve_weight(skill: str, weights: Mapping[str, float] | None) -> float:
    if not weights:
        return 1.0
    if skill in weights:
        val = float(weights[skill])
    else:
        val = 1.0
        for raw_key, raw_val in weights.items():
            canonical = SKILL_ALIASES.get(raw_key.lower().strip(), raw_key.lower().strip())
            if canonical == skill:
                val = float(raw_val)
                break
    if val < 0:
        raise ValueError(f"Weight for skill '{skill}' must be >= 0")
    return val


def analyze(
    resume: str,
    jd: str,
    weights: Mapping[str, float] | None = None,
) -> dict:
    """Analyze resume against job description with unweighted/weighted match and upskilling roadmap."""
    r_skills = extract_skills(resume)
    j_skills = extract_skills(jd)

    r_set = set(r_skills)
    matched = [s for s in j_skills if s in r_set]
    missing = [s for s in j_skills if s not in r_set]

    score = round(100.0 * len(matched) / max(len(j_skills), 1), 1)

    skill_weights = {s: _resolve_weight(s, weights) for s in j_skills}
    total_weight = sum(skill_weights.values())
    if total_weight > 0:
        matched_weight = sum(skill_weights[s] for s in matched)
        weighted_score = round(100.0 * matched_weight / total_weight, 1)
    else:
        weighted_score = 0.0

    roadmap = [
        {
            "skill": s,
            "category": str(CANONICAL_SKILLS[s]["category"]),
            "weight": skill_weights[s],
            "priority": "high" if skill_weights[s] > 1.0 else "medium",
        }
        for s in sorted(missing, key=lambda item: (-skill_weights[item], SKILLS.index(item)))
    ]

    return {
        "match_score_percent": score,
        "weighted_score_percent": weighted_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skills": r_skills,
        "skill_categories": _build_category_breakdown(matched, missing),
        "roadmap": roadmap,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resume vs JD analyzer")
    parser.add_argument("resume")
    parser.add_argument("job")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    with open(args.resume, encoding="utf-8") as r_fh:
        resume_text = r_fh.read()
    with open(args.job, encoding="utf-8") as j_fh:
        job_text = j_fh.read()

    result = analyze(resume_text, job_text)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"Match: {result['match_score_percent']}% (Weighted: {result['weighted_score_percent']}%)\n"
            f"Matched: {', '.join(result['matched_skills'])}\n"
            f"Missing: {', '.join(result['missing_skills']) or 'none'}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
