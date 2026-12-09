"""Minimal HTTP server exposing GET /jobs?city=...&q=..."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)


class JobFeedHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/jobs":
            params = parse_qs(parsed.query)
            city = params.get("city", [None])[0]
            q = params.get("q", [None])[0]
            fresher_param = params.get("fresher_only", ["true"])[0].lower()
            fresher_only = fresher_param not in ("false", "0", "no")
            results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
            self._send_json(200, results)
        elif parsed.path == "/health":
            self._send_json(200, {"status": "ok", "total_jobs": len(JOBS)})
        else:
            self._send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        # Keep stdout/stderr clean during tests unless needed
        pass


def run_server(host="0.0.0.0", port=None):
    if port is None:
        port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), JobFeedHandler)
    display_host = "127.0.0.1" if host == "0.0.0.0" else host
    print(f"Serving job feed on http://{display_host}:{port}/jobs", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    run_server()
