# Robotics Research Digest

The daily Codex automation researches and writes one edition. Open `index.html` locally in a browser to read the latest edition, choose an earlier date, or switch between English and Simplified Chinese. The archive, styles, and charts are embedded in this file. Source links open the original material online.

The same selector also offers reading guides. Each guide in `guides/` uses the digest’s bilingual cards, source links, and visuals. Guides use an editorial reading order and preserve original publication dates. Daily editions and discovery files are the inputs for coverage and trend reporting. To open the robotics RL guide directly, append `?guide=robotics-rl` to `index.html`.

## Daily reader and publication

This repository tracks robotics and embodied intelligence. AI accelerator and Agentic Coding research belong in their respective research-digest projects.

Every daily run adds or reconciles `editions/YYYY-MM-DD.json` and `discovery/YYYY-MM-DD.json`, then uses the existing renderer to update `index.html`. The date selector shows `YYYY-MM-DD`, selects the latest edition by default, and displays its full content in the same reader. Follow the December 11 and December 12 editions for bilingual cards, original titles, credited author affiliations, original media, results tables, evidence limits, scores, briefing links, topic filters and archive search. Original figures fill the card's available width while preserving their aspect ratio.

Run the daily workflow at 09:00 Asia/Shanghai. After research and reader validation succeed, commit the related edition, discovery, media, watchlist and generated-reader changes and publish to the repository's GitHub `main`. Reconcile remote updates before pushing and preserve other work in the checkout. Verify that the published `main` commit contains the same validated reader and date. Report the reading link, commit, new and backfilled item counts, and recorded coverage gaps. Same-day reruns update the existing issue. Advance the successful publication state after the remote update has been verified.

## Daily run

1. Use the current date in Asia/Shanghai. Run a daily scan from the day after the latest earlier edition through today, with a two-day overlap for late indexing. Also scan the last 21 calendar days for relevant work missing from the archive. Check first submission and revision dates on the original paper, tagged release dates on GitHub, and dated project or dataset announcements. Surface missed work using its original publication date. If a substantive update is the reason for inclusion, state what changed and when.
2. Scan robotics and embodied intelligence. Cover robot simulation and sim-to-real transfer, benchmarks and datasets, robot system and model architectures, and algorithms for perception, planning, control, learning, and coordination. Include robot hardware and software tools when they solve a concrete robotics problem. Search `cs.RO` and related arXiv categories including `cs.CV`, `cs.AI`, and `cs.LG` for primary submissions, cross-lists, and revisions. Cross-check proceedings, GitHub releases, Hugging Face Papers or dataset releases, author project pages, and lab posts. Open primary sources and follow evidence to the relevant figure, table, or release notes. Search surveys, position papers and perspectives on agentic robotics independently from benchmark, evaluation and dataset searches in `cs.CV`, `cs.AI` and `cs.CL`, including work on visual perspective-taking, theory of mind, and multi-agent coordination. Check monthly category archives on both sides of month boundaries, use English and Chinese queries, and review older reports in `reports/` when checking for duplicates. Start the discovery record as you search and note any sources you could only partially check. Complete the independent world-model scans in cs.CV and cs.LG below.
3. Select up to 20 substantive, evidence-backed items. Require a direct robotics connection demonstrated through the contribution or its evaluation. Work from AI, computing, or engineering qualifies when it addresses a concrete robotics problem, contributes a resource for robotics, or is evaluated on an embodied or robotic task. A speculative future application is insufficient. Consider several robotics topics and source types. Record the selection decision and reason for each candidate you evaluated. Check existing editions for the same work, including papers, repositories, and posts that describe a shared release. Include a repeat only when a new version has a substantive, dated result, using a versioned edition ID and the same canonical work ID.
4. Verify author affiliations for each item using the checks below. Keep the summary short. Write all four explanatory fields in natural English and Simplified Chinese using the reading guidance below. Lead a blog entry with its main idea. Support the result with verifiable quantitative evidence and identify the evaluation setting, units, baseline, and sample size when stated. Attribute author-reported results and identify hardware, simulation, or software tests. Omit work without verifiable quantitative evidence. Follow the figure workflow below when preparing the card and its results table.
5. Use `editions/2026-12-10.json` as the format example. Write `editions/YYYY-MM-DD.json` with the edition date, coverage window, bilingual intro, and items. Use the exact published title of the paper, release, or post as the card heading in both language views. Keep it in its original language. Give every item a stable ID and source links. Use the `visuals` list for original `image` figures, `table` transcriptions, and `reference` links to original material. A table's rows use bilingual labels and text values to preserve published precision and units. Every visual requires a bilingual title and caption plus a `source` index into the item's sources, starting at zero. For an original figure, save the licensed GIF, PNG, SVG, or WebP to `figures/` and provide its filename as `asset`, a license URL, and bilingual `alt` and `credit` text. The renderer embeds the figure in the HTML and provides a larger view. Write an empty items list if a successful search found no qualifying work. If research access failed and a reliable edition cannot be compiled, keep the last successful digest and report the failure.
6. Add the briefing and topic IDs, and finish the discovery record. Rate each item following the rubric below. Run `python3 render_digest.py --expect-latest YYYY-MM-DD` using the Beijing date of this daily run. Check that opening the reader without query parameters selects that date. It validates the edition and discovery data before refreshing `index.html` atomically. Verify the latest embedded date, item count, both languages, author affiliations and their links, briefing links, keyword filters, archive search and result links, source links, scores, ranking, and visuals. On a same-day retry, reuse an already verified edition and reconcile its discovery record by candidate ID. Preserve earlier editions and the last good HTML if rendering fails. Report the edition and provide an absolute link to `index.html`.

## Reading guidance for each research card

Use the December 12 MIRACLE and RoboLiveMem cards as examples. Keep the summary scannable and make each field useful on its own. Aim for two to four connected sentences per field in both languages, with equivalent facts. Let the available evidence determine length. Avoid padding or repeating the table.

- **Problem** — Describe a concrete failure or unresolved tradeoff, why it matters for robotics, and the question the study tests.
- **Method** — Explain how the key mechanism works and how the evaluation isolates the question. Identify what changes between conditions and what is held constant.
- **Outcome** — Link the main comparison to its test setting, units, denominator and subset. Check arithmetic, distinguish percentage points from relative changes, and interpret the result in plain language. Keep separate experiments distinct even when their numbers match.
- **Caveat** — Identify a specific uncertainty or failure mode, the conclusion it limits and what additional measurement would resolve it. Distinguish editorial implications from reported findings.

Check each added claim against the linked primary source. Keep simulation, hardware, model metrics and policy outcomes separate. Review both languages at desktop and phone widths.

## Reader nominations and backfills

At the start of every run, read the public [watchlist](WATCHLIST.md), the workspace watchlist and new nominations in the digest chat. Record the clue and the date received even if it is only an author name. Match titles, aliases, author pages and arXiv IDs against prior editions, guides and dated reports. Search pending nominations without a publication-date limit. Record the confirmed source, status and issue link for each match. Keep ambiguous names open, recheck when new information arrives or at the weekly review, and carry verified overflow to the next run.

Keep the daily search cutoff separate from each work's original publication date and its date of inclusion. Add verified misses to the next issue with `backfill: "reader"` or `backfill: "discovery"` on the item. Keep the same evidence, relevance and original-media checks. The renderer accepts older publication dates with these labels and always rejects future dates. Record selected daily backfills in the issue's discovery file. A standalone reader supplement can reference items already in a dated report. Publishing a supplement does not advance the daily search cutoff or count as a second discovery.

Run a separate cs.CV search for robot-use interfaces, free-space and object grounding, metric 3D tracking, video geometry, 4D reconstruction and forecasting, geometry compression and streaming perception. Check original evaluation tasks for the robotics connection. Search these topics without requiring a robotics cross-list or a benchmark keyword.

## Figure previews

Each published entry in an edition or reading guide opens with **one to four original figures or demos**. Use one when it communicates the work. Add another only for distinct evidence, such as a method schematic followed by a physical trial. Choose the specific figure, clip or blog poster that identifies the contribution. Preserve its full composition and labels. A caption can explain what to look for.

- Use `image` for an original with documented reuse terms, or an original supplied by the reader for inclusion. Keep bilingual alt text and credit, a link to the exact figure, the paper version, and the license when available. Lossless re-encoding is acceptable when dimensions and pixels are verified.
- For an author-hosted figure use `hosted_image` with its direct HTTPS `preview_url` and a source link to the figure in context. For a `demo`, use the authors’ own video poster or official thumbnail as `preview_url` and point `source` to the actual demonstration. Both display a compact online preview with a working source link if loading fails.
- Follow the media with the bilingual results table. Tables and supplementary source links are outside the four-item media limit. If no representative original can yet be verified, retain the candidate as pending and record the missing source. Check the English and Chinese cards at phone width and test the original-media links before publishing.

## Spatial memory and world models

In both the daily and 21-day windows, search cs.CV, cs.GR, cs.AI and cs.LG independently of cs.RO. Search for object-level 3D memory, cross-view identity, monocular scene memory, and embodied spatial reasoning. In a separate pass, search for camera-conditioned world models, novel-view synthesis, scene reconstruction and real-to-sim. Include Chinese terms such as 对象级三维记忆、跨视角物体关联、新视角合成 and 场景重建. Run these searches without a required “robot” keyword. Check dated lab research indexes, including [World Labs](https://worldlabs.ai/blog), for technical reports and project demos.

Include work outside cs.RO when its evaluation measures a concrete capability used in robot perception, mapping, or simulation. Report what was measured and whether a physical robot was tested. For each reader nomination, resolve the full title, authors and canonical ID; check prior editions and dated reports; then record the decision in discovery. Merge papers, lab posts and demos about the same result. Preserve the separate dates of a product launch, a subsequent technical report and any future weight release. Record the search windows, queries and primary sources actually checked.

### Independent world-model scans in cs.CV and cs.LG

1. During each new daily run, search each category separately for both the daily overlap and the rolling 21-day window. Check the category's new, cross-list and replacement announcements for the daily scan. For catch-up, use date-bounded arXiv title and abstract queries and inspect all pages of returned matches. If those queries are unavailable, screen the monthly category listings across month boundaries and verify the dates on the papers. Use Beijing dates for the edition and submission date. Convert query bounds to UTC when using the arXiv API.
2. Search both world modeling and controllable video or geometry. In each category, match alternatives such as “world model,” “world-action model,” “world simulator,” “camera-conditioned,” “camera control,” “novel view,” “geospatial simulation,” and “real-to-sim.” Include outdoor, city-scale and street-to-aerial results in screening. Search titles and abstracts without a required robotics keyword or cs.RO cross-list. Assess the measured task for robotics relevance after retrieval.
3. Log the two passes separately using `arxiv-world-models-cv` and `arxiv-world-models-lg`. Record both date windows, actual queries or listing URLs, results or pages inspected, and access gaps, including zero-result scans. Mark incomplete or failed checks `partial` or `unavailable` and try the alternate category listing or search endpoint. Deduplicate by canonical arXiv ID and retain both source channels for candidates seen in both.
4. Before publishing a new issue, confirm that both coverage entries are present. During a same-day backfill, add the verified work and reconcile its candidate record using the coverage actually checked. SWM2 (`2612.05086`, primary cs.CV and cross-listed in cs.LG) is a check case for the category and keyword coverage.

## Author affiliations

- For a paper, check the author block in the version covered by the edition. Use the versioned PDF title page if HTML conversion omits affiliations. For a technical post or open-source release, check the original byline, an official author bio, or the project team or maintainer page.
- Record each distinct credited organization with its English and Simplified Chinese name. Keep official lab or team names when they clarify the affiliation. Retain the official name in both language views when a Chinese name is unclear.
- List organizations supported by the authorship or affiliation evidence. A hosting platform, hardware vendor, or funding acknowledgment alone does not establish an author affiliation.
- Set `affiliations` to an object with an `organizations` list of bilingual names and a `source` index into the item's `sources`, starting at zero. Use a versioned title page or official team page that supports the list. Use an empty list and link the checked source when it provides no verifiable affiliation. The reader displays “Unspecified in the study” / “该研究未注明” in that case. Older records may omit the field.
- When a current item also appears in a reading guide, use the same verified author names and organizations there, with the source index for that card.

## Briefing and keywords

Use `briefing` for a short set of editorial highlights with bilingual `title`, `summary`, and `links`. Each link uses an item `id` from the same edition and a short bilingual `label`. Connect related findings or explain why a single result deserves attention. State what differing evaluations actually measured.

Assign each entry the most relevant IDs from `topics.json` in its `topics` list. Reuse IDs across editions and prefer a few precise tags. Add a bilingual registry entry for a genuinely distinct recurring topic. The generated keyword buttons filter the selected edition, and the original editorial ranks stay attached to their entries.

## Archive search

The main reader searches all editions, reading guides, and unselected discovery candidates offline. Dated HTML reports in `reports/` are searchable by their article headings and content. Matching entries in a companion Markdown report add searchable Chinese text. Keep each archived article's anchor and published title stable so result links stay valid.

A query can mix English and Chinese. Every space-separated term must match the same record. Titles, credited authors and organizations, topic names, and published technical details and metrics are searchable where the local data records them. Candidate matches show the logged decision and link to the primary source. Rebuild the reader after adding an edition or discovery record. Verify a cross-edition result, an unselected candidate, and the clear button.

## Discovery records

Save a record as `discovery/YYYY-MM-DD.json`. Use `discovery/2026-12-10.json` as the structural example. The first record is a reconstruction from the material available for that date. Use `mode: recorded` when recording the current run as it happens, and `mode: reconstructed` for historical recoveries. Explain any known coverage gaps in the bilingual `note`.

- In `coverage`, record which source channels were checked, the actual listing, query, or retrieved URLs, and a short bilingual note about scope or obstacles. Reuse channel IDs across dates. Use `checked` for a completed planned check, `partial` for incomplete access or limited review, `unavailable` for a failed check, `not_checked` for a known omission, and `unknown` when a historical record cannot establish coverage. When known, record `window_start` for the channel’s earliest search date.
- In `candidates`, record each work you considered for inclusion. Use one row per candidate ID and group versions, releases, and related announcements with `work_id`. Keep its original title, verified publication date or `null`, primary URL, source `channels`, topic IDs, `decision`, and a brief bilingual `reason`. The available decisions are `selected`, `out_of_scope`, `already_covered`, `insufficient_evidence`, `lower_priority`, and `pending_verification`.
- Every selected candidate must match an edition item by ID and topic IDs. Log a failed or zero-result scan with the coverage actually observed. Keep reconstructed records and partially covered channels identifiable when building trends. An absent candidate record does not establish that the work was absent from the source.

## Ranking rubric

Give each item a `rating` with integer scores from 0 to 5 and a short bilingual `rationale` grounded in the cited evidence. Use 1, 2, or 4 for intermediate cases. Apply the same rubric to every source type and judge the evidence against the actual scope of the claim.

| Rating key | Weight | 0 | 3 | 5 |
| --- | ---: | --- | --- | --- |
| `evidence` | 50% | No verifiable evidence | Directly measured, with limited scope or a weak baseline | Clear, repeatable evaluation with appropriate checks, comparisons, and coverage |
| `contribution` | 30% | No identifiable technical contribution | Substantive improvement, implementation, or synthesis | Distinct method, tool, result, or explanation that substantially advances understanding or practice |
| `relevance` | 20% | No direct robotics connection | Addresses a specific robotics problem or workflow | Directly addresses an important open problem or practical robotics bottleneck |

Explain the main strength and the limitation that affected the score. The renderer calculates the weighted score out of 100, sorts each edition from highest to lowest, and breaks ties by newer publication date, then stable item ID.
