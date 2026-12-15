"""AppSec Policy Gate: Python AST SAST, secret entropy scanner, HTTP header audit, and SARIF v2.1.0."""

from __future__ import annotations

import argparse
import ast
import json
import math
import os
import re
import sys
from collections import Counter
from typing import Sequence

_SARIF_SCHEMA = "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json"
_SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".pytest_cache"}
_TEXT_EXTS = {".py", ".json", ".yml", ".yaml", ".env", ".toml", ".ini", ".cfg", ".txt"}

_SECRET_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("SECRET001", "AWS Access Key ID detected", re.compile(r"\b(AKIA[0-9A-Z]{16})\b")),
    ("SECRET002", "GitHub personal access token detected", re.compile(r"\b(ghp_[A-Za-z0-9]{20,})\b")),
    (
        "SECRET003",
        "Private key block detected",
        re.compile(r"(-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----)"),
    ),
    (
        "SECRET004",
        "Hardcoded credential assignment detected",
        re.compile(
            r"""(?i)\b(?:api_key|apikey|secret_key|access_token|auth_token|password|passwd|private_key)\b\s*[:=]\s*['"]([A-Za-z0-9_\-+/=.]{8,})['"]"""
        ),
    ),
]

_ASSIGN_STRING_RE = re.compile(r"""['"]([A-Za-z0-9_\-+/=]{20,})['"]""")


def shannon_entropy(data: str) -> float:
    """Calculate Shannon entropy (bits per character) of a string."""
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    if not data:
        return 0.0
    length = len(data)
    counts = Counter(data)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def _redact_secret(token: str) -> str:
    if len(token) <= 6:
        return "****"
    return f"{token[:4]}****{token[-2:]}"


def _dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _dotted_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _is_dynamic_sql_expr(node: ast.AST) -> bool:
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return True
    return False


def _kwarg_value(call: ast.Call, name: str) -> ast.AST | None:
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


def scan_python_ast(source: str, filename: str = "<string>") -> list[dict]:
    """Scan Python source code via AST for SEC001..SEC005 security issues."""
    if not isinstance(source, str):
        raise TypeError("source must be a string")
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError:
        return []

    findings: list[dict] = []

    def _add(rule_id: str, severity: str, message: str, node: ast.AST) -> None:
        findings.append(
            {
                "rule_id": rule_id,
                "severity": severity,
                "message": message,
                "file": filename,
                "line": getattr(node, "lineno", 1),
                "col": getattr(node, "col_offset", 0),
            }
        )

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        target = _dotted_name(node.func)

        # SEC001: eval / exec
        if target in {"eval", "exec"}:
            _add("SEC001", "high", f"Dangerous dynamic execution via {target}()", node)

        # SEC002: OS command injection (subprocess shell=True, os.system, os.popen)
        elif target in {"os.system", "os.popen"}:
            _add("SEC002", "high", f"OS command execution via {target}()", node)
        elif target.startswith("subprocess."):
            shell_arg = _kwarg_value(node, "shell")
            if isinstance(shell_arg, ast.Constant) and shell_arg.value is True:
                _add("SEC002", "high", f"Subprocess invocation with shell=True ({target})", node)

        # SEC003: Unsafe deserialization (pickle.load/loads, yaml.load without SafeLoader)
        elif target in {"pickle.load", "pickle.loads", "marshal.loads"}:
            _add("SEC003", "high", f"Unsafe deserialization via {target}()", node)
        elif target == "yaml.load":
            loader = _kwarg_value(node, "Loader")
            loader_name = _dotted_name(loader) if loader is not None else ""
            if "SafeLoader" not in loader_name and "CSafeLoader" not in loader_name:
                _add("SEC003", "high", "yaml.load() without SafeLoader allows arbitrary code execution", node)

        # SEC004: Weak cryptographic hash
        elif target in {"hashlib.md5", "hashlib.sha1"}:
            _add("SEC004", "medium", f"Weak cryptographic hash algorithm: {target}", node)
        elif target == "hashlib.new" and node.args and isinstance(node.args[0], ast.Constant):
            algo = str(node.args[0].value).lower()
            if algo in {"md5", "sha1"}:
                _add("SEC004", "medium", f"Weak cryptographic hash algorithm: {algo}", node)

        # SEC005: SQL injection via dynamic query formatting in .execute() / .executemany()
        elif isinstance(node.func, ast.Attribute) and node.func.attr in {"execute", "executemany"}:
            if node.args and _is_dynamic_sql_expr(node.args[0]):
                _add("SEC005", "high", "Potential SQL injection: dynamically formatted query in execute()", node)

    findings.sort(key=lambda f: (f["line"], f["col"], f["rule_id"]))
    return findings


def scan_secrets(text: str, filename: str = "<string>") -> list[dict]:
    """Scan text for hardcoded secrets and high-entropy tokens, redacting matches with ****."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    findings: list[dict] = []
    seen_spans: set[tuple[int, str]] = set()

    for line_no, line in enumerate(text.splitlines(), start=1):
        for rule_id, msg, pattern in _SECRET_PATTERNS:
            for match in pattern.finditer(line):
                secret = match.group(1)
                if (line_no, secret) in seen_spans:
                    continue
                seen_spans.add((line_no, secret))
                findings.append(
                    {
                        "rule_id": rule_id,
                        "severity": "high",
                        "message": msg,
                        "file": filename,
                        "line": line_no,
                        "redacted_match": _redact_secret(secret),
                        "entropy": round(shannon_entropy(secret), 2),
                    }
                )

        for match in _ASSIGN_STRING_RE.finditer(line):
            token = match.group(1)
            if (line_no, token) in seen_spans:
                continue
            ent = shannon_entropy(token)
            if ent >= 4.0:
                seen_spans.add((line_no, token))
                findings.append(
                    {
                        "rule_id": "SECRET005",
                        "severity": "medium",
                        "message": "High-entropy string literal potential secret",
                        "file": filename,
                        "line": line_no,
                        "redacted_match": _redact_secret(token),
                        "entropy": round(ent, 2),
                    }
                )

    return findings


def audit_http_headers(headers: dict[str, str]) -> list[dict]:
    """Audit HTTP response headers against baseline web security policies."""
    if not isinstance(headers, dict):
        raise TypeError("headers must be a dictionary")

    norm = {str(k).lower(): str(v).strip() for k, v in headers.items()}
    findings: list[dict] = []

    required = [
        ("HDR001", "strict-transport-security", "medium", "Missing Strict-Transport-Security (HSTS) header"),
        ("HDR002", "content-security-policy", "medium", "Missing Content-Security-Policy (CSP) header"),
        ("HDR003", "x-content-type-options", "low", "Missing X-Content-Type-Options header"),
        ("HDR004", "x-frame-options", "medium", "Missing X-Frame-Options clickjacking protection header"),
        ("HDR005", "referrer-policy", "low", "Missing Referrer-Policy header"),
    ]
    for rule_id, header_name, severity, msg in required:
        if header_name not in norm or not norm[header_name]:
            findings.append(
                {
                    "rule_id": rule_id,
                    "severity": severity,
                    "header": header_name,
                    "message": msg,
                }
            )

    if norm.get("x-content-type-options", "").lower() not in ("", "nosniff"):
        findings.append(
            {
                "rule_id": "HDR003",
                "severity": "low",
                "header": "x-content-type-options",
                "message": "X-Content-Type-Options should be set to 'nosniff'",
            }
        )

    if norm.get("access-control-allow-origin") == "*":
        findings.append(
            {
                "rule_id": "HDR006",
                "severity": "medium",
                "header": "access-control-allow-origin",
                "message": "Overly permissive wildcard CORS policy (Access-Control-Allow-Origin: *)",
            }
        )

    return findings


def to_sarif(
    findings: Sequence[dict],
    tool_name: str = "appsec-policy-gate",
    version: str = "1.0.0",
) -> dict:
    """Convert scanner findings into a SARIF v2.1.0 report."""
    level_map = {"high": "error", "medium": "warning", "low": "note"}
    rules_seen: dict[str, dict] = {}
    results: list[dict] = []

    for finding in findings:
        rule_id = finding.get("rule_id", "SEC000")
        severity = finding.get("severity", "medium")
        if rule_id not in rules_seen:
            rules_seen[rule_id] = {
                "id": rule_id,
                "shortDescription": {"text": finding.get("message", rule_id)},
                "defaultConfiguration": {"level": level_map.get(severity, "warning")},
            }

        result_entry: dict = {
            "ruleId": rule_id,
            "level": level_map.get(severity, "warning"),
            "message": {"text": finding.get("message", rule_id)},
        }
        if "file" in finding:
            loc: dict = {"physicalLocation": {"artifactLocation": {"uri": str(finding["file"])}}}
            if "line" in finding:
                region: dict = {"startLine": int(finding["line"])}
                if "col" in finding:
                    region["startColumn"] = int(finding["col"]) + 1
                loc["physicalLocation"]["region"] = region
            result_entry["locations"] = [loc]
        results.append(result_entry)

    return {
        "$schema": _SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": tool_name,
                        "version": version,
                        "rules": list(rules_seen.values()),
                    }
                },
                "results": results,
            }
        ],
    }


def _severity_passes(findings: Sequence[dict], fail_on: str | None) -> bool:
    if fail_on is None:
        return True
    rank = {"low": 1, "medium": 2, "high": 3}
    if fail_on not in rank:
        raise ValueError("fail_on must be one of 'low', 'medium', 'high', or None")
    threshold = rank[fail_on]
    return not any(rank.get(f.get("severity", "low"), 1) >= threshold for f in findings)


def scan_directory(root_path: str | os.PathLike[str], fail_on: str | None = None) -> dict:
    """Recursively scan a file or directory for Python AST issues and hardcoded secrets."""
    root = os.fspath(root_path)
    if not os.path.exists(root):
        raise FileNotFoundError(f"Path not found: {root}")

    targets: list[str] = []
    if os.path.isfile(root):
        targets.append(root)
    else:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS)
            for fname in sorted(filenames):
                _, ext = os.path.splitext(fname)
                if ext.lower() in _TEXT_EXTS:
                    targets.append(os.path.join(dirpath, fname))

    all_findings: list[dict] = []
    for path in targets:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError:
            continue
        rel = os.path.relpath(path, root) if os.path.isdir(root) else path
        if path.endswith(".py"):
            all_findings.extend(scan_python_ast(content, filename=rel))
        all_findings.extend(scan_secrets(content, filename=rel))

    counts = {"high": 0, "medium": 0, "low": 0}
    for f in all_findings:
        sev = f.get("severity", "low")
        counts[sev] = counts.get(sev, 0) + 1

    return {
        "root": root,
        "files_scanned": len(targets),
        "total_findings": len(all_findings),
        "by_severity": counts,
        "passed": _severity_passes(all_findings, fail_on),
        "findings": all_findings,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AppSec Policy Gate Scanner")
    parser.add_argument("path", help="File or directory to scan")
    parser.add_argument("--sarif", action="store_true", help="Output SARIF v2.1.0 JSON")
    parser.add_argument("--fail-on", choices=["low", "medium", "high"], default=None)
    args = parser.parse_args(argv)

    try:
        report = scan_directory(args.path, fail_on=args.fail_on)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    payload = to_sarif(report["findings"]) if args.sarif else report
    print(json.dumps(payload, indent=2))
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
