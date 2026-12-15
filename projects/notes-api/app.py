"""Notes REST API using only Python standard library."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
notes = []
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(notes)
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length) or b"{}")
        note = {"id": len(notes) + 1, "title": data.get("title", ""), "body": data.get("body", "")}
        notes.append(note); self._send(note, 201)
    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *args): pass
if __name__ == "__main__":
    print("Notes API on http://localhost:8000")
    HTTPServer(("localhost", 8000), Handler).serve_forever()
