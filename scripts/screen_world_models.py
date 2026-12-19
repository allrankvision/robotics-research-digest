"""Reconcile arXiv Atom results with editorial decisions before rendering."""
import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__:
    from .realtime import SYSTEM_CATEGORIES, TERMS, TOPIC, realtime_signal
    from .review_pending import pending_queue, required_signals
else:
    from realtime import SYSTEM_CATEGORIES, TERMS, TOPIC, realtime_signal
    from review_pending import pending_queue, required_signals

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("CV", "LG", "RO", "AI", "GR")
WINDOWS = ("daily", "rolling")
CHANNEL = {"systems": "arxiv-real-time-control", "CV": "arxiv-world-models-cv", "LG": "arxiv-world-models-lg"}
BEIJING = timezone(timedelta(hours=8))

# Add these alternatives to the existing world-model/geometry query in both windows.
CONTROL_TERMS = (
    "humanoid", "humanoids", "embodied agent", "robot agent", "robot-use agent",
    "embodied framework", "agent harness", "agentic harness", "hierarchical control",
    "whole-body", "whole body", "motor expert", "motor experts", "motor skills",
    "robot-use agents", "robot self-improvement", "recursive self-improvement",
    "self-improving robot", "robotic harness",
    "world-model", "world action model", "world action models",
)


def control_query():
    """Return the additional Atom alternatives for the category/date query."""
    return " OR ".join(f'all:"{term}"' for term in dict.fromkeys(CONTROL_TERMS + TERMS))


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
    if (re.search(r"\bhumanoids?\b", text)
            and re.search(r"\b(autonom\w*|whole body|loco ?manipulation|task planning|general purpose)\b", text)):
        flags.append("humanoid")
    if (re.search(r"\b(embodied|robots?|robotic|humanoids?)\b", text)
            and re.search(r"\b(harness(?:es)?|\w+harness|agent(?:ic|s)? (?:architectures?|frameworks?|systems?)|"
                          r"(?:hierarchical|two level) (?:control|planning|framework)|skill orchestration|"
                          r"event driven planning)\b", text)):
        flags.append("harness")
    if re.search(r"\b(whole body (?:robot )?(?:control(?:lers?)?|motion|manipulation|skills?|polic\w*|tasks?)|motor experts?)\b", text):
        flags.append("motor")
    if (re.search(r"\bworld (?:action )?models?\b", text)
            and re.search(r"\b(planning|planners?|control(?:lers?)?|model predictive|action selection|"
                          r"action refinement|motion preview|policy rollouts?)\b", text)
            and re.search(r"\b(robot\w*|humanoids?|embodied|manipulation|locomotion|navigation|"
                          r"grasp\w*|motor experts?|autonomous driving|model predictive control|"
                          r"motor control|action planning|policy control)\b", text)):
        flags.append("world-control")
    if (re.search(r"\b(robot\w*|humanoids?|embodied)\b", text)
            and re.search(r"\b(rsi|self improv(?:e|es|ing|ement)|harness (?:pre training|consolidation))\b", text)):
        flags.append("robot-rsi")
    if realtime_signal(text):
        flags.append(TOPIC)
    return flags


def read_feed(paths, category):
    papers = {}
    total = None
    for path in paths:
        feed = ET.parse(path)
        query = feed.findtext("{*}title", "")
        expected = SYSTEM_CATEGORIES if category == "systems" else ("cs." + category,)
        if not all("cat:" + value in query for value in expected):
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
    # Historical runs have ten regular feeds. A systems supplement is a pair
    # of additional, fully paginated feeds, never a replacement for the ten.
    categories = CATEGORIES + (("systems",) if any(folder.glob("systems-*.xml")) else ())
    for cat in categories:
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
    categories = CATEGORIES
    if any(name.startswith("systems-") for name in ledger["scans"]):
        categories += ("systems",)
        if not all("systems-" + window in ledger["scans"] for window in WINDOWS):
            raise ValueError("Incomplete real-time systems scan pair")
    for cat in categories:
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
    parser.add_argument("--peer", type=Path, help="Also freeze unresolved leads from a reference checkout")
    args = parser.parse_args()
    ledger = collect(args.folder, args.day)
    target = ROOT / "screening" / (args.day + ".json")
    if args.day >= "2026-12-18":
        roots = [ROOT] + ([args.peer] if args.peer else [])
        required = set(pending_queue(args.day, roots)) | required_signals(ledger)
        if target.exists():
            required.update(json.loads(target.read_text(encoding="utf-8")).get("pending_ids", []))
        ledger["pending_ids"] = sorted(required)
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(ledger['review'])} papers require explicit decisions in {args.day}")
