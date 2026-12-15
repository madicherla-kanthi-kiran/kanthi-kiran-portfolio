"""Password strength checker with entropy, pattern/keyboard-walk penalties, and passphrase analysis."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys

_KEYBOARD_WALKS = (
    "qwerty",
    "wertyu",
    "ertyui",
    "rtyuio",
    "tyuiop",
    "asdfgh",
    "sdfghj",
    "dfghjk",
    "fghjkl",
    "zxcvbn",
    "xcvbnm",
    "qazwsx",
    "1qaz2wsx",
)
_COMMON_WORDS = ("password", "admin", "letmein", "welcome", "qwerty", "iloveyou", "passw0rd")
_SEQ_DIGITS = "01234567890"
_SEQ_ALPHA = "abcdefghijklmnopqrstuvwxyz"


def _has_sequence(lower_pw: str, length: int = 4) -> bool:
    for seq in (_SEQ_DIGITS, _SEQ_DIGITS[::-1], _SEQ_ALPHA, _SEQ_ALPHA[::-1]):
        for i in range(len(seq) - length + 1):
            if seq[i : i + length] in lower_pw:
                return True
    return False


def _detect_passphrase(pw: str) -> tuple[bool, list[str]]:
    parts = [p for p in re.split(r"[\s\-_.:]+", pw.strip()) if len(p) >= 2 and re.search(r"[A-Za-z]", p)]
    is_pp = len(parts) >= 3 and len(pw) >= 14
    return is_pp, parts


def _format_crack_time(seconds: float) -> str:
    if seconds < 1.0:
        return "instant"
    if seconds < 60.0:
        return f"{int(round(seconds))} seconds"
    if seconds < 3600.0:
        return f"{int(round(seconds / 60.0))} minutes"
    if seconds < 86400.0:
        return f"{int(round(seconds / 3600.0))} hours"
    if seconds < 2592000.0:
        return f"{int(round(seconds / 86400.0))} days"
    if seconds < 31536000.0:
        return f"{int(round(seconds / 2592000.0))} months"
    years = seconds / 31536000.0
    if years < 1000.0:
        return f"{round(years, 1)} years"
    return "centuries"


def _pool_size(pw: str) -> int:
    pool = 0
    if re.search(r"[a-z]", pw):
        pool += 26
    if re.search(r"[A-Z]", pw):
        pool += 26
    if re.search(r"\d", pw):
        pool += 10
    if re.search(r"[^A-Za-z0-9\s]", pw):
        pool += 32
    if re.search(r"\s", pw):
        pool += 1
    return max(pool, 1)


def check(pw: str) -> dict:
    """Evaluate password strength, effective entropy, crack time, warnings, and tips."""
    if not isinstance(pw, str):
        raise TypeError("password must be a string")

    if pw == "":
        return {
            "level": "weak",
            "score": 0,
            "entropy_bits": 0.0,
            "effective_entropy_bits": 0.0,
            "crack_time_seconds": 0.0,
            "crack_time": "instant",
            "is_passphrase": False,
            "warnings": ["Password cannot be empty"],
            "tips": ["Use at least 12 characters"],
        }

    score = 0
    tips: list[str] = []
    warnings: list[str] = []

    if len(pw) >= 12:
        score += 2
    elif len(pw) >= 8:
        score += 1
    else:
        tips.append("Use at least 12 characters")

    checks = [
        ("uppercase", r"[A-Z]"),
        ("lowercase", r"[a-z]"),
        ("digit", r"\d"),
        ("symbol", r"[^A-Za-z0-9]"),
    ]
    for name, pattern in checks:
        if re.search(pattern, pw):
            score += 1
        else:
            tips.append(f"Add a {name}")

    is_passphrase, words = _detect_passphrase(pw)
    if is_passphrase:
        score += 2

    raw_entropy = round(len(pw) * math.log2(max(len(set(pw)), 2)), 1)
    if is_passphrase:
        # ~11 bits per random dictionary word + separator bonus
        effective_entropy = len(words) * 11.0 + max(0, len(words) - 1) * 2.0
    else:
        effective_entropy = len(pw) * math.log2(_pool_size(pw))

    lower_pw = pw.lower()
    penalty_bits = 0.0
    penalty_score = 0

    if re.search(r"(.)\1\1", pw):
        warnings.append("Contains repeated consecutive characters")
        tips.append("Avoid repeating the same character 3+ times")
        penalty_bits += 10.0
        penalty_score += 1

    if any(walk in lower_pw for walk in _KEYBOARD_WALKS):
        warnings.append("Contains keyboard walk pattern")
        tips.append("Avoid predictable keyboard sequences like qwerty or asdf")
        penalty_bits += 12.0
        penalty_score += 1

    if _has_sequence(lower_pw, length=4):
        warnings.append("Contains sequential character pattern")
        tips.append("Avoid sequential digits or letters like 1234 or abcd")
        penalty_bits += 10.0
        penalty_score += 1

    if any(word in lower_pw for word in _COMMON_WORDS):
        warnings.append("Contains common password dictionary word")
        tips.append("Avoid common words such as password or admin")
        penalty_bits += 16.0
        penalty_score += 2

    if len(set(pw)) <= 3 and len(pw) >= 4:
        warnings.append("Very low character diversity")
        penalty_bits += 12.0
        penalty_score += 1

    effective_entropy = round(max(0.0, effective_entropy - penalty_bits), 1)
    adjusted_score = max(0, score - penalty_score)

    # Offline fast-hash estimate at 10^10 guesses/sec, average half the search space
    crack_seconds = 0.5 * (2.0 ** min(effective_entropy, 100.0)) / 1e10
    crack_seconds_rounded = round(crack_seconds, 4) if crack_seconds < 10 else round(crack_seconds, 1)

    level = "strong" if adjusted_score >= 5 else "medium" if adjusted_score >= 3 else "weak"
    return {
        "level": level,
        "score": adjusted_score,
        "entropy_bits": raw_entropy,
        "effective_entropy_bits": effective_entropy,
        "crack_time_seconds": crack_seconds_rounded,
        "crack_time": _format_crack_time(crack_seconds),
        "is_passphrase": is_passphrase,
        "warnings": warnings,
        "tips": tips,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Password strength analyzer")
    parser.add_argument("password", nargs="?", default="", help="Password to evaluate")
    args = parser.parse_args(argv)
    print(json.dumps(check(args.password), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
