"""Comprehensive tests for projects/ai-resume-analyzer/analyze.py."""

from __future__ import annotations

import importlib.util
import os
import pytest

_ANALYZE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "ai-resume-analyzer", "analyze.py")
)
_SPEC = importlib.util.spec_from_file_location("ai_resume_analyzer_analyze", _ANALYZE_PATH)
analyze_mod = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(analyze_mod)


def test_java_does_not_match_inside_javascript():
    skills = analyze_mod.extract_skills("Frontend engineer skilled in JavaScript, TypeScript, and ReactJS")
    assert "javascript" in skills
    assert "typescript" in skills
    assert "react" in skills
    assert "java" not in skills


def test_cpp_and_nodejs_boundaries():
    skills = analyze_mod.extract_skills("Built services with C++, NodeJS, and K8s")
    assert "c++" in skills
    assert "node.js" in skills
    assert "kubernetes" in skills


def test_weighted_scoring_and_roadmap():
    res = analyze_mod.analyze(
        "Python and SQL developer with Git",
        "Seeking Python, SQL, Docker, and Kubernetes engineer",
        weights={"docker": 3.0, "kubernetes": 2.0},
    )
    assert res["match_score_percent"] == 50.0
    # Total weights = 1 (python) + 1 (sql) + 3 (docker) + 2 (kubernetes) = 7; matched = 2 -> 28.6%
    assert res["weighted_score_percent"] == pytest.approx(28.6, abs=0.1)
    assert res["matched_skills"] == ["python", "sql"]
    assert res["missing_skills"] == ["docker", "kubernetes"]
    assert res["roadmap"][0]["skill"] == "docker"
    assert res["roadmap"][0]["priority"] == "high"
    assert "cloud_devops" in res["skill_categories"]


def test_backward_compatible_output_keys():
    res = analyze_mod.analyze("python react sql", "python react docker")
    assert res["match_score_percent"] == 66.7
    assert res["missing_skills"] == ["docker"]
    assert res["matched_skills"] == ["python", "react"]
    assert res["resume_skills"] == ["python", "react", "sql"]
