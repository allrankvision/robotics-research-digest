"""Reconcile edition shortlists, retaining source IDs and warning about previous coverage."""
import argparse
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = {"evidence": 10, "contribution": 6, "relevance": 4}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(key):
    return re.sub(r"^(?:arxiv:|https?://arxiv.org/(?:abs|pdf|html)/)(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?(?:#.*)?$",
                  r"arxiv:\1", key.strip().casefold())


def title_key(title):
    value = title["en"] if isinstance(title, dict) else title
    text = re.sub(r"[\W_]", "", unicodedata.normalize("NFKC", value).casefold())
    return text if len(text) >= 16 else ""


def reconcile(day, roots):
    pool, archive, titles = {}, {}, {}
    for origin, root in roots.items():
        if not (root / "editions").is_dir():
            raise ValueError(f"Missing editions in {root}")
        for path in sorted((root / "editions").glob("*.json")) + sorted((root / "guides").glob("*.json")):
            daily = path.parent.name == "editions"
            if daily and path.stem > day:
                continue
            log = root / "discovery" / path.name
            work = {c["id"]: c["work_id"] for c in read(log)["candidates"]} if daily and log.exists() else {}
            collection = read(path)
            # A companion guide belongs to the same review as its daily issue.
            if not daily and collection.get("supplement_to", "") >= day:
                continue
            for item in collection["items"]:
                key = canonical(work.get(item["id"], item["id"]))
                title = title_key(item["title"])
                if daily and path.stem == day:
                    row = pool.setdefault(key, dict(title=item["title"]["en"], origins={}))
                    row["origins"][origin] = item["id"]
                else:
                    archive[key] = path.stem
                    if title:
                        titles[title] = path.stem
        for path in (root / "reports").glob("????-??-??.html"):
            if path.stem < day:
                for number in re.findall(r'arxiv.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})', path.read_text()):
                    archive.setdefault("arxiv:" + number, path.stem)
    seen = {}
    for key, row in pool.items():
        title = title_key(row["title"])
        row["previous"] = archive.get(key) or titles.get(title)
        if title:
            if title in seen:
                row["possible_duplicate"] = seen[title]
            seen[title] = key
    return pool


def validate_review(record, edition, previous=None):
    """Check both the rejected and the accepted entries before replacing the reader."""
    review = record["review"]
    labs = review["labs"]
    if previous is not None:
        configured = read(ROOT / "labs.json")
        if {key: row["url"] for key, row in labs.items()} != {k: row[1] for k, row in configured.items()}:
            raise ValueError("Missing or changed lab source in latest review")
    channel = next((c for c in record["coverage"] if c["id"] == "lab-watch"), None)
    if not labs or not channel or {v["url"] for v in labs.values()} != set(channel["urls"]):
        raise ValueError("Incomplete lab coverage")
    for row in labs.values():
        if row["status"] not in {"retrieved", "partial", "unavailable"}:
            raise ValueError("Unknown lab status")
    pool = review["shortlists"]
    origins = {}
    for name, ids in pool.items():
        for key in ids:
            origins.setdefault(key, set()).add(name)
    rated = {c["id"]: c for c in record["candidates"] if "rating" in c}
    if set(origins) != set(rated):
        raise ValueError("Every shortlisted work needs a rating and decision")
    works, titles = set(), set()
    cards = {i["id"]: i for i in edition["items"]}
    for key, c in rated.items():
        work, title = canonical(c["work_id"]), title_key(c["title"])
        if work in works or (title and title in titles):
            raise ValueError(f"Duplicate shortlisted work {key}")
        if previous is not None:
            previous_day = previous.get(work, {}).get("previous")
            if previous_day and c.get("previous_issue") != previous_day:
                raise ValueError(f"Review previous coverage of {key} on {previous_day}")
        works.add(work)
        titles.add(title)
        if not set(c["lab_matches"]) <= labs.keys() or set(c["origins"]) != origins[key]:
            raise ValueError(f"Unknown lab or mismatched shortlist {key}")
        if (key in cards) != (c["decision"] == "selected"):
            raise ValueError(f"Card disagrees with decision {key}")
        rating = c["rating"]
        if any(type(rating[k]) is not int or not 0 <= rating[k] <= 5 for k in WEIGHTS):
            raise ValueError(f"Invalid rating {key}")
        if rating["total"] != sum(rating[k] * w for k, w in WEIGHTS.items()):
            raise ValueError(f"Wrong weighted score {key}")
        if c["decision"] not in {"selected", "lower_priority"}:
            raise ValueError(f"Missing ranking decision {key}")
    ranking = sorted(rated, key=lambda k: (-rated[k]["rating"]["total"],
                                           -date.fromisoformat(rated[k]["published"]).toordinal(), k))
    limit = 15 if record["date"] >= "2027-01-01" else 20
    if set(cards) != set(ranking[:limit]):
        raise ValueError(f"Published items differ from the top {limit}")
    for key, item in cards.items():
        c = rated[key]
        card_rating = {"total": c["rating"]["total"], **item["rating"]}
        if card_rating != c["rating"] or item["published"] != c["published"]:
            raise ValueError(f"Card disagrees with review {key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=lambda s: date.fromisoformat(s).isoformat())
    parser.add_argument("--peer", type=Path)
    args = parser.parse_args()
    roots = {"local": ROOT}
    if args.peer:
        roots["github"] = args.peer
    result = reconcile(args.day, roots)
    print(json.dumps(result, ensure_ascii=False, indent=2))
