"""Comprehensive tests for secondary portfolio projects (cleaner, expenses, job tracker, notes API, planner)."""

from __future__ import annotations

import errno
import http.client
import importlib.util
import io
import json
import os
import threading
import urllib.error
import urllib.request
import pytest


def _load(rel_path: str, module_name: str):
    full = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", rel_path))
    spec = importlib.util.spec_from_file_location(module_name, full)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


clean_mod = _load("projects/excel-cleaner/clean.py", "excel_cleaner_clean")
expenses_mod = _load("projects/expense-tracker/expenses.py", "expense_tracker_expenses")
tracker_mod = _load("projects/job-tracker/tracker.py", "job_tracker_tracker")
notes_mod = _load("projects/notes-api/app.py", "notes_api_app")
planner_mod = _load("projects/study-planner/planner.py", "study_planner_planner")


def test_excel_cleaner_csv_and_stdlib_fallback(tmp_path, monkeypatch):
    raw_csv = tmp_path / "dirty.csv"
    out_csv = tmp_path / "clean.csv"
    out_stdlib = tmp_path / "clean_stdlib.csv"
    raw_csv.write_text(
        "Full Name, Email Address\n"
        "  Alice  , alice@example.com \n"
        "Alice,alice@example.com\n"
        "Bob, none\n",
        encoding="utf-8",
    )

    rep1 = clean_mod.clean(str(raw_csv), str(out_csv))
    assert rep1["rows_before"] == 3
    assert rep1["rows_after"] == 2
    assert rep1["duplicates_removed"] == 1
    assert rep1["missing_by_column"] == {"full_name": 0, "email_address": 1}

    monkeypatch.setattr(clean_mod, "pd", None)
    rep2 = clean_mod.clean(str(raw_csv), str(out_stdlib))
    assert rep2 == rep1


def test_expense_tracker_validation_and_isolated_db(tmp_path):
    db_file = tmp_path / "expenses.json"
    expenses_mod.add(120.5, "Food", note="Lunch", db_path=db_file)
    expenses_mod.add(79.5, "Food", note="Coffee", db_path=db_file)
    expenses_mod.add(50.0, "Books", db_path=db_file)

    rep = expenses_mod.summary(db_path=db_file)
    assert rep["total"] == 250.0
    assert rep["by_category"] == {"Food": 200.0, "Books": 50.0}
    assert rep["entries"] == 3

    with pytest.raises(ValueError):
        expenses_mod.add(-10, "Food", db_path=db_file)
    with pytest.raises(ValueError):
        expenses_mod.add(10, "   ", db_path=db_file)


def test_job_tracker_validation_and_isolated_db(tmp_path):
    db_file = tmp_path / "apps.json"
    tracker_mod.add("Acme", "Backend Engineer", status="applied", db_path=db_file)
    tracker_mod.add("Beta", "ML Engineer", status="interview", db_path=db_file)

    st = tracker_mod.stats(db_path=db_file)
    assert st["total"] == 2
    assert st["by_status"] == {"applied": 1, "interview": 1}

    with pytest.raises(ValueError):
        tracker_mod.add("Acme", "SWE", status="invalid_stage", db_path=db_file)
    with pytest.raises(ValueError):
        tracker_mod.add("", "SWE", db_path=db_file)


class _BytesIOSocket:
    def __init__(self, raw: bytes) -> None:
        self._buf = io.BytesIO(raw)

    def makefile(self, *_args, **_kwargs):
        return self._buf


def _is_socket_permission_error(exc: BaseException) -> bool:
    candidates = [exc, getattr(exc, "reason", None)]
    for err in candidates:
        if err is None:
            continue
        if getattr(err, "winerror", None) == 10013 or getattr(err, "errno", None) == errno.EACCES:
            return True
    return False


def _dispatch_http_stream(
    handler_cls,
    method: str,
    path: str,
    body: bytes = b"",
    headers: dict[str, str] | None = None,
) -> tuple[int, dict]:
    hdrs = dict(headers or {})
    if body:
        hdrs.setdefault("Content-Length", str(len(body)))
    header_lines = "".join(f"{k}: {v}\r\n" for k, v in hdrs.items())
    raw_req = f"{method} {path} HTTP/1.1\r\nHost: 127.0.0.1\r\n{header_lines}\r\n".encode("ascii") + body

    handler = handler_cls.__new__(handler_cls)
    handler.rfile = io.BytesIO(raw_req)
    handler.wfile = io.BytesIO()
    handler.client_address = ("127.0.0.1", 0)
    handler.server = None
    handler.close_connection = True
    handler.handle_one_request()

    resp = http.client.HTTPResponse(_BytesIOSocket(handler.wfile.getvalue()))
    resp.begin()
    return resp.status, json.loads(resp.read().decode("utf-8"))


def _verify_notes_lifecycle_via_streams() -> None:
    handler_cls = notes_mod.make_handler(notes_mod.NotesStore())

    status, payload = _dispatch_http_stream(handler_cls, "GET", "/health")
    assert status == 200
    assert payload["status"] == "ok"

    body = json.dumps({"title": "Design", "body": "DAG runner"}).encode("utf-8")
    status, created = _dispatch_http_stream(
        handler_cls,
        "POST",
        "/notes",
        body=body,
        headers={"Content-Type": "application/json"},
    )
    assert status == 201
    assert created["id"] == 1
    assert created["title"] == "Design"

    status, fetched = _dispatch_http_stream(handler_cls, "GET", "/notes/1")
    assert status == 200
    assert fetched["body"] == "DAG runner"

    status, err_404 = _dispatch_http_stream(handler_cls, "GET", "/notes/999")
    assert status == 404
    assert "error" in err_404

    status, err_400 = _dispatch_http_stream(
        handler_cls,
        "POST",
        "/notes",
        body=b"{bad json",
        headers={"Content-Type": "application/json"},
    )
    assert status == 400
    assert "error" in err_400

    status, deleted = _dispatch_http_stream(handler_cls, "DELETE", "/notes/1")
    assert status == 200
    assert deleted == {"deleted": 1}


def test_notes_api_real_http_lifecycle():
    server = None
    try:
        server = notes_mod.create_server("127.0.0.1", 0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"

        with urllib.request.urlopen(f"{base}/health") as resp:
            assert resp.status == 200
            assert json.loads(resp.read())["status"] == "ok"

        req = urllib.request.Request(
            f"{base}/notes",
            data=json.dumps({"title": "Design", "body": "DAG runner"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 201
            created = json.loads(resp.read())
            assert created["id"] == 1
            assert created["title"] == "Design"

        with urllib.request.urlopen(f"{base}/notes/1") as resp:
            assert resp.status == 200
            assert json.loads(resp.read())["body"] == "DAG runner"

        with pytest.raises(urllib.error.HTTPError) as exc_404:
            urllib.request.urlopen(f"{base}/notes/999")
        try:
            assert exc_404.value.code == 404
        finally:
            exc_404.value.close()

        bad_req = urllib.request.Request(
            f"{base}/notes",
            data=b"{bad json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_400:
            urllib.request.urlopen(bad_req)
        try:
            assert exc_400.value.code == 400
        finally:
            exc_400.value.close()

        del_req = urllib.request.Request(f"{base}/notes/1", method="DELETE")
        with urllib.request.urlopen(del_req) as resp:
            assert resp.status == 200
            assert json.loads(resp.read()) == {"deleted": 1}
    except (OSError, urllib.error.URLError) as exc:
        if not _is_socket_permission_error(exc):
            raise
        _verify_notes_lifecycle_via_streams()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()


def test_study_planner_validation_and_empty_topics():
    sched = planner_mod.plan(["Graphs", "DP", "SQL"], days=2)
    assert sched["Day 1"] == ["Graphs", "SQL", "Revision + practice questions"]
    assert sched["Day 2"] == ["DP", "Revision + practice questions"]

    empty_sched = planner_mod.plan([], days=3)
    assert len(empty_sched) == 3
    assert all(v == ["Revision + practice questions"] for v in empty_sched.values())

    with pytest.raises(ValueError):
        planner_mod.plan(["SQL"], days=0)
