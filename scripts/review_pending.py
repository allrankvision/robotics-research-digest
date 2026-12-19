"""Collect unresolved works before writing an issue and check their dispositions."""
import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from .daily_review import ROOT, canonical, read
else:
    from daily_review import ROOT, canonical, read

PENDING = "pending_verification"


def pending_queue(day, roots):
    """Merge by date across archives. Only a recorded check can close an old lead."""
    logs = {}
    for root in roots:
        folder = root / "discovery"
        if not folder.is_dir():
            raise ValueError(f"Missing discovery records in {root}")
        for path in folder.glob("????-??-??.json"):
            if path.stem <= day:
                logs.setdefault(path.stem, []).append(path)
    queue = {}
    for stamp, paths in sorted(logs.items()):
        records = [read(path) for path in paths]
        # A pending copy in either archive wins a same-day disagreement.
        opened, closed = set(), set()
        for record in records:
            if stamp == day:
                opened.update(record.get("review", {}).get("pending_ids", []))
            for row in record["candidates"]:
                work = canonical(row["work_id"])
                if row["decision"] == PENDING:
                    opened.add(work)
                elif row.get("verification", {}).get("checked_on") == stamp:
                    closed.add(work)
        if stamp < day:
            for work in closed - opened:
                queue.pop(work, None)
        for record in records:
            for row in record["candidates"]:
                work = canonical(row["work_id"])
                if work in opened or work in queue:
                    entry = queue.setdefault(work, {"first_seen": stamp, "channels": []})
                    entry.update(title=row["title"], primary_url=row["primary_url"])
                    entry["channels"] = sorted(set(entry["channels"]).union(row["channels"]))
    return queue


def required_signals(ledger):
    return {key for key, row in ledger["review"].items() if {"robot-rsi", "real-time-control"}.intersection(row["signals"])}


def validate_pending(record, ledger, roots):
    day = record["date"]
    frozen = record["review"]["pending_ids"]
    required = set(pending_queue(day, roots)) | required_signals(ledger)
    # A peer-only lead must survive even in builds without access to that peer.
    required.update(ledger["pending_ids"])
    rows = {}
    for row in record["candidates"]:
        key = canonical(row["work_id"])
        if row["decision"] == PENDING:
            required.add(key)
        rows.setdefault(key, []).append(row)
    if not isinstance(frozen, list):
        raise ValueError("Expected a list of pending review IDs")
    if len(frozen) != len(set(frozen)) or required.difference(frozen):
        raise ValueError(f"Missing or duplicate review IDs {sorted(required.difference(frozen))}")
    for key in frozen:
        if canonical(key) != key or len(rows.get(key, [])) != 1:
            raise ValueError(f"Expected one decision for {key}")
        row = rows[key][0]
        check = row.get("verification", {})
        url = urlsplit(check.get("source", ""))
        if (check.get("checked_on") != day or url.scheme != "https" or not url.hostname
                or not check.get("evidence", "").strip()
                or check.get("level") not in {"abstract", "full_text", "archive", "release", "unresolved"}):
            raise ValueError(f"Missing current verification for {key}")
        if key.startswith("arxiv:") and canonical(check["source"]) != key:
            raise ValueError(f"Verification refers to another paper for {key}")
        if row["decision"] == PENDING:
            if not check.get("blocker", "").strip():
                raise ValueError(f"Explain the remaining blocker for {key}")
        elif check["level"] == "unresolved":
            raise ValueError(f"Unresolved source needs a follow-up for {key}")
        if (row["decision"] == "selected" or "rating" in row) and check["level"] not in {"full_text", "release"}:
            raise ValueError(f"Verify the primary results before promoting {key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=lambda s: date.fromisoformat(s).isoformat())
    parser.add_argument("--peer", type=Path)
    args = parser.parse_args()
    roots = [ROOT] + ([args.peer] if args.peer else [])
    queue = pending_queue(args.day, roots)
    for root in roots:
        path = root / "screening" / (args.day + ".json")
        if path.exists():
            ledger = read(path)
            for key in set(ledger.get("pending_ids", [])) | required_signals(ledger):
                if key not in queue:
                    queue[key] = {"title": ledger["review"].get(key, {}).get("title", key)}
                    if key.startswith("arxiv:"):
                        queue[key]["primary_url"] = "https://arxiv.org/abs/" + key[6:]
    print(json.dumps(queue, ensure_ascii=False, indent=2, sort_keys=True))
