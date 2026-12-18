# Robotics Research Digest

The daily Codex automation researches and writes one edition. Open `index.html` locally in a browser to read the latest edition, choose an earlier date, or switch between English and Simplified Chinese. The archive, styles, tables and licensed figures are embedded. Online previews need a network connection unless cached in the private local reader. Source links open the original material online.

The same selector also offers reading guides. Each guide in `guides/` uses the digest’s bilingual cards, source links, and visuals. Guides use an editorial reading order and preserve original publication dates. Daily editions and discovery files are the inputs for coverage and trend reporting. To open the robotics RL guide directly, append `?guide=robotics-rl` to `index.html`.

## Daily reader and publication

This repository tracks robotics and embodied intelligence. AI accelerator and Agentic Coding research belong in their respective research-digest projects.

Every daily run adds or reconciles `editions/YYYY-MM-DD.json` and `discovery/YYYY-MM-DD.json`, then uses the existing renderer to update `index.html`. The date selector shows `YYYY-MM-DD`, selects the latest edition by default, and displays its full content in the same reader. Follow the December 11 and December 12 editions for bilingual cards, original titles, credited author affiliations, original media, results tables, evidence limits, scores, briefing links, topic filters and archive search. Original figures fill the card's available width while preserving their aspect ratio.

Run at 09:00 Asia/Shanghai. Scheduled runs generate local files only. Fetch [allrankvision main](https://github.com/allrankvision/robotics-research-digest) into a separate reference checkout for comparison. Preserve the working directory, offline cache, pending reviews and both archives. Record an inaccessible peer as a gap and continue with local inputs.

Publish only on an explicit request for that issue. Recheck the remote head, reconcile same-day changes, and build from the public checkout with no private cache. Preserve earlier editions and guides in each checkout. Verify the GitHub commit and the served Pages reader independently. Report the links and any remaining gaps.

## Recheck unresolved candidates before ranking

From December 18, keep the review queue independent of the search window. Run both commands after collecting the full feeds and before writing decisions. If the second archive is unavailable, omit both peer options and record the gap.

```sh
python3 scripts/screen_world_models.py YYYY-MM-DD /path/to/feeds --peer /path/to/reference
python3 scripts/review_pending.py YYYY-MM-DD --peer /path/to/reference
```

- The screening ledger freezes the required work IDs across archives and same-day retries. The second command merges discovery records by canonical ID and returns leads without prior decisions. Include the keys in `review.pending_ids` and add all new pending rows. Keep all matching channels. A previous appearance is a reason to inspect the latest source again. Never skip a new hit just because its ID exists.
- Use `control_query()` in each search window. The `robot-rsi` signal covers embodied recursive self-improvement and harness training. Recheck even when the same paper matched another signal earlier. Check claims about tool edits, weight updates, training versus held-out layouts, absolute trial counts, regressions and real hardware separately. Signals grant no points.
- Write one decision per work, a bilingual reason and a `verification` object with `checked_on` equal to the issue date, an HTTPS `source`, specific `evidence` and a `level` of `abstract`, `full_text`, `archive`, `release` or `unresolved`. Use a versioned arXiv link for arXiv IDs. Mark evidence that still needs work as `pending_verification` and specify the next check in `verification.blocker`. Keep an ambiguous nomination open. A new issue automatically retrieves unresolved decisions, including those older than 21 days.
- Verify the primary results and original media for finalists. Add them to a named shortlist and apply the same rubric and date tie-breaks. Keep completed overflow in the dated supplement. Rendering fails for missing, duplicate, undated, stale or mismatched reviews. Historical decisions stay in the source files. The reader hides superseded pending results.
- Replay the [December 18 review](reviews/2026-12-18.md) and run `python3 -m unittest discover -s tests` before publishing.

## Unified daily review

For a smaller public build, use `python3 render_digest.py --expect-latest YYYY-MM-DD --linked-figures`. Verify each referenced asset is tracked in `figures/` and served by Pages. Keep the default embedded build for single-file offline use.

Apply these steps before the final selection. Use the December 17, 2026 JSON files as the first complete example.

1. Read the full cs.RO announcement list including new submissions, cross-lists and replacements. Record the three counts and review the titles and abstracts. Check a broad 21-day robotics window for manipulation, contact, sensing, RL, control, locomotion, navigation, hardware, simulators, datasets and benchmarks. Keep this pass independent of the five-category world-model checks below. Review reader requests, pending candidates and overflow from previous days.
2. Run `python3 scripts/track_labs.py /tmp/lab-links-YYYY-MM-DD.json`. The [registry](labs.json) maps each stable ID to a name, official URL and optional aliases. Check the returned links against the date windows, prior scans, publications, project releases and official author pages. Verify the actual date and the robotics evidence. Follow up on inaccessible or script-rendered pages via publication lists, project sites or repositories. Log failed attempts even if an alternate succeeds. A retrieved page establishes only that matching links were extracted.
3. Store a `lab-watch` channel in coverage with all attempted URLs and a bilingual note. In `review.labs` retain each ID, URL, status, link count and any access error. Route plausible new works to discovery and record a decision. Use `matching_labs(organizations, registry())` from `scripts.track_labs` on verified bilingual affiliations. A match indicates an institution of interest and cannot establish a particular lab affiliation. Record discovery through a lab separately from matching the byline. Continue open searches across all institutions. Institution and reputation have zero ranking weight.
4. Stage the local shortlist. Run `python3 scripts/daily_review.py YYYY-MM-DD --peer /path/to/reference` before merging. Omit the peer option when unavailable. Compare the canonical IDs, possible title collisions and prior matches, including guide entries and dated reports. Check source URLs and aliases manually for renamed works. Group papers, posts, repositories and revisions reporting the same evidence under one work ID. Keep all discovery channels. For substantive follow-ups add `previous_issue` (prior date or guide ID), cite the new evidence and identify the change on the card. An unchanged repost receives `already_covered`.
5. Keep the eligible IDs from each pass in `review.shortlists`, including the original source lists on same-day retries. Remove ineligible duplicates before scoring and retain their decisions in discovery. For every unique eligible candidate store `origins`, `lab_matches` (possibly empty), a bilingual rationale and a `rating` including the weighted total. Use the same rubric below on every pass. Sort once, retain up to 20 and mark the rest `lower_priority` with bilingual reasons. Write the three component scores and rationale on each selected card. Do not copy a prior total. Regenerate briefing links from the final selection.
6. Run the renderer and `python3 -m unittest discover -s tests`. The renderer checks the ledger, lab coverage, shortlist decisions, scores, repeated works and top 20 before replacing the HTML. Preserve the previous reader on failure. Verify both languages, original figure zoom, tables, history and search for rejected candidates. Report the number of unique works, overlap, decisions and source gaps.

## Daily run

1. Use the current date in Asia/Shanghai. Run a daily scan from the day after the latest earlier edition through today, with a two-day overlap for late indexing. Also scan the last 21 calendar days for relevant work missing from the archive. Check first submission and revision dates on the original paper, tagged release dates on GitHub, and dated project or dataset announcements. Surface missed work using its original publication date. If a substantive update is the reason for inclusion, state what changed and when.
2. Scan robotics and embodied intelligence. Cover robot simulation and sim-to-real transfer, benchmarks and datasets, robot system and model architectures, and algorithms for perception, planning, control, learning, and coordination. Include robot hardware and software tools when they solve a concrete robotics problem. Search `cs.RO` and related arXiv categories including `cs.CV`, `cs.AI`, and `cs.LG` for primary submissions, cross-lists, and revisions. Cross-check proceedings, GitHub releases, Hugging Face Papers or dataset releases, author project pages, and lab posts. Open primary sources and follow evidence to the relevant figure, table, or release notes. Search surveys, position papers and perspectives on agentic robotics independently from benchmark, evaluation and dataset searches in `cs.CV`, `cs.AI` and `cs.CL`, including work on visual perspective-taking, theory of mind, and multi-agent coordination. Check monthly category archives on both sides of month boundaries, use English and Chinese queries, and review older reports in `reports/` when checking for duplicates. Start the discovery record as you search and note any sources you could only partially check. Complete the independent world-model scans in cs.CV and cs.LG below.
3. Run the mandatory screening reconciliation below before selection. Select up to 20 substantive, evidence-backed items. Require a direct robotics connection demonstrated through the contribution or its evaluation. Work from AI, computing, or engineering qualifies when it addresses a concrete robotics problem, contributes a resource for robotics, or is evaluated on an embodied or robotic task. A speculative future application is insufficient. Consider several robotics topics and source types. Record the selection decision and reason for each candidate you evaluated. Check existing editions for the same work, including papers, repositories, and posts that describe a shared release. Include a repeat only when a new version has a substantive, dated result, using a versioned edition ID and the same canonical work ID.
4. Verify author affiliations for each item using the checks below. Keep the summary short. Write all four explanatory fields in natural English and Simplified Chinese using the reading guidance below. Lead a blog entry with its main idea. Support the result with verifiable quantitative evidence and identify the evaluation setting, units, baseline, and sample size when stated. Attribute author-reported results and identify hardware, simulation, or software tests. Omit work without verifiable quantitative evidence. Follow the figure workflow below when preparing the card and its results table.
5. Use `editions/2026-12-10.json` as the format example. Write `editions/YYYY-MM-DD.json` with the edition date, coverage window, bilingual intro, and items. Use the exact published title of the paper, release, or post as the card heading in both language views. Keep it in its original language. Give every item a stable ID and source links. Use the `visuals` list for original `image` figures, `table` transcriptions, and `reference` links to original material. A table's rows use bilingual labels and text values to preserve published precision and units. Every visual requires a bilingual title and caption plus a `source` index into the item's sources, starting at zero. For an original figure, save the licensed GIF, PNG, SVG, or WebP to `figures/` and provide its filename as `asset`, a license URL, and bilingual `alt` and `credit` text. The renderer embeds the figure in the HTML and provides a larger view. Write an empty items list if a successful search found no qualifying work. If research access failed and a reliable edition cannot be compiled, keep the last successful digest and report the failure.
6. Add the briefing and topic IDs, and finish the discovery record. Rate each item following the rubric below. Run `python3 render_digest.py --expect-latest YYYY-MM-DD` using the Beijing date of this daily run. Check that opening the reader without query parameters selects that date. It validates the edition and discovery data before refreshing `index.html` atomically. Verify the latest embedded date, item count, both languages, author affiliations and their links, briefing links, keyword filters, archive search and result links, source links, scores, ranking, and visuals. On a same-day retry, reuse an already verified edition and reconcile its discovery record by candidate ID. Preserve earlier editions and the last good HTML if rendering fails. Report the edition and provide an absolute link to `index.html`.

## Reading guidance for each research card

Use TrustIntervene (`arxiv:2612.26920`) and LIBERO-Belt (`arxiv:2612.25945`) in `editions/2026-12-18.json` alongside the December 12 MIRACLE and RoboLiveMem cards as examples. Keep the summary scannable. Give each of the four explanations two to four connected sentences in each language, with equivalent facts. Apply the same depth to the last card as the first, including on 20-item days.

- **Problem** — Describe a concrete failure or unresolved tradeoff, why it matters for robotics, and the question the study tests.
- **Method** — Explain how the key mechanism works and how the evaluation isolates the question. Identify what changes between conditions and what is held constant.
- **Outcome** — Link the main comparison to its test setting, units, denominator and subset. Check arithmetic, distinguish percentage points from relative changes, and interpret the result in plain language. Keep separate experiments distinct even when their numbers match.
- **Caveat** — Identify a specific uncertainty or failure mode, the conclusion it limits and what additional measurement would resolve it. Distinguish editorial implications from reported findings.

Before finishing, read each card in each language with the summary, figure, table and rating hidden. Check that a reader can explain the failure, how the comparison works, the magnitude of the result and what remains uncertain. For example, TrustIntervene distinguishes the share of training steps performed by a human from the number of human actions per episode. LIBERO-Belt compares the pause with a run of the same sequence length. Check each added claim against the linked primary source. Keep simulation, hardware, model metrics and policy outcomes separate.

Review every `Review card text` message from the renderer. It flags brief or repeated fields and results without digits in the latest issue. These are prompts to check the evidence. Fix omissions in the edition JSON and render again. Keep concise wording when the source supports no further detail. Avoid padding, splitting sentences to silence a warning or repeating the table. Review both languages at desktop and phone widths.

## Reader nominations and backfills

At the start of every run, read the public [watchlist](WATCHLIST.md), the workspace watchlist and new nominations in the digest chat. Record the clue and the date received even if it is only an author name. Match titles, aliases, author pages and arXiv IDs against prior editions, guides and dated reports. Search pending nominations without a publication-date limit. Record the confirmed source, status and issue link for each match. Keep ambiguous names open, recheck when new information arrives or at the weekly review, and carry verified overflow to the next run.

Keep the daily search cutoff separate from each work's original publication date and its date of inclusion. Add verified misses to the next issue with `backfill: "reader"` or `backfill: "discovery"` on the item. Keep the same evidence, relevance and original-media checks. The renderer accepts older publication dates with these labels and always rejects future dates. Record selected daily backfills in the issue's discovery file. A standalone reader supplement can reference items already in a dated report. Publishing a supplement does not advance the daily search cutoff or count as a second discovery.

Run a separate cs.CV search for robot-use interfaces, free-space and object grounding, metric 3D tracking, video geometry, 4D reconstruction and forecasting, geometry compression and streaming perception. Check original evaluation tasks for the robotics connection. Search these topics without requiring a robotics cross-list or a benchmark keyword.

When two same-day editions have more than 20 distinct finished cards, preserve additional reviewed cards in a reading guide with `supplement_to` set to the issue date. Keep their ranking decisions in discovery. The reader links the guide to the issue and preserves earlier card links. Count those works as prior coverage on subsequent days.

## Figure previews

Each published entry in an edition or reading guide opens with **one to four original figures or demos**. Use one when it communicates the work. Add another only for distinct evidence, such as a method schematic followed by a physical trial. Choose the specific figure, clip or blog poster that identifies the contribution. Preserve its full composition and labels. A caption can explain what to look for.

- Use `image` for an original with documented reuse terms, or an original supplied by the reader for inclusion. Keep bilingual alt text and credit, a link to the exact figure, the paper version, and the license when available. Lossless re-encoding is acceptable when dimensions and pixels are verified.
- For an author-hosted figure use `hosted_image` with its direct HTTPS `preview_url` and a source link to the figure in context. For a `demo`, use the authors’ own video poster or official thumbnail as `preview_url` and point `source` to the actual demonstration. Show the original image at full card width with click-to-enlarge and preserve the contextual link on load failure. Keep the video poster linked to the demo.
- Follow the media with the bilingual results table. Tables and supplementary source links are outside the four-item media limit. If no representative original can yet be verified, retain the candidate as pending and record the missing source. Check the English and Chinese cards at phone width and test the original-media links before publishing.

Use the unmodified author image and verify the version, caption, dimensions, credit and link. Keep the original resolution and aspect ratio. The private local reader can embed PNG and JPEG bytes from `.figure-cache/<sha256>` when `cache_sha256` matches. Test offline viewing and the cache-free fallback. Keep cache files and private offline HTML out of the public commit.

## Spatial memory and world models

In both the daily and 21-day windows, search cs.CV, cs.GR, cs.AI and cs.LG independently of cs.RO. Search for object-level 3D memory, cross-view identity, monocular scene memory, and embodied spatial reasoning. In a separate pass, search for camera-conditioned world models, novel-view synthesis, scene reconstruction and real-to-sim. Include Chinese terms such as 对象级三维记忆、跨视角物体关联、新视角合成 and 场景重建. Run these searches without a required “robot” keyword. Check dated lab research indexes, including [World Labs](https://worldlabs.ai/blog), for technical reports and project demos.

Include work outside cs.RO when its evaluation measures a concrete capability used in robot perception, mapping, or simulation. Report what was measured and whether a physical robot was tested. For each reader nomination, resolve the full title, authors and canonical ID; check prior editions and dated reports; then record the decision in discovery. Merge papers, lab posts and demos about the same result. Preserve the separate dates of a product launch, a subsequent technical report and any future weight release. Record the search windows, queries and primary sources actually checked.

### Independent world-model scans in cs.CV and cs.LG

1. During each new daily run, search each category separately for both the daily overlap and the rolling 21-day window. Check the category's new, cross-list and replacement announcements for the daily scan. For catch-up, use date-bounded arXiv title and abstract queries and inspect all pages of returned matches. If those queries are unavailable, screen the monthly category listings across month boundaries and verify the dates on the papers. Use Beijing dates for the edition and submission date. Convert query bounds to UTC when using the arXiv API.
2. Search both world modeling and controllable video or geometry. In each category, match alternatives such as “world model,” “world-action model,” “world simulator,” “camera-conditioned,” “camera control,” “novel view,” “geospatial simulation,” and “real-to-sim.” Include outdoor, city-scale and street-to-aerial results in screening. Search titles and abstracts without a required robotics keyword or cs.RO cross-list. Assess the measured task for robotics relevance after retrieval.
3. Log the two passes separately using `arxiv-world-models-cv` and `arxiv-world-models-lg`. Record both date windows, actual queries or listing URLs, results or pages inspected, and access gaps, including zero-result scans. Mark incomplete or failed checks `partial` or `unavailable` and try the alternate category listing or search endpoint. Deduplicate by canonical arXiv ID and retain both source channels for candidates seen in both.
4. Before publishing a new issue, confirm that both coverage entries are present. During a same-day backfill, add the verified work and reconcile its candidate record using the coverage actually checked. SWM2 (`2612.05086`, primary cs.CV and cross-listed in cs.LG) is a check case for the category and keyword coverage.

## Screening reconciliation before selection

### Mandatory robotics review from 2026-12-17

For every new search, append the output of `python3 -c 'from scripts.screen_world_models import control_query; print(control_query())'` with OR **inside** the existing keyword group for all five categories and both windows. Keep the category and submission dates outside that group. Search the Chinese terms below separately on project and lab sites. For a same-day replay, distinguish rescoring saved feeds from actually expanding the search. Record the exact URLs and any unsearched alternatives.

| Signal | Review focus | Chinese search terms |
|---|---|---|
| `humanoid` | Humanoid autonomy, whole-body tasks and loco-manipulation | 人形机器人自主操作、移动操作 |
| `harness` | Embodied agent harnesses, hierarchical planning and skill orchestration | 具身智能体架构、分层控制、技能调度 |
| `motor` | Whole-body control, motor experts and motion policies | 全身控制、运动专家、全身运动策略 |
| `world-control` | World models used to plan, preview or correct robot actions | 世界模型辅助规划、动作预演、预测控制 |

One matching signal requires a decision even when no twin or shared-state term occurs. Keep all matching signals per canonical ID. Check prior coverage and the latest version, particularly corrected tables and trial counts. Resolve missing evidence as `pending_verification` with a specific next check. Score verified eligible works with the same rubric and retain rejected decisions. No signal earns ranking points. Replay BodyHarness (`2612.16041v2`) as a four-signal regression case and Apexio (`2612.13810`, December 11) as a prior-coverage check.

For every edition from 2026-12-13, use the full Atom responses for the daily overlap and the rolling 21 days in cs.CV, cs.LG, cs.RO, cs.AI and cs.GR. Include the world-model and geometry alternatives above plus digital twin, shared state, persistent memory, cross-agent consistency and multi-agent video generation in the title/abstract searches. Search Chinese equivalents separately. Keep the independent listing and release checks. Never require “robot” for shared-world research.

1. Save each category/window's complete paginated query in a fresh temporary folder as `CV-daily-000.xml`, `CV-rolling-000.xml`, `CV-rolling-001.xml`, etc. Use CV, LG, RO, AI and GR with daily and rolling. Save the zero-result feed too. Keep the query URLs in discovery. Retry incomplete pages with smaller page sizes. If a required scan remains unavailable, report the gap and retain the last successful reader.
2. Run `python3 scripts/screen_world_models.py YYYY-MM-DD /path/to/feeds --peer /path/to/reference` when the peer is available, omitting the peer option otherwise. Save the resulting `screening/YYYY-MM-DD.json` alongside discovery. Review titles and full abstracts before shortening them for display. The automated flags are a minimum review set. Continue normal editorial screening beyond these flags.
3. Give every flagged canonical work a discovery decision and bilingual rationale. Include every matching channel (CV and LG use their separate world-model channels, others use arxiv). Preserve reader attribution too. Never silently drop a hit for lack of time, an unverified figure or the 20-card cap. Mark unresolved items pending_verification and prioritize them on the next run, checking prior pending IDs even after the window shifts. Check past editions, guides and reports before selecting. Reconcile by work_id on retries.
4. Run the renderer. It rejects missing scan files, incomplete counts, missing review decisions and lost channels before replacing the reader. Keep 2612.13701 as the regression case for a shared world with no robot keyword. Run `python3 -m unittest discover -s tests` after changes to screening.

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
