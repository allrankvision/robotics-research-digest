# Robotics Research Digest

A daily, evidence-focused digest of robotics papers, research blogs, and open-source releases, collected in a single browsable archive.

## Mission

Help robotics researchers and engineers keep up with new work and decide what to read, test, or build on. Each English-language issue selects up to 20 findings and explains what the authors did, what their evidence supports, and where the results may fall short. Entries link to the original work and, when available, its code, models, and datasets.

## Read the digest

Open `reports/index.html` from a local checkout to read the full archive, newest first. The report text is self-contained. Source links require an internet connection.

### How findings are ranked

Each issue sorts findings from highest to lowest editorial score out of 10.

| Criterion | Points | What earns a high score |
| --- | ---: | --- |
| Evidence | 0–4 | Methods and claims are traceable to reported experiments, inspectable artifacts, or a well-supported synthesis. |
| Contribution | 0–3 | The work adds a substantial method, dataset, benchmark, or insight. |
| Practical usefulness | 0–3 | Readers can apply the result, reuse an artifact, or make a better research or deployment decision. |

For tied totals, prefer stronger evidence, then greater contribution, then sort by original title. Treat the score as an editorial reading priority.

## Rebuild the archive

From the repository root, run:

```sh
python3 scripts/build_archive.py
```

The script uses the Python standard library. It combines `reports/YYYY-MM-DD.html` files into `reports/index.html` and expands the latest issue by default.

## Run the daily workflow

The original schedule runs in Codex desktop at 09:00 Asia/Shanghai. The schedule belongs to the Codex chat. To recreate it, open a chat in a local checkout, create a daily scheduled task at that time, and use the following instructions.

> Produce an English Robotics Research Digest. Use Beijing time for the search cutoff and report date. Start from the last successful cutoff in the dated reports, or use a 24-hour window for the first run. Look back three days for delayed indexing. Also run a targeted 14-day catch-up search on the first run, every Monday, and after an interruption in source coverage. Include earlier reader-supplied papers when verified and relevant. Label catch-up entries as backfills and give their original dates.
>
> Search arXiv robotics and relevant cross-lists, conference and journal pages, research team blogs, and project releases on GitHub and Hugging Face. Check arXiv monthly category archives on both sides of a month boundary during catch-up searches. Use English and Chinese queries for manipulation, locomotion, human–robot interaction, perception, control, robot learning, embodied AI, hardware, and benchmarks. Run a dedicated search for surveys, position papers and perspectives on agentic robotics, embodied agents and robot autonomy. Give synthesis papers credit for useful taxonomies and benchmark comparisons. Verify claims and dates in primary sources. In the coverage note, record the sources and windows actually checked and any gaps.
>
> Publish up to 20 distinct findings. Apply the ranking rubric above to the verified candidates and display each selected item’s total and three components. Sort the table of contents and full entries by score, using the same tie-breakers. Merge the paper, blog, repository, weights, and data for each work. Check earlier issues for duplicates and revisit a work when material new evidence appears.
>
> For each finding, give the original title, source type, authors or organization, and release date. Explain the method, core claim, evidence, and limitations. Report baselines, units, test conditions, physical versus simulated results, and sample sizes when available. Link to the primary source and relevant code, models, datasets, and figures.
>
> Write a self-contained HTML file to `reports/YYYY-MM-DD.html` using the December 9 issue as the template. Keep a header for the cutoff and overview, a navigation section for the linked contents, one main section with an article per finding, and a footer for source coverage. Merge findings on same-day reruns. Record an empty successful search or a failed search explicitly, and carry forward the last successful cutoff after a failure.
>
> Run `python3 scripts/build_archive.py` from the repository root. Verify that the latest date and its full report are in `reports/index.html`. Post the highlights and an archive link in the chat.
