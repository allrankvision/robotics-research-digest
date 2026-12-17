"""Collect official research links for editorial review. No automatic attribution or ranking."""
import argparse
import json
import re
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urldefrag
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TOPICS = re.compile(r'robot|humanoid|simulat|embodied|grasp|locomot|manipulat|world.model|tactile|navigation|arxiv\.org/abs/|github\.com/|机器人|具身|仿真|世界模型|触觉|导航|灵巧', re.I)


def registry():
    return json.loads((ROOT / "labs.json").read_text(encoding="utf-8"))


def matching_labs(organizations, labs):
    """Match a verified organization to a watch group, never infer an author's lab."""
    names = [name.casefold() for org in organizations for name in org.values()]
    return sorted(key for key, (label, _, *aliases) in labs.items()
                  if any(re.search(r'(?<![a-z0-9])' + re.escape(term.casefold()) + r'(?![a-z0-9])', name)
                         for name in names for term in [label, *aliases]))


class Links(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base, self.links, self.href = base, {}, None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data):
        if self.href:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            url = urldefrag(urljoin(self.base, self.href)).url
            title = " ".join(" ".join(self.parts).split())
            if url.startswith("https://") and url != self.base and TOPICS.search(title + " " + url):
                self.links[url] = title[:240]
            self.href = None


def collect(output):
    result = {}
    for key, (name, url, *_) in registry().items():
        row = result[key] = dict(name=name, url=url)
        try:
            with urlopen(Request(url, headers={"User-Agent": "RoboticsResearchDigest/1.0"}), timeout=12) as res:
                parser = Links(res.geturl())
                raw = res.read(3_000_001)
                parser.feed(raw[:3_000_000].decode(res.headers.get_content_charset() or "utf-8", "replace"))
                row.update(status="partial" if len(raw) > 3_000_000 or not parser.links else "retrieved",
                           links=parser.links)
        except (OSError, ValueError, LookupError) as exc:
            row.update(status="unavailable", error=str(exc))
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(key, row["status"], len(row.get("links", {})), flush=True)
        time.sleep(1.5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Temporary JSON file outside the published directory")
    collect(parser.parse_args().output)
