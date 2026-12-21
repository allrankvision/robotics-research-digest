"""Build the standalone robotics digest archive from dated HTML reports."""

from datetime import date
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


LANGUAGE_CSS = """
    [data-copy="zh"] { display: none; }
    body:has(#language-zh:checked) [data-copy="en"] { display: none; }
    body:has(#language-zh:checked) [data-copy="zh"] { display: revert; }
    .language-control { display: flex; flex-wrap: wrap; gap: .4rem; border: 0; padding: 0; margin: 0 0 1rem; }
    .language-control legend { padding: 0; margin-bottom: .3rem; color: var(--muted); font-size: .8rem; }
    .language-control input { position: absolute; inline-size: 1px; block-size: 1px; opacity: 0; }
    .language-control label { padding: .25rem .75rem; border: 1px solid var(--rule); border-radius: .25rem; cursor: pointer; font-size: .9rem; }
    .language-control input:checked + label { background: var(--accent); color: #fff; border-color: var(--accent); }
    .language-control input:focus-visible + label { outline: 2px solid var(--accent); outline-offset: 3px; }
"""

LANGUAGE_CONTROL = """<fieldset class="language-control">
  <legend><span data-copy="en" lang="en">Language</span><span data-copy="zh" lang="zh-Hans">语言</span></legend>
  <input type="radio" id="language-en" name="language" value="en" checked>
  <label for="language-en" lang="en">English</label>
  <input type="radio" id="language-zh" name="language" value="zh">
  <label for="language-zh" lang="zh-Hans">简体中文</label>
</fieldset>"""


def localized(english, chinese):
    return (
        f'<span data-copy="en" lang="en">{english}</span>'
        f'<span data-copy="zh" lang="zh-Hans">{chinese}</span>'
    )


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Robotics Research Digest</title>
  <style>
    :root {
      color-scheme: light;
      --paper: #f8faff;
      --ink: #192638;
      --muted: #495b72;
      --accent: #245489;
      --rule: #c5d2e2;
      --panel: #e8f0fa;
      font: 100%/1.6 "Instrument Sans", system-ui, sans-serif;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      background:
        radial-gradient(ellipse at 18% 0, #27486d 0, transparent 46rem),
        linear-gradient(150deg, #101c2e, #0a1424 70%);
    }
    .page {
      width: min(72rem, calc(100% - 2 * clamp(.65rem, 3vw, 2.5rem)));
      margin: clamp(.65rem, 3vw, 2.5rem) auto;
      padding: 3rem clamp(1.25rem, 5vw, 4rem);
      background: var(--paper);
      border: 1px solid var(--rule);
      border-radius: 1rem;
      box-shadow: 0 1.25rem 3.5rem #07101c80;
    }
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
    nav { margin: 1rem 0; padding: 1rem; background: var(--panel); border-radius: .5rem; font-size: .9rem; }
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
      .page { padding: 1.5rem 1rem; border-radius: .65rem; }
      .layout { display: block; }
    }
    @media print {
      body { background: #fff; }
      .page { width: 100%; margin: 0; padding: 0; background: #fff; border: 0; box-shadow: none; }
      .layout { display: block; }
      nav { display: none; }
      article { break-inside: avoid; }
    }
{language_css}
  </style>
</head>
<body>
  <main class="page">
    {language_control}
    <h1>{title}</h1>
    <p><a href="../index.html">{reader_link}</a></p>
    <p><a href="xgo-duck/index.html">{duck_link}</a></p>
    <p class="order">{order}</p>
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
    header = re.sub(r"(?m)^[ \t]+\n", "", header)
    entries = re.sub(r"^<main\b[^>]*>|</main>$", "", entries)
    count = len(re.findall(r"<article\b", entries))
    label = "finding" if count == 1 else "findings"
    option = " open" if expanded else ""
    content = f'{header}\n{entries}'
    if navigation:
        content = f'{header}\n<div class="layout">{navigation}<div>{entries}</div></div>'
    # Keep repeated article names and table-of-contents links unique across dates.
    content = re.sub(r'''(\b(?:id|aria-labelledby)=["']|\bhref=["']#)''', rf"\g<1>{day}-", content)
    display_date = localized(f"{day:%B} {day.day}, {day.year}", f"{day.year}年{day.month}月{day.day}日")
    display_count = localized(f"{count} {label}", f"{count} 项发现")
    return f"""    <details{option}>
      <summary><time datetime="{day}">{display_date}</time><span class="count">{display_count}</span></summary>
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
    page = (
        PAGE.replace("{language_css}", LANGUAGE_CSS.rstrip())
        .replace("{language_control}", LANGUAGE_CONTROL)
        .replace("{title}", localized("Robotics Research Digest", "机器人研究日报"))
        .replace("{reader_link}", localized("Research reader and guides", "研究阅读器与专题指南"))
        .replace("{duck_link}", localized("Engineering note in Chinese · Inside the XGO-Duck control loop", "工程专题 · XGO-Duck 的 10 毫秒"))
        .replace("{order}", localized("Newest first · All dates in Beijing time", "最新一期在前 · 日期和时间均以北京时间为准"))
        .replace("{digests}", digests)
    )
    # Replace the live archive only once the new page is complete.
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, delete=False) as temporary:
        temporary.write(page)
    Path(temporary.name).replace(output)
    return output


if __name__ == "__main__":
    print(build_archive(Path(__file__).resolve().parents[1] / "reports"))
