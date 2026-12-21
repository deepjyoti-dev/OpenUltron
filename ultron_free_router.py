#!/usr/bin/env python3
"""Local-first smart model router & SQLite WAL ledger for OpenUltron (zero API cost)."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sqlite3
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class RouterLedger:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS routing_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tier TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt_chars INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def record(self, tier: str, model: str, prompt_chars: int, status: str) -> None:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.conn.execute(
            "INSERT INTO routing_ledger (tier, model, prompt_chars, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (tier, model, prompt_chars, status, now),
        )
        self.conn.commit()

    def summary(self) -> dict:
        rows = self.conn.execute(
            "SELECT tier, model, COUNT(*) FROM routing_ledger GROUP BY tier, model"
        ).fetchall()
        return {"routes": [{"tier": t, "model": m, "count": c} for t, m, c in rows]}


def select_model(prompt: str, default_model: str, fast_model: str, reasoning_model: str) -> tuple[str, str]:
    text = prompt.lower()
    if any(k in text for k in ("prove", "architect", "audit", "security", "multi-step", "debug")):
        return "reasoning", reasoning_model
    if len(prompt) < 160:
        return "fast", fast_model
    return "default", default_model


def make_handler(ledger: RouterLedger, base_url: str, default_m: str, fast_m: str, reason_m: str):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path == "/health":
                self._send_json(200, {"ok": True, "upstream": base_url, "models": {"fast": fast_m, "default": default_m, "reasoning": reason_m}})
                return
            if self.path == "/stats":
                self._send_json(200, ledger.summary())
                return
            self._send_json(404, {"error": "use /health, /stats, or POST /route"})

        def do_POST(self) -> None:
            if self.path != "/route":
                self._send_json(404, {"error": "use POST /route"})
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")
            prompt = str(payload.get("prompt", ""))
            tier, model = select_model(prompt, default_m, fast_m, reason_m)
            ledger.record(tier, model, len(prompt), "selected")
            self._send_json(
                200,
                {
                    "tier": tier,
                    "model": model,
                    "upstream_endpoint": f"{base_url.rstrip('/')}/chat/completions",
                    "prompt_chars": len(prompt),
                },
            )

        def _send_json(self, code: int, data: dict) -> None:
            body = json.dumps(data).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt: str, *args) -> None:
            return

    return Handler


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8790)
    p.add_argument("--db", type=Path, default=Path("ultron_router.db"))
    args = p.parse_args()

    base_url = os.environ.get("ULTRON_LOCAL_BASE_URL", "http://127.0.0.1:11434/v1")
    default_m = os.environ.get("ULTRON_DEFAULT_MODEL", "qwen2.5-coder:14b")
    fast_m = os.environ.get("ULTRON_FAST_MODEL", "qwen2.5-coder:3b")
    reason_m = os.environ.get("ULTRON_REASONING_MODEL", "deepseek-r1:14b")

    ledger = RouterLedger(args.db)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(ledger, base_url, default_m, fast_m, reason_m))
    print(f"OpenUltron free router listening on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
