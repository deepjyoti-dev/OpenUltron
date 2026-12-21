#!/usr/bin/env python3
"""Health-check and doctor script for OpenUltron free local-first overlay."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path


def check_url(url: str, timeout: float = 3.0) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return True, f"HTTP {resp.status}"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    p.add_argument("--router-url", default="http://127.0.0.1:8790")
    p.add_argument("--archive", type=Path, default=Path("OpenUltron-main.zip"))
    args = p.parse_args()

    checks = []
    for tool in ("python3", "cargo", "node", "docker"):
        found = shutil.which(tool)
        checks.append((f"tool:{tool}", found is not None, found or "not on PATH"))

    ok_ollama, msg_ollama = check_url(f"{args.ollama_url.rstrip('/')}/api/tags")
    checks.append(("ollama_tags", ok_ollama, msg_ollama))

    ok_router, msg_router = check_url(f"{args.router_url.rstrip('/')}/health")
    checks.append(("ultron_router_health", ok_router, msg_router))

    if args.archive.exists():
        digest = hashlib.sha256(args.archive.read_bytes()).hexdigest()
        checks.append(("archive_sha256", True, f"{args.archive.name}: {digest}"))
    else:
        checks.append(("archive_sha256", False, f"missing {args.archive}"))

    report = {
        "ok": all(c[1] for c in checks),
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
