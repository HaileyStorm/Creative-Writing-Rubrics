# Saved GPT-4 causal-link repeatability

The authors of [Li et al., *Interactive narratives reveal the personalizing effect of agency on episodic memory*](https://www.nature.com/articles/s41467-026-73907-2) released five GPT-4 causal-rating files for each of three related Romance story paths. We measured how often the same event pair appeared across the five saved lists, without opening the human ratings. These are historical source files, not new CWR or provider calls.

The [published prompt](https://github.com/xianNeuro/agency-personalizes-episodic-memory/blob/ab8ca901c5f9d9b0c117889db5acc180a5c2ed9e/instruct-raters/chatGPT4_prompt_rate-causal.docx) asks for event pairs rated above four on a 1–10 causal-strength scale. The saved files contain ratings 5–10. Every one of the 360 listed rows has two increasing, distinct numbers in the matching path's local event-number range. Only 91 rows have both numbers in that path's separate `event_lab` set. This supports path-local numbering but does not independently prove the historical call or mapping. No within-file duplicate directed pairs were found.

| Path | Listed pairs in the five saved files | Distinct pairs in any file | Pairs in all five | Pairs in only one | Pairwise Jaccard, min / median / max |
| --- | --- | ---: | ---: | ---: | --- |
| 4003 | 28, 24, 13, 17, 30 | 62 | 3 | 35 | 0.184 / 0.232 / 0.321 |
| 4004 | 21, 18, 40, 20, 21 | 75 | 1 | 44 | 0.083 / 0.137 / 0.267 |
| 4014 | 37, 19, 27, 23, 22 | 70 | 2 | 39 | 0.089 / 0.224 / 0.364 |

Jaccard is the intersection of two listed-pair sets divided by their union; there are ten within-path trial pairs. It treats an unlisted pair as unselected, not as a proven negative. The three paths share substantial story material; they are not independent literary works. Saved filenames and the source prompt do not establish exact sampler settings, independently authenticated requests, or whether every requested pair was considered. This is a descriptive consistency measure, not CWR repeatability, human agreement, accuracy or general model reliability. The authors' original comparison concerns event **centrality** after network construction; edge-set overlap is a different measure.

The [aggregate](gpt4-repeatability.json) and [file manifest](gpt4-comparator-manifest.json) contain no story text, individual human ratings, rationales or selected event pairs. The [reproducer](reproduce.py) verifies the file hashes and regenerates this aggregate from the public workbooks. Place the three event workbooks in an input directory and the 15 GPT workbooks in its `gpt4-comparator` subdirectory, using the names in the manifest and the [pinned source repository](https://github.com/xianNeuro/agency-personalizes-episodic-memory/tree/ab8ca901c5f9d9b0c117889db5acc180a5c2ed9e/supplement/chatGPT). Run:

```text
python reproduce.py --inputs <input-directory> --manifest gpt4-comparator-manifest.json --output <new-output.json>
```

The output path must not already exist. The event files bind the local numbering; the 15 comparator files bind the listed sets. No human-rating files are needed.

## Comparison with saved human selections

A separate [protocol](COMPARATOR-PROTOCOL-v1.md) was fixed before the human files were retrieved. On the same three paths it compares each saved GPT list with each usable human list, and each pair of usable human lists, using directed listed-pair Jaccard. One of 24 human files was excluded because it contained a self-link; five duplicate rows were collapsed in the remaining files. No person, selected pair, rationale or narrative text is published.

| Path | Human files usable / available | GPT–human comparisons | Mean GPT–human Jaccard | Human–human comparisons | Mean human–human Jaccard | Mean human / GPT list size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4003 | 9 / 9 | 45 | 0.085 | 36 | 0.173 | 79.4 / 22.4 |
| 4004 | 7 / 8 | 35 | 0.067 | 21 | 0.144 | 50.7 / 24.0 |
| 4014 | 7 / 7 | 35 | 0.093 | 21 | 0.124 | 51.1 / 25.6 |

All listed comparisons had defined Jaccards. The equal-path means are 0.082 for GPT–human and 0.147 for human–human; GPT–GPT is 0.210. The human and model lists differ in length and the instructions are not identical. The original human instructions leave link strength to judgment; the GPT prompt uses a numeric threshold. Files have compatible path-local numbering, but presentation, completed review, unique raters, the historical calls and their exact mapping are not independently authenticated. The three paths share story events, and file comparisons share lists: they are not independent trials, a human ceiling, or evidence of causal classification accuracy. Unlisted pairs are unselected, not verified negatives.

As a separate sensitivity, mean correlations of undirected event degrees for GPT–human versus human–human are 0.140 / 0.207, 0.197 / 0.246 and 0.134 / 0.056 on the three paths. These are not a reproduction of the authors' centrality analysis: their exact data processing and mappings have not been established. Full descriptive ranges, unordered Jaccards, coverage and exclusion counts are in the [aggregate](saved-list-comparison-v1.json). No CWR output or new model call is involved.

The [comparison code](compare_saved_lists.py) requires the separately retained event and GPT files, `gpt4-comparator-manifest.json`, the protocol, and the private human-file manifest and files. The [retrieval script](retrieve_human_reference.py) recreates that private human manifest from the pinned public source with `python retrieve_human_reference.py --output-dir <private-input-directory>`; keep its output and all individual files private and outside a publication checkout. Copy the protocol and GPT manifest into the input directory, then run `python compare_saved_lists.py --inputs <input-directory> --output <new-output.json>`. The output path must be new. The independent recount checked the directed Jaccard means and denominators; secondary degree correlations were reproduced by the published code but not independently recounted.

## List-length sensitivity

The preceding raw Jaccards are affected by unequal list sizes: GPT had the shorter list in 112 of 115 GPT–human comparisons. As a **post-hoc** sensitivity on the same exposed references, for each pair of lists we calculated (1) the fraction of the shorter list also selected in the longer, and (2) the fraction of the longer list selected in the shorter. Human–human pairs use the same short/long roles, rather than averaging arbitrary first/second orientations.

| Path | GPT–human: shorter overlap / longer coverage | Human–human: shorter overlap / longer coverage | Mean shorter-to-longer size ratio, GPT–human / human–human |
| --- | --- | --- | --- |
| 4003 | 0.353 / 0.108 | 0.429 / 0.232 | 0.361 / 0.577 |
| 4004 | 0.199 / 0.095 | 0.298 / 0.218 | 0.493 / 0.741 |
| 4014 | 0.265 / 0.132 | 0.301 / 0.173 | 0.566 / 0.681 |

These describe overlap, not precision and recall against ground truth: unlisted does not prove a person rejected a link. The short/long size ratios remain different across groups, and the methods' instructions differ. The [aggregate](list-length-sensitivity.json) additionally gives Jaccard divided by its maximum possible for the two observed list sizes. That quantity is 1 when the shorter list is contained in the longer, even if many longer-list links are unmatched; it is not chance correction or a causal adjustment. All comparisons reuse the same dependent lists and related paths. The [reproducer](list_length_sensitivity.py) uses the same private inputs and fixed baseline as the preceding comparison; run it with `--inputs <input-directory> --output <new-output.json>`. An independent XML recount reproduced all reported short/long and normalized summaries.
