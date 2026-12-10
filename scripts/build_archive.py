"""Build the standalone robotics digest archive from dated HTML reports."""

from datetime import date
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Robotics Research Digest</title>
  <style>
    :root {
      color-scheme: light;
      --paper: #faf8f2;
      --ink: #1c2522;
      --muted: #4d5c54;
      --accent: #18634d;
      --rule: #c6d1c7;
      --panel: #eaf1ea;
      font: 100%/1.6 "Instrument Sans", system-ui, sans-serif;
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: var(--paper); color: var(--ink); }
    .page { width: min(72rem, 100%); margin: auto; padding: 3rem clamp(1.25rem, 5vw, 4rem); }
    h1, h2 { font-family: "Instrument Serif", Georgia, serif; font-weight: 400; line-height: 1.15; }
    h1 { margin: 0; font-size: clamp(2.6rem, 7vw, 4.6rem); }
    h2 { margin: 0; font-size: clamp(1.5rem, 4vw, 2rem); }
    p { margin: .55em 0; }
    .order, .meta { color: var(--muted); font-size: .9rem; }
    .order { margin-bottom: 1.6rem; }
    details { border-top: 1px solid var(--rule); }
    details:last-child { border-bottom: 1px solid var(--rule); }
    summary { cursor: pointer; padding: .85rem .35rem; font-size: 1.15rem; font-weight: 700; }
    summary::marker { color: var(--accent); }
    summary:hover { background: var(--panel); }
    .count { color: var(--muted); font-size: .9rem; font-weight: 500; margin-left: .5rem; }
    .digest { padding: .15rem .35rem 1.75rem; }
    .summary { max-width: 72ch; font-size: 1.1rem; }
    .layout { display: grid; grid-template-columns: minmax(10rem, 1fr) minmax(0, 3fr); gap: 2rem; align-items: start; }
    nav { margin: 1rem 0; padding: 1rem; background: var(--panel); font-size: .9rem; }
    nav h2 { font: 700 .95rem/1.4 system-ui, sans-serif; }
    nav ol { margin: .5rem 0; padding-left: 1.25rem; }
    nav li + li { margin-top: .3rem; }
    article { border-bottom: 1px solid var(--rule); padding: 1.25rem 0; scroll-margin-top: 1rem; }
    article:first-child { padding-top: 1rem; }
    footer { padding-top: 1.25rem; }
    img { max-width: 100%; height: auto; }
    a { color: var(--accent); text-underline-offset: .18em; overflow-wrap: anywhere; }
    :is(a, summary):focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .links { display: flex; flex-wrap: wrap; gap: .25rem 1rem; padding: 0; margin: .7rem 0 0; list-style: none; font-size: .9rem; }
    @media (max-width: 700px) {
      .page { padding-top: 1.75rem; }
      .layout { display: block; }
    }
  </style>
</head>
<body>
  <main class="page">
    <h1>Robotics Research Digest</h1>
    <p><a href="../index.html">Latest editions and reading guides</a></p>
    <p class="order">Newest first · All dates in Beijing time</p>
{digests}
  </main>
</body>
</html>
"""


def section(html, tag, path, *, required=True):
    match = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", html, re.DOTALL)
    if match:
        return match.group()
    if required:
        raise ValueError(f"{path.name} is missing its <{tag}> section")
    return ""


def render_digest(path, *, expanded):
    day = date.fromisoformat(path.stem)
    html = path.read_text(encoding="utf-8")
    header = section(html, "header", path)
    navigation = section(html, "nav", path, required=False)
    entries = section(html, "main", path)
    # The archive supplies a title and a date for each report.
    header = re.sub(r'<p class="issue">.*?</p>|<h1\b[^>]*>.*?</h1>', "", header, flags=re.DOTALL)
    entries = re.sub(r"^<main\b[^>]*>|</main>$", "", entries)
    count = len(re.findall(r"<article\b", entries))
    label = "finding" if count == 1 else "findings"
    option = " open" if expanded else ""
    content = f'{header}\n{entries}'
    if navigation:
        content = f'{header}\n<div class="layout">{navigation}<div>{entries}</div></div>'
    # Keep repeated article names and table-of-contents links unique across dates.
    content = re.sub(r'''(\b(?:id|aria-labelledby)=["']|\bhref=["']#)''', rf"\g<1>{day}-", content)
    display_date = f"{day:%B} {day.day}, {day.year}"
    return f"""    <details{option}>
      <summary><time datetime="{day}">{display_date}</time><span class="count">{count} {label}</span></summary>
      <div class="digest">{content}</div>
    </details>"""


def build_archive(directory):
    reports = sorted(
        (path for path in directory.glob("*.html") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", path.stem)),
        reverse=True,
    )
    if not reports:
        raise ValueError(f"No dated HTML reports in {directory}")
    digests = "\n".join(render_digest(path, expanded=(index == 0)) for index, path in enumerate(reports))
    output = directory / "index.html"
    # Replace the live archive only once the new page is complete.
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as temporary:
        temporary.write(PAGE.replace("{digests}", digests))
    Path(temporary.name).replace(output)
    return output


if __name__ == "__main__":
    print(build_archive(Path(__file__).resolve().parents[1] / "reports"))
