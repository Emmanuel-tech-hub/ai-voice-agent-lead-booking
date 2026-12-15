"""Tool webhook for the voice agent. Python standard library only.

Endpoints
  GET  /health                  -> {"ok": true}
  POST /tools/<tool_name>       -> body = tool arguments as JSON, returns the tool result
  POST /webhook                 -> Vapi-style tool-call payload (see README), returns {"results": [...]}

Optional: set WEBHOOK_SECRET and the server will require the header
`x-webhook-secret: <value>` on every POST.

Run:  py server/app.py      (listens on PORT, default 8787)
"""
from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_tools import TOOLS  # noqa: E402

PORT = int(os.getenv("PORT", "8787"))
SECRET = os.getenv("WEBHOOK_SECRET", "")


def run_tool(name: str, args: dict) -> dict:
    fn = TOOLS.get(name)
    if fn is None:
        return {"error": f"unknown tool '{name}'"}
    try:
        return fn(**(args or {}))
    except TypeError as exc:  # wrong / missing arguments from the model
        return {"error": f"bad arguments: {exc}"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        if self.path == "/health":
            return self._send(200, {"ok": True, "tools": sorted(TOOLS)})
        self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        if SECRET and self.headers.get("x-webhook-secret") != SECRET:
            return self._send(401, {"error": "unauthorized"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "invalid JSON"})

        if self.path.startswith("/tools/"):
            return self._send(200, run_tool(self.path.removeprefix("/tools/"), data))

        if self.path == "/webhook":
            calls = (data.get("message") or {}).get("toolCallList") or []
            results = []
            for call in calls:
                fn = call.get("function") or {}
                args = fn.get("arguments") or {}
                if isinstance(args, str):
                    args = json.loads(args or "{}")
                results.append({"toolCallId": call.get("id"), "result": json.dumps(run_tool(fn.get("name", ""), args))})
            return self._send(200, {"results": results})

        self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):  # quieter logs
        sys.stderr.write("[webhook] " + fmt % args + "\n")


if __name__ == "__main__":
    print(f"Voice agent tool server on http://localhost:{PORT}  (tools: {', '.join(sorted(TOOLS))})")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
