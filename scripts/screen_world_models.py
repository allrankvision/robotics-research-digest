"""Reconcile arXiv Atom results with editorial decisions before rendering."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("CV", "LG", "RO", "AI", "GR")
WINDOWS = ("daily", "rolling")
CHANNEL = {"CV": "arxiv-world-models-cv", "LG": "arxiv-world-models-lg"}
BEIJING = timezone(timedelta(hours=8))


def signals(text):
    text = re.sub(r"[^a-z0-9]+", " ", text.casefold())
    flags = []
    if re.search(r"\b(digital twins?|twin in the loop)\b", text):
        flags.append("twin")
    if re.search(r"\b(shared (?:world |object |scene )?states?|persistent (?:3d |spatial )?memory|persistentmem)\b", text):
        flags.append("state")
    if (re.search(r"\b(multi ?(?:agent|person|user|player)|cross agent)", text)
            and re.search(r"world (?:action )?model|world simulator|world generation|video generation", text)):
        flags.append("multi")
    return flags


def read_feed(paths, category):
    papers = {}
    total = None
    for path in paths:
        feed = ET.parse(path)
        query = feed.findtext("{*}title", "")
        if f"cat:cs.{category}" not in query:
            raise ValueError(f"{path}: wrong category for {category}")
        count = int(feed.findtext("{*}totalResults", "-1"))
        start = int(feed.findtext("{*}startIndex", "-1"))
        if start != len(papers) or count < 0 or total not in (None, count):
            raise ValueError(f"{path}: inconsistent pagination, expected offset {len(papers)}")
        total = count
        for entry in feed.findall("{*}entry"):
            raw = entry.findtext("{*}id", "")
            match = re.fullmatch(r"https?://arxiv.org/abs/(\d{4}\.\d{4,5})(?:v\d+)?", raw)
            if not match:
                raise ValueError(f"Invalid arXiv ID {raw}")
            key = "arxiv:" + match[1]
            title, abstract = (entry.findtext("{*}" + k, "").strip() for k in ("title", "summary"))
            if not title or not abstract or key in papers:
                raise ValueError(f"{path}: duplicate or incomplete record {key}")
            dt = datetime.fromisoformat(entry.findtext("{*}published", "").replace("Z", "+00:00"))
            papers[key] = (title, dt.astimezone(BEIJING).date().isoformat(), signals(title + " " + abstract))
    if total != len(papers):
        raise ValueError(f"Expected {total} hits, read {len(papers)} from {paths}")
    return papers


def collect(folder, day):
    scans, review = {}, {}
    for cat in CATEGORIES:
        for window in WINDOWS:
            name = cat + "-" + window
            paths = sorted(folder.glob(name + "-*.xml"))
            if not paths:
                raise ValueError(f"Missing {name} Atom pages")
            hits = read_feed(paths, cat)
            scans[name] = dict(total=len(hits), ids=sorted(hits),
                               flagged=sorted(k for k, (_, _, flags) in hits.items() if flags))
            for key, (title, published, flags) in hits.items():
                if flags:
                    row = review.setdefault(key, dict(title=title, published=published, signals=[]))
                    row["signals"] = sorted(set(row["signals"]) | set(flags))
    return dict(date=day, scans=scans, review=review)


def validate_screening(record, ledger):
    if ledger["date"] != record["date"]:
        raise ValueError("Wrong screening date")
    sources = {}
    flagged = set()
    for cat in CATEGORIES:
        for window in WINDOWS:
            scan = ledger["scans"][cat + "-" + window]
            if len(set(scan["ids"])) != scan["total"] or len(scan["ids"]) != scan["total"]:
                raise ValueError(f"Incomplete {cat} {window} results")
            if not set(scan["flagged"]).issubset(scan["ids"]):
                raise ValueError(f"Unmatched screening IDs in {cat} {window}")
            flagged.update(scan["flagged"])
            for key in scan["ids"]:
                sources.setdefault(key, set()).add(CHANNEL.get(cat, "arxiv"))
    if flagged != set(ledger["review"]):
        raise ValueError("Screening review list does not match flagged hits")
    decisions = {}
    for c in record["candidates"]:
        decisions.setdefault(c["work_id"], set()).update(c["channels"])
    missing = []
    for key, row in ledger["review"].items():
        if key not in sources or not row["signals"]:
            raise ValueError(f"Invalid screening entry {key}")
        c = decisions.get(key)
        if not c or not sources[key].issubset(c):
            missing.append(key)
    if missing:
        raise ValueError("Missing decision or source channel for " + ", ".join(sorted(missing)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=lambda s: datetime.strptime(s, "%Y-%m-%d").date().isoformat())
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    ledger = collect(args.folder, args.day)
    target = ROOT / "screening" / (args.day + ".json")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(ledger['review'])} papers require explicit decisions in {args.day}")
