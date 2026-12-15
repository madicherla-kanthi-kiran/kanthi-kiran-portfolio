"""Notes REST API using only Python standard library with NotesStore and routing."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse


class NotesStore:
    """Thread-safe in-memory notes repository with monotonic integer IDs."""

    def __init__(self, max_notes: int = 10_000) -> None:
        self._lock = threading.Lock()
        self._notes: list[dict] = []
        self._next_id = 1
        self._max_notes = max_notes

    def list_notes(self) -> list[dict]:
        with self._lock:
            return [dict(n) for n in self._notes]

    def get_note(self, note_id: int) -> dict | None:
        with self._lock:
            for note in self._notes:
                if note["id"] == note_id:
                    return dict(note)
        return None

    def create_note(self, title: str, body: str = "") -> dict:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        if not isinstance(body, str):
            raise ValueError("body must be a string")
        with self._lock:
            if len(self._notes) >= self._max_notes:
                raise ValueError("Note store capacity reached")
            note = {"id": self._next_id, "title": title.strip(), "body": body}
            self._next_id += 1
            self._notes.append(note)
            return dict(note)

    def delete_note(self, note_id: int) -> bool:
        with self._lock:
            for idx, note in enumerate(self._notes):
                if note["id"] == note_id:
                    del self._notes[idx]
                    return True
        return False


def make_handler(store: NotesStore) -> type[BaseHTTPRequestHandler]:
    """Create an HTTP request handler class bound to the provided NotesStore."""

    class NotesHandler(BaseHTTPRequestHandler):
        timeout = 5.0

        def _send(self, obj: object, code: int = 200) -> None:
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _parse_note_id(self, path: str) -> int | None:
            prefix = "/notes/"
            if not path.startswith(prefix):
                return None
            raw_id = path[len(prefix) :]
            if not raw_id.isdigit():
                raise ValueError("Invalid note id")
            return int(raw_id)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/health":
                self._send({"status": "ok", "notes": len(store.list_notes())})
                return
            if path == "/notes":
                self._send(store.list_notes())
                return
            if path.startswith("/notes/"):
                try:
                    note_id = self._parse_note_id(path)
                except ValueError:
                    self._send({"error": "Invalid note ID"}, 400)
                    return
                note = store.get_note(note_id) if note_id is not None else None
                if note is None:
                    self._send({"error": "Note not found"}, 404)
                else:
                    self._send(note)
                return
            self._send({"error": "Not found"}, 404)

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            if path != "/notes":
                self._send({"error": "Not found"}, 404)
                return

            try:
                length = int(self.headers.get("Content-Length", 0))
            except ValueError:
                self._send({"error": "Invalid Content-Length"}, 400)
                return
            if length < 0 or length > 1_048_576:
                self._send({"error": "Invalid payload size"}, 400)
                return

            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send({"error": "Malformed JSON payload"}, 400)
                return

            if not isinstance(data, dict):
                self._send({"error": "JSON body must be an object"}, 400)
                return

            try:
                note = store.create_note(data.get("title"), data.get("body", ""))
            except ValueError as exc:
                self._send({"error": str(exc)}, 400)
                return
            self._send(note, 201)

        def do_DELETE(self) -> None:
            path = urlparse(self.path).path
            if path.startswith("/notes/"):
                try:
                    note_id = self._parse_note_id(path)
                except ValueError:
                    self._send({"error": "Invalid note ID"}, 400)
                    return
                if note_id is not None and store.delete_note(note_id):
                    self._send({"deleted": note_id})
                else:
                    self._send({"error": "Note not found"}, 404)
                return
            self._send({"error": "Not found"}, 404)

        def log_message(self, *args) -> None:
            pass

    return NotesHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 0,
    store: NotesStore | None = None,
) -> HTTPServer:
    """Instantiate an HTTPServer with a dedicated NotesStore."""
    resolved_store = NotesStore() if store is None else store
    server = HTTPServer((host, port), make_handler(resolved_store))
    server.timeout = 5.0
    server.store = resolved_store  # type: ignore[attr-defined]
    return server


_DEFAULT_STORE = NotesStore()
Handler = make_handler(_DEFAULT_STORE)


if __name__ == "__main__":
    srv = create_server("localhost", 8000, _DEFAULT_STORE)
    print("Notes API on http://localhost:8000")
    srv.serve_forever()
