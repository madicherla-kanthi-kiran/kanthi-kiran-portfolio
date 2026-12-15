from analyze import analyze, extract_skills
def test_extract(): assert "python" in extract_skills("Python and React")
def test_score():
    r = analyze("python react sql", "python react docker")
    assert r["match_score_percent"] == 66.7 and r["missing_skills"] == ["docker"]
