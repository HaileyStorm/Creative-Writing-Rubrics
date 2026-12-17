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
