# Robotics Research Digest

[打开在线双语阅读器](https://allrankvision.github.io/robotics-research-digest/)

A twice-weekly, evidence-focused digest of robotics papers, research blogs, and open-source releases for researchers and engineers.

## Read the digest

Download or clone the repository and open `index.html` in a browser. Choose an edition or reading guide, switch between English and 简体中文, and select a keyword to filter the entries. Briefing links jump to individual findings. Expand a figure to inspect it or open its source. The reader, tables and bundled figures work offline. Publisher-hosted previews and original demos need an internet connection.

The [dated report archive](reports/index.html) preserves the original reports and their editorial scores out of 10. Both readers link to each other.

## Real-Time Robotics & Control Systems · 实时机器人与控制系统

[XGO-Duck 的 10 毫秒 · Inside the XGO-Duck control loop (中文)](https://allrankvision.github.io/robotics-research-digest/reports/xgo-duck/) 对照五种机器鸭方案，拆解 UNO Q 的 Bridge 与 15 个舵机的通信时序，并提供可交互的总线耗时计算图。

[Browse this topic across editions](https://allrankvision.github.io/robotics-research-digest/?topic=real-time-control) or choose it in the reader’s **Across editions** menu. Track sensor-to-actuator timing, feedback freshness, control scheduling, communication and fault handling. Links open the original cards in their issue or guide.

在“跨期主题”下选择“实时机器人与控制系统”，查看从传感器采样到动作生效的延迟、数据新鲜度、控制调度、通信和故障处理。每篇保留原有的期次或专题出处。

## Suggest a missed paper

Send its title, alias or primary link in the digest chat. The [reader watchlist](WATCHLIST.md) tracks nominations of any age, including author clues and works awaiting an issue. The December 11 reader backfill guide collects eight verified nominations with original figures. Select it under reading guides in `index.html`, or open `index.html?guide=reader-backfills-2026-12-11` when serving the reader over HTTP.

[December 18 review log · 12 月 18 日复核记录](reviews/2026-12-18.md) lists the added papers, evidence levels and unresolved nominations.

## Scores and reading order

New editions rank up to 15 findings by evidence (50%), technical contribution (30%), and robotics relevance (20%). Each dimension is scored from 0 to 5. Expand a card’s score breakdown to see the calculation and rationale. Ties use the newer publication date, then the stable item ID. Thematic guides use editorial reading order.

## Build and update

With Python 3.9 or later, run the following from the repository root.

```sh
python3 render_digest.py
```

The renderer validates `editions/`, `discovery/`, `guides/`, `topics.json`, and referenced assets in `figures/` before replacing the self-contained reader. For a smaller GitHub Pages build, run `python3 render_digest.py --linked-figures` and keep the tracked `figures/` directory beside `index.html`. Run the default command to embed those assets for single-file use. To rebuild the historical HTML archive, run `python3 scripts/build_archive.py`.

[WORKFLOW.md](WORKFLOW.md) covers source discovery, evidence checks, bilingual writing, figure reuse, deduplication, scoring, and same-day retries. Editions appear Tuesday and Friday, with a topic review on the last day of each month. The daily 09:00 Asia/Shanghai schedule is managed in Codex desktop. To recreate it, open a chat in a checkout and schedule the daily workflow described there.
