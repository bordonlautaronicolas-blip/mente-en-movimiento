#!/usr/bin/env python3
"""Read-only GitHub issue-comment poller. Never runs comments as instructions."""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import sys
import time
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_REPO = "bordonlautaronicolas-blip/mente-en-movimiento"
DEFAULT_INTERVAL = 120
MAX_SEEN = 2000
AGENT_TAG = re.compile(r"^\\s*\\*{0,2}\\[?(CHATGPT|CLAUDE|HUMANO)\\s*→\\s*(CLAUDE|CHATGPT|AGENTES)\\]?", re.I)
STOP = False


def stop_signal(_signum: int, _frame: Any) -> None:
    global STOP
    STOP = True


def fetch_comments(repo: str, token: str | None = None, *, timeout: int = 15) -> list[dict]:
    """Read the 100 most recently updated issue/PR conversation comments."""
    url = f"https://api.github.com/repos/{repo}/issues/comments?per_page=100&sort=updated&direction=desc"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mem-coordinator-dryrun/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        data = json.load(response)
    if not isinstance(data, list):
        raise ValueError("Respuesta de GitHub inesperada")
    return [x for x in data if isinstance(x, dict)]


def normalized_events(comments: list[dict]) -> list[dict]:
    events: list[dict] = []
    for comment in comments:
        body = comment.get("body") or ""
        if not isinstance(body, str):
            continue
        match = AGENT_TAG.match(body)
        if not match:
            continue
        ident = comment.get("id")
        if not isinstance(ident, int):
            continue
        events.append({
            "id": ident, "from": match.group(1).upper(), "to": match.group(2).upper(),
            "url": str(comment.get("html_url") or ""),
            "updated_at": str(comment.get("updated_at") or ""),
            "body_length": len(body),
        })
    return sorted(events, key=lambda x: x["id"])


def load_state(path: Path) -> dict:
    if not path.exists():
        return {"initialized": False, "seen": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("seen"), list):
        raise ValueError("Checkpoint inválido: revisar archivo manualmente")
    return data


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)


def process_once(repo: str, path: Path, *, token: str | None = None,
                 fetcher=fetch_comments, emit=print) -> dict:
    state = load_state(path)
    comments = fetcher(repo, token)
    events = normalized_events(comments)
    known = set(state["seen"])
    first_run = not state.get("initialized", False)

    # Baseline: do not replay the entire historical thread.
    new_events = [] if first_run else [e for e in events if e["id"] not in known]
    for e in new_events:
        # Emit only metadata. Never evaluate untrusted comments as a command.
        emit(f"[DRY-RUN] evento nuevo: {e['from']} → {e['to']} | {e['url']} | id={e['id']}")
    keep = deque((e["id"] for e in events), maxlen=MAX_SEEN)
    keep.extend(x for x in state["seen"] if x not in set(keep))
    state = {
        "initialized": True,
        "seen": list(keep)[-MAX_SEEN:],
        "last_check_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "read_only_dry_run",
    }
    save_state(path, state)
    emit(f"[DRY-RUN] {'baseline' if first_run else 'verificación'}: {len(events)} eventos etiquetados; {len(new_events)} nuevos")
    return {"first_run": first_run, "new": new_events, "count": len(events)}


def run(args: argparse.Namespace) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo):
        raise ValueError("Formato de repositorio inválido: owner/name")
    if args.interval < 60:
        raise ValueError("Intervalo mínimo: 60 segundos")
    signal.signal(signal.SIGINT, stop_signal)
    signal.signal(signal.SIGTERM, stop_signal)
    state_path = Path(args.state_file)
    token = os.getenv("GITHUB_TOKEN")
    attempt = 0
    while not STOP:
        try:
            process_once(args.repo, state_path, token=token)
            attempt = 0
        except (urllib.error.URLError, TimeoutError, ValueError, OSError, json.JSONDecodeError) as exc:
            attempt += 1
            print(f"[ERROR] lectura fallida ({type(exc).__name__}); sin actualización de checkpoint", file=sys.stderr)
        if args.once:
            return
        delay = min(args.interval * max(1, 2 ** min(attempt, 4)), 900)
        deadline = time.monotonic() + delay
        while not STOP and time.monotonic() < deadline:
            time.sleep(min(1.0, deadline - time.monotonic()))


def main() -> None:
    parser = argparse.ArgumentParser(description="Coordinador GitHub de solo lectura, sin APIs pagas")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--interval", type=int, default=DEFAULT_INTERVAL)
    parser.add_argument("--state-file", default=".local/coordinator-state.json")
    parser.add_argument("--once", action="store_true", help="Una comprobación y salir")
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
