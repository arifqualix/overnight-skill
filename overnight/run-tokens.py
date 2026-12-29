#!/usr/bin/env python3
"""Tokens a Claude Code run spent: the main session plus every subagent and workflow agent, in a time window.

Usage:
  python3 ~/.claude/skills/overnight/run-tokens.py --session <id> --from "2026-12-24 23:55" [--to "..."] [--session <id2>] [--json]

Times without a zone are local time. Each API response is counted once (transcripts repeat lines per message id).
"""
import argparse
import glob
import json
import os
from datetime import datetime, timezone

FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def to_utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt.astimezone(timezone.utc)


def session_files(session_id):
    root = os.path.expanduser("~/.claude/projects")
    main = glob.glob(os.path.join(root, "*", f"{session_id}.jsonl"))
    agents = []
    for d in glob.glob(os.path.join(root, "*", session_id)):
        agents += glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True)
    return main, agents


def tally(paths, start, end, seen):
    total = dict.fromkeys(FIELDS, 0)
    calls = 0
    for path in paths:
        latest = {}
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                msg = entry.get("message")
                if not isinstance(msg, dict) or not msg.get("usage") or not entry.get("timestamp"):
                    continue
                when = to_utc(entry["timestamp"])
                if when < start or (end and when > end):
                    continue
                latest[msg.get("id") or f"{path}:{len(latest)}"] = msg["usage"]
        for key, usage in latest.items():
            if key in seen:
                continue
            seen.add(key)
            calls += 1
            for field in FIELDS:
                total[field] += int(usage.get(field) or 0)
    return total, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", action="append", required=True)
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", dest="end")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    start, end = to_utc(a.start), (to_utc(a.end) if a.end else None)
    seen = set()
    mains, agents = [], []
    for sid in a.session:
        m, ag = session_files(sid)
        mains += m
        agents += ag
    main_t, main_calls = tally(mains, start, end, seen)
    agent_t, agent_calls = tally(agents, start, end, seen)
    both = {k: main_t[k] + agent_t[k] for k in FIELDS}
    result = {
        "window": {"from": start.isoformat(), "to": end.isoformat() if end else "now"},
        "files": {"main": len(mains), "agents": len(agents)},
        "main_session": dict(main_t, calls=main_calls),
        "agents": dict(agent_t, calls=agent_calls),
        "total": dict(both, calls=main_calls + agent_calls,
                      all_tokens=sum(both.values()),
                      fresh_tokens=both["input_tokens"] + both["cache_creation_input_tokens"] + both["output_tokens"]),
    }
    if a.json:
        print(json.dumps(result, indent=1))
        return
    t = result["total"]
    print(f"Window {result['window']['from']} to {result['window']['to']}; {t['calls']} API calls; "
          f"{result['files']['main']} session file(s), {result['files']['agents']} agent file(s)")
    for label, part in (("Main session", result["main_session"]), ("Agents", result["agents"]), ("Total", t)):
        print(f"{label:13} output {part['output_tokens']:>12,} | input {part['input_tokens']:>12,} | "
              f"cache write {part['cache_creation_input_tokens']:>12,} | cache read {part['cache_read_input_tokens']:>14,}")
    print(f"All tokens {t['all_tokens']:,} (fresh, without cache reads: {t['fresh_tokens']:,})")


if __name__ == "__main__":
    main()
