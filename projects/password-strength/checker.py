"""Password strength checker with entropy estimate and feedback."""
import math, re, sys
def check(pw):
    score, tips = 0, []
    if len(pw) >= 12: score += 2
    elif len(pw) >= 8: score += 1
    else: tips.append("Use at least 12 characters")
    for name, pattern in [("uppercase", r"[A-Z]"), ("lowercase", r"[a-z]"), ("digit", r"\d"), ("symbol", r"[^A-Za-z0-9]")]:
        if re.search(pattern, pw): score += 1
        else: tips.append(f"Add a {name}")
    entropy = round(len(pw) * math.log2(max(len(set(pw)), 2)), 1)
    level = "strong" if score >= 5 else "medium" if score >= 3 else "weak"
    return {"level": level, "score": score, "entropy_bits": entropy, "tips": tips}
if __name__ == "__main__":
    import json; print(json.dumps(check(sys.argv[1]), indent=2))
