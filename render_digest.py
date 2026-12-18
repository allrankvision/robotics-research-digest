"""Validate editions and reading guides and render the self-contained research digest."""
import argparse
import base64
import json
import math
import re
import tempfile
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree

from scripts.daily_review import WEIGHTS as RATING_WEIGHTS, canonical, reconcile, validate_review
from scripts.screen_world_models import validate_screening
from scripts.review_pending import validate_pending

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "index.html"
CARD_FIELDS = ("problem", "method", "outcome", "caveat")


def bilingual(value):
    if not all(isinstance(value[key], str) and value[key].strip() for key in ("en", "zh")):
        raise ValueError("Expected nonempty English and Chinese text")


def card_review_notes(item):
    """Flag likely omissions for editorial review without rejecting concise evidence."""
    for lang, short in (("zh", 40), ("en", 100)):
        seen = {item["summary"][lang].strip(): "summary"}
        for key in CARD_FIELDS:
            value = item[key][lang].strip()
            # A decimal point inside a measurement or model name is not a sentence end.
            endings = re.findall(r"[。！？]+|[.!?]+(?=\s|$)", value)
            if value in seen:
                yield f"{key}.{lang} repeats {seen[value]}"
            elif len(endings) < 2 or len(value) < short:
                yield f"{key}.{lang} looks brief"
            if key == "outcome" and not any(c.isdigit() for c in value):
                yield f"{key}.{lang} has no numeric result"
            seen[value] = key


def https_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username:
        raise ValueError("Expected an HTTPS source link")


def validate_topics(tags, topics):
    if not isinstance(tags, list) or any(not isinstance(tag, str) or tag not in topics for tag in tags):
        raise ValueError("Expected a list of registered topic IDs")
    if len(set(tags)) != len(tags):
        raise ValueError("Duplicate topic ID")


ORIGINAL_MEDIA = {"image", "hosted_image", "demo"}


def validate_visual(visual, source_count):
    bilingual(visual["title"])
    bilingual(visual["caption"])
    source = visual["source"]
    if type(source) is not int or not 0 <= source < source_count:
        raise ValueError("Visual requires a valid source index")
    kind = visual["kind"]
    if kind in {"hosted_image", "demo"}:
        https_url(visual["preview_url"])
        bilingual(visual["alt"])
        bilingual(visual["credit"])
        return
    if kind == "reference":
        return
    if kind == "flow":
        if len(visual["steps"]) < 2:
            raise ValueError("A flow diagram requires at least two steps")
        for step in visual["steps"]:
            bilingual(step)
        return
    if kind == "panels":
        if not visual["panels"]:
            raise ValueError("A setup diagram requires at least one panel")
        for panel in visual["panels"]:
            bilingual(panel["label"])
            bilingual(panel["detail"])
        return
    if kind in {"image", "illustration"}:
        bilingual(visual["alt"])
        bilingual(visual["credit"])
        license_link = visual.get("license")
        if license_link:
            license_url = urlsplit(license_link)
            if license_url.scheme != "https" or not license_url.hostname or license_url.username:
                raise ValueError("Original figure requires an HTTPS license link")
        elif kind == "image" and visual.get("user_supplied") is not True:
            raise ValueError("Original figure requires an HTTPS license link")
        asset = Path(visual["asset"])
        if asset.name != str(asset) or asset.suffix not in {".gif", ".png", ".svg", ".webp"}:
            raise ValueError("Original figure requires a GIF, PNG, SVG or WebP filename in figures/")
        try:
            content = (ROOT / "figures" / asset).read_bytes()
        except OSError as error:
            raise ValueError(f"Cannot read figure asset {asset}") from error
        if asset.suffix == ".png":
            if not content.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Figure asset {asset} is not a PNG")
            media_type = "image/png"
        elif asset.suffix == ".webp":
            if content[:4] != b"RIFF" or content[8:12] != b"WEBP":
                raise ValueError(f"Figure asset {asset} is not a WebP")
            media_type = "image/webp"
        elif asset.suffix == ".gif":
            if not content.startswith((b"GIF87a", b"GIF89a")):
                raise ValueError(f"Figure asset {asset} is not a GIF")
            media_type = "image/gif"
        else:
            if ElementTree.fromstring(content).tag != "{http://www.w3.org/2000/svg}svg":
                raise ValueError(f"Figure asset {asset} is not an SVG")
            media_type = "image/svg+xml"
        visual["image_data"] = f"data:{media_type};base64," + base64.b64encode(content).decode("ascii")
        return
    if kind == "table":
        bilingual(visual["row_heading"])
        columns = visual["columns"]
        if not columns or not visual["rows"]:
            raise ValueError("Table requires columns and data")
        for column in columns:
            bilingual(column)
        for row in visual["rows"]:
            bilingual(row["label"])
            if len(row["values"]) != len(columns):
                raise ValueError("Table row does not match its columns")
            if not all(isinstance(value, str) for value in row["values"]):
                raise ValueError("Table cells must preserve the published display values as text")
        return
    if kind not in {"bars", "matrix"}:
        raise ValueError("Unknown visual type")
    maximum = visual["max"]
    if not math.isfinite(maximum) or maximum <= 0 or not visual["rows"]:
        raise ValueError("Numeric chart requires a positive scale and data")
    if not isinstance(visual["unit"], str):
        raise ValueError("Numeric chart requires a unit label")
    if kind == "matrix":
        bilingual(visual["row_heading"])
        if not visual["columns"]:
            raise ValueError("Results matrix requires column labels")
        for column in visual["columns"]:
            bilingual(column)
    for row in visual["rows"]:
        bilingual(row["label"])
        values = [row["value"]] if kind == "bars" else row["values"]
        if kind == "matrix" and len(values) != len(visual["columns"]):
            raise ValueError("Matrix row does not match its columns")
        if not all(type(value) in (int, float) and 0 <= value <= maximum for value in values):
            raise ValueError("Chart value is outside its scale")


def validate_edition(edition, day, topics):
    start = date.fromisoformat(edition["window_start"])
    if edition["date"] != day.isoformat() or start > day:
        raise ValueError("Invalid edition date or coverage window")
    validate_collection(edition, topics, window=(start, day))


def validate_collection(collection, topics, window=None):
    bilingual(collection["intro"])
    ids = set()
    for item in collection["items"]:
        if item["id"] in ids or not item["id"].strip():
            raise ValueError("Duplicate or empty item ID")
        ids.add(item["id"])
        if item["type"] not in {"paper", "github", "blog"}:
            raise ValueError("Unknown item type")
        published = date.fromisoformat(item["published"])
        backfill = item.get("backfill")
        if backfill is not None and backfill not in ("reader", "discovery"):
            raise ValueError("Expected a reader or discovery backfill")
        if window is not None and (published > window[1] or (published < window[0] and backfill is None)):
            raise ValueError("Publication is outside the edition window")
        for key in ("title", "summary", *CARD_FIELDS):
            bilingual(item[key])
        validate_topics(item.get("topics", []), topics)
        for detail in item.get("method_details", []):
            bilingual(detail["label"])
            bilingual(detail["detail"])
        if window is not None:
            rating = item["rating"]
            for key in RATING_WEIGHTS:
                if type(rating[key]) is not int or not 0 <= rating[key] <= 5:
                    raise ValueError(f"{key} rating must be an integer from 0 to 5")
            bilingual(rating["rationale"])
            rating["total"] = sum(rating[key] * weight for key, weight in RATING_WEIGHTS.items())
        if not item["sources"]:
            raise ValueError("Every item requires a source")
        for source in item["sources"]:
            https_url(source["url"])
            bilingual(source["label"])
        if "affiliations" in item:
            affiliations = item["affiliations"]
            source = affiliations["source"]
            if type(source) is not int or not 0 <= source < len(item["sources"]):
                raise ValueError("Author affiliations need a valid source index")
            organizations = affiliations["organizations"]
            if not isinstance(organizations, list):
                raise ValueError("Author organizations must be a list")
            for organization in organizations:
                bilingual(organization)
        visuals = item.get("visuals", [])
        if "visuals" not in item and item.get("visual") is not None:
            visuals = [item["visual"]]
        if not isinstance(visuals, list):
            raise ValueError("Expected a list of visuals")
        for visual in visuals:
            validate_visual(visual, len(item["sources"]))
        media_count = sum(v["kind"] in ORIGINAL_MEDIA for v in visuals)
        if not 1 <= media_count <= 4 or visuals[0]["kind"] not in ORIGINAL_MEDIA:
            raise ValueError(f"{item['id']} needs one to four original figures or demos, starting with the lead")
        if any(v["kind"] not in ORIGINAL_MEDIA | {"table", "reference"} for v in visuals):
            raise ValueError(f"{item['id']} contains an editorial substitute for original media")
        item["visuals"] = visuals

    for highlight in collection.get("briefing", []):
        bilingual(highlight["title"])
        bilingual(highlight["summary"])
        if not highlight["links"]:
            raise ValueError("Briefing points must link to items in the edition")
        for reference in highlight["links"]:
            bilingual(reference["label"])
            if reference["id"] not in ids:
                raise ValueError(f"Briefing references an absent item: {reference['id']}")


def validate_discovery(record, day, topics, edition):
    if record["date"] != day.isoformat() or record["mode"] not in {"recorded", "reconstructed"}:
        raise ValueError("Invalid discovery date or recording mode")
    bilingual(record["note"])
    channels = set()
    for channel in record["coverage"]:
        key = channel["id"]
        if not key or key in channels:
            raise ValueError("Duplicate or empty coverage ID")
        channels.add(key)
        if channel["status"] not in {"checked", "partial", "unavailable", "not_checked", "unknown"}:
            raise ValueError(f"Unknown coverage status for {key}")
        if channel.get("window_start") and date.fromisoformat(channel["window_start"]) > day:
            raise ValueError(f"Source coverage starts after the discovery date: {key}")
        for url in channel["urls"]:
            https_url(url)
        bilingual(channel["note"])
    if not channels:
        raise ValueError("Discovery records require source coverage")

    decisions = {
        "selected", "out_of_scope", "already_covered", "insufficient_evidence",
        "lower_priority", "pending_verification",
    }
    ids = set()
    selected = {}
    for candidate in record["candidates"]:
        key = candidate["id"]
        if not key or key in ids:
            raise ValueError("Duplicate or empty candidate ID")
        ids.add(key)
        if not candidate["work_id"] or not candidate["title"].strip():
            raise ValueError(f"Candidate requires a work ID and title: {key}")
        if candidate["published"] is not None and date.fromisoformat(candidate["published"]) > day:
            raise ValueError(f"Candidate has a future publication date: {key}")
        https_url(candidate["primary_url"])
        if not candidate["channels"] or not set(candidate["channels"]) <= channels:
            raise ValueError(f"Candidate refers to a missing coverage entry: {key}")
        validate_topics(candidate["topics"], topics)
        bilingual(candidate["reason"])
        if candidate["decision"] not in decisions:
            raise ValueError(f"Unknown selection decision for {key}")
        if candidate["decision"] == "selected":
            selected[key] = set(candidate["topics"])

    published = {item["id"]: set(item.get("topics", [])) for item in edition["items"]} if edition else {}
    if selected != published:
        raise ValueError("Selected candidates and topics must match the published edition")


def archive_search_entries(directory):
    """Index readable text from the original dated reports and Markdown companions."""
    def plain_html(text):
        return " ".join(unescape(re.sub(r"<[^>]*>", " ", text)).split())

    entries = []
    for path in sorted(directory.glob("????-??-??.html"), reverse=True):
        try:
            day = date.fromisoformat(path.stem).isoformat()
        except ValueError:
            continue
        markdown = path.with_suffix(".md")
        translations = {}
        if markdown.is_file():
            for block in re.split(r"^## +", markdown.read_text(encoding="utf-8"), flags=re.MULTILINE)[1:]:
                title = re.search(r"^\*([^*\n]+)\*", block, re.MULTILINE)
                if title:
                    translations[" ".join(title[1].split()).casefold()] = block
        report = path.read_text(encoding="utf-8")
        for entry in re.finditer(r"""<article\b[^>]*\bid=["']([^"']+)["'][^>]*>(.*?)</article>""", report, re.DOTALL):
            anchor, body = entry.groups()
            title = re.search(r"<cite\b[^>]*>(.*?)</cite>", body, re.DOTALL)
            if not title:
                title = re.search(r"<h2\b[^>]*>(.*?)</h2>", body, re.DOTALL)
            if title:
                heading = plain_html(title[1])
                entries.append({
                    "issue": day,
                    "id": unescape(anchor),
                    "path": f"reports/{path.name}",
                    "title": heading,
                    "text": [plain_html(body), translations.get(heading.casefold(), "")],
                })
    return entries


def main(expected_latest=None, *, linked_figures=False):
    topics = json.loads((ROOT / "topics.json").read_text(encoding="utf-8"))
    for label in topics.values():
        bilingual(label)
    editions = []
    for path in sorted((ROOT / "editions").glob("*.json"), reverse=True):
        try:
            edition = json.loads(path.read_text(encoding="utf-8"))
            validate_edition(edition, date.fromisoformat(path.stem), topics)
        except (ValueError, KeyError, TypeError, ElementTree.ParseError) as error:
            raise SystemExit(f"{path.name}: {error}") from error
        editions.append(edition)
    if not editions:
        raise SystemExit("No editions found")
    if expected_latest is not None and editions[0]["date"] != expected_latest.isoformat():
        raise SystemExit(f"Expected latest edition {expected_latest}, found {editions[0]['date']}")
    guides = []
    for path in sorted((ROOT / "guides").glob("*.json")):
        try:
            guide = json.loads(path.read_text(encoding="utf-8"))
            bilingual(guide["title"])
            validate_collection(guide, topics)
        except (ValueError, KeyError, TypeError, ElementTree.ParseError) as error:
            raise SystemExit(f"guides/{path.name}: {error}") from error
        guide["id"] = path.stem
        guides.append(guide)
    editions_by_date = {edition["date"]: edition for edition in editions}
    recorded_dates = set()
    candidates = []
    supplements = {(g["supplement_to"], item["id"]) for g in guides
                   if "supplement_to" in g for item in g["items"]}
    for path in sorted((ROOT / "discovery").glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
            validate_discovery(record, date.fromisoformat(path.stem), topics, editions_by_date.get(path.stem))
            if path.stem >= "2026-12-13" and path.stem in editions_by_date:
                ledger = ROOT / "screening" / path.name
                if not ledger.is_file():
                    raise ValueError(f"Missing screening/{path.name}. Run scripts/screen_world_models.py first")
                screening = json.loads(ledger.read_text(encoding="utf-8"))
                validate_screening(record, screening)
                if path.stem >= "2026-12-18":
                    validate_pending(record, screening, [ROOT])
                if path.stem >= "2026-12-17":
                    latest = path.stem == editions[0]["date"]
                    previous = reconcile(path.stem, {"current": ROOT}) if latest else None
                    validate_review(record, editions_by_date[path.stem], previous)
        except (ValueError, KeyError, TypeError) as error:
            raise SystemExit(f"discovery/{path.name}: {error}") from error
        recorded_dates.add(path.stem)
        # Keep historical logs intact, but retire stale pending results from search.
        reviewed = set(record.get("review", {}).get("pending_ids", []))
        candidates = [c for c in candidates if c["decision"] != "pending_verification"
                      or canonical(c["work_id"]) not in reviewed]
        candidates.extend(
            {**candidate, "issue": record["date"]}
            for candidate in record["candidates"] if candidate["decision"] != "selected"
            and (record["date"], candidate["id"]) not in supplements
        )
    for edition in editions:
        if edition["date"] not in recorded_dates and ("briefing" in edition or edition["date"] >= "2026-12-13"):
            raise SystemExit(f"Missing discovery record for edition {edition['date']}")
    for edition in editions:
        edition["items"].sort(key=lambda item: (
            -item["rating"]["total"],
            -date.fromisoformat(item["published"]).toordinal(),
            item["id"],
        ))
    if linked_figures:
        # Keep validation identical to offline builds, then link the checked assets.
        for collection in editions + guides:
            for item in collection["items"]:
                for visual in item.get("visuals", []):
                    if visual["kind"] == "image":
                        visual["image_data"] = "figures/" + quote(visual["asset"])
    template = (ROOT / "digest.html.template").read_text(encoding="utf-8")
    html = template
    archive = archive_search_entries(ROOT / "reports")
    payloads = (
        ("{{TOPICS}}", topics),
        ("{{EDITIONS}}", editions),
        ("{{GUIDES}}", guides),
        ("{{CANDIDATES}}", sorted(candidates, key=lambda candidate: candidate["issue"], reverse=True)),
        ("{{ARCHIVE}}", archive),
    )
    for placeholder, data in payloads:
        if template.count(placeholder) != 1:
            raise SystemExit(f"Template must contain one {placeholder} placeholder")
        payload = json.dumps(data, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
        html = html.replace(placeholder, payload, 1)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ROOT, delete=False) as file:
        try:
            file.write(html)
            file.close()
            Path(file.name).replace(OUTPUT)
        finally:
            Path(file.name).unlink(missing_ok=True)
    print(f"Rendered {len(editions)} edition(s). Latest: {editions[0]['date']}")
    for collection in [editions[0]] + [g for g in guides if g.get("supplement_to") == editions[0]["date"]]:
        for item in collection["items"]:
            notes = list(card_review_notes(item))
            if notes:
                print(f"Review card text {item['id']}: {', '.join(notes)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect-latest", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="require this edition to be the default before replacing the reader")
    parser.add_argument("--linked-figures", action="store_true",
                        help="link bundled images in figures/ for a smaller Pages build")
    args = parser.parse_args()
    main(args.expect_latest, linked_figures=args.linked_figures)
