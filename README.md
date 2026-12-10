# Robotics Research Digest

A daily, evidence-focused digest of robotics papers, research blogs, and open-source releases for researchers and engineers.

## Read the digest

Download or clone the repository and open `index.html` in a browser. Choose an edition or reading guide, switch between English and 简体中文, and select a keyword to filter the entries. Briefing links jump to individual findings. Expand a figure to inspect it or open its source. The reader, tables and bundled figures work offline. Publisher-hosted previews and original demos need an internet connection.

The [dated report archive](reports/index.html) preserves the original reports and their editorial scores out of 10. Both readers link to each other.

## Scores and reading order

New editions rank up to 20 findings by evidence (50%), technical contribution (30%), and robotics relevance (20%). Each dimension is scored from 0 to 5. Expand a card’s score breakdown to see the calculation and rationale. Ties use the newer publication date, then the stable item ID. Thematic guides use editorial reading order.

## Build and update

With Python 3.9 or later, run the following from the repository root.

```sh
python3 render_digest.py
```

The renderer validates `editions/`, `discovery/`, `guides/`, `topics.json`, and referenced assets in `figures/` before replacing the self-contained reader. To rebuild the historical HTML archive, run `python3 scripts/build_archive.py`.

[WORKFLOW.md](WORKFLOW.md) covers source discovery, evidence checks, bilingual writing, figure reuse, deduplication, scoring, and same-day retries. The daily 09:00 Asia/Shanghai schedule is managed in Codex desktop. To recreate it, open a chat in a checkout and schedule the daily workflow described there.
