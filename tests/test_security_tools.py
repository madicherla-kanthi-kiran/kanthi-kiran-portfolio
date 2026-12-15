"""Comprehensive tests for appsec-policy-gate/scanner.py and password-strength/checker.py."""

from __future__ import annotations

import importlib.util
import json
import os
import pytest

_SCANNER_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "appsec-policy-gate", "scanner.py")
)
_SCANNER_SPEC = importlib.util.spec_from_file_location("appsec_policy_gate_scanner", _SCANNER_PATH)
scanner = importlib.util.module_from_spec(_SCANNER_SPEC)
assert _SCANNER_SPEC and _SCANNER_SPEC.loader
_SCANNER_SPEC.loader.exec_module(scanner)

_CHECKER_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "password-strength", "checker.py")
)
_CHECKER_SPEC = importlib.util.spec_from_file_location("password_strength_checker", _CHECKER_PATH)
checker = importlib.util.module_from_spec(_CHECKER_SPEC)
assert _CHECKER_SPEC and _CHECKER_SPEC.loader
_CHECKER_SPEC.loader.exec_module(checker)


def test_shannon_entropy():
    assert scanner.shannon_entropy("") == 0.0
    assert scanner.shannon_entropy("aaaa") == 0.0
    assert scanner.shannon_entropy("abcd") == pytest.approx(2.0)


def test_scan_python_ast_detects_sec001_through_sec005():
    vuln_code = """
import hashlib, os, pickle, subprocess, yaml
eval("1+1")
subprocess.run("ls", shell=True)
pickle.loads(b"data")
yaml.load("a: 1")
hashlib.md5(b"abc")
cursor.execute(f"SELECT * FROM users WHERE id = {uid}")
"""
    findings = scanner.scan_python_ast(vuln_code, filename="app.py")
    rules = {f["rule_id"] for f in findings}
    assert {"SEC001", "SEC002", "SEC003", "SEC004", "SEC005"}.issubset(rules)


def test_scan_python_ast_handles_syntax_error_and_safe_yaml():
    assert scanner.scan_python_ast("def broken(:\n  pass") == []
    safe_code = "import yaml, hashlib\nyaml.load('a: 1', Loader=yaml.SafeLoader)\nhashlib.sha256(b'ok')\n"
    assert scanner.scan_python_ast(safe_code) == []


def test_scan_secrets_redacts_matches():
    fake_aws = "AKIA" + "IOSFODNN7EXAMPLE"
    fake_pw = "SuperSecretValue123"
    sample = f'AWS_KEY = "{fake_aws}"\npassword = "{fake_pw}"\n'
    findings = scanner.scan_secrets(sample, filename="config.py")
    assert len(findings) >= 2
    for finding in findings:
        assert "****" in finding["redacted_match"]
        assert fake_aws not in str(finding)
        assert fake_pw not in str(finding)


def test_audit_http_headers():
    bad = scanner.audit_http_headers({"Access-Control-Allow-Origin": "*"})
    rule_ids = {f["rule_id"] for f in bad}
    assert {"HDR001", "HDR002", "HDR003", "HDR004", "HDR005", "HDR006"}.issubset(rule_ids)

    good = scanner.audit_http_headers(
        {
            "Strict-Transport-Security": "max-age=63072000",
            "Content-Security-Policy": "default-src 'self'",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
        }
    )
    assert good == []


def test_to_sarif_and_scan_directory_cli(tmp_path, capsys):
    target = tmp_path / "vuln.py"
    target.write_text("exec('print(1)')\n", encoding="utf-8")

    report = scanner.scan_directory(str(tmp_path), fail_on="high")
    assert report["files_scanned"] == 1
    assert report["total_findings"] == 1
    assert report["passed"] is False

    sarif = scanner.to_sarif(report["findings"])
    assert sarif["version"] == "2.1.0"
    assert sarif["runs"][0]["results"][0]["ruleId"] == "SEC001"
    assert sarif["runs"][0]["results"][0]["level"] == "error"

    rc = scanner.main([str(tmp_path), "--sarif", "--fail-on", "high"])
    assert rc == 2
    cli_sarif = json.loads(capsys.readouterr().out)
    assert cli_sarif["version"] == "2.1.0"


def test_password_empty_and_backward_compat():
    empty = checker.check("")
    assert empty["level"] == "weak"
    assert empty["score"] == 0
    assert empty["crack_time"] == "instant"
    assert empty["warnings"]

    compat = checker.check("MyPass@12345")
    assert compat["level"] == "strong"
    assert compat["effective_entropy_bits"] > 0


def test_password_penalties_and_passphrase():
    walk = checker.check("Qwerty1234!")
    assert any("keyboard walk" in w.lower() for w in walk["warnings"])
    assert any("sequential" in w.lower() for w in walk["warnings"])

    repeated = checker.check("Aaaa1111!!!!")
    assert any("repeated" in w.lower() for w in repeated["warnings"])

    pp = checker.check("correct-horse-battery-staple")
    assert pp["is_passphrase"] is True
    assert pp["level"] == "strong"
    assert pp["effective_entropy_bits"] >= 40.0
