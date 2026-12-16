# Encoding and saved mechanics judgments: development observation

The frozen text for 19 of 51 previously scored PsychDepth stories contains C1 control characters. The other 32 do not. Across these groups the mean saved mechanics-domain share was 0.390825 and 0.891025, respectively. Mean overall CWR scores were 47.872889 and 48.973509; mean existing five-reader quality composites were 3.132632 and 2.770000 on their original scale. These are descriptive group means, not a controlled encoding experiment.

Within the eight prompts containing both kinds of story, all 52 affected/clean story pairs had a lower saved mechanics share for the affected story. Overall scores favored each group in 26 pairs. Across the five existing reader composites per pair, 162 favored the affected story, 86 favored the clean story, and 12 tied. Stories, pairs and readers are shared; these 260 comparisons are not independent observations.

A post-hoc criterion breakdown found all 19 affected stories had saved `NO` verdicts for both cleanliness and typography; the clean group had four and two `NO` verdicts respectively. An approximate, post-hoc keyword search of the saved cleanliness notes matched encoding/control-character terms in 19 of 19 affected stories and zero of 32 clean stories. This search is not a semantic review, and the model's notes are explanations rather than independent proof of a causal mechanism.

The authors' [preprocessor](https://github.com/PlusLabNLP/psychdepth/blob/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa/human_study/data_preprocessor.py#L112-L114) reads the study CSV as Latin-1 for an annotation metadata join, but selects identity and model fields rather than story text for that join. This does not determine how the stories were displayed. A bounded local comparison of these 51 frozen passages with the authors' separate [LLM](https://github.com/PlusLabNLP/psychdepth/blob/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa/data/llm_stories.csv) and [all-stories](https://github.com/PlusLabNLP/psychdepth/blob/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa/data/all_stories.csv) files found no full-text exact or NFKC-and-whitespace-normalized match under the Latin-1, Windows-1252 and UTF-8 interpretations checked, where decodable. These files do not resolve the display question; other source records or different transformations were not ruled out. The [paper](https://aclanthology.org/2024.emnlp-main.953/) describes the annotation procedure, not the exact encoding displayed for these passages.

The original texts and their alternative decodings were not rejudged for this report. The groups differ in story content; the text seen by human readers and the intended encoding are not established. Thus these results show an important possible input confound, not an estimate of the effect of correcting encoding, a validated rubric improvement, or a basis to change old scores. The later [paired encoding probe](../hbq-psychdepth-paired-encoding-v1/README.md) examined this narrower question on three selected stories; it does not establish the original reader presentation or a population effect.

`result.json` and `rationale-keywords.json` contain only aggregates. `analyze.py` and `rationale_keywords.py` reproduce them from the existing private, hash-bound project inputs; those inputs and individual texts, judgments, notes, and human ratings are not included here. The mechanics-question and rationale breakdowns were selected after seeing the initial group means. No provider call or new human rating was made for this analysis.

## What the control characters could represent

The 51 saved story fields reproduce the corresponding retained source CSV
bytes when their Latin-1 conversion is reversed. The 19 affected stories
contain 52 characters in the C1 control range. If those source bytes are
instead decoded using Windows-1252, all 52 map to typographic punctuation:
21 right single quotation marks, two left and three right double quotation
marks, 13 en dashes and 13 em dashes. These are character counts, not 52
independent stories or judgment errors.

This makes a decoding mismatch a concrete possible explanation for the
mechanics findings; it does not establish the intended source encoding,
the text displayed to human readers, or what a model would have decided on
all corrected passages. The three-story paired probe remains the direct
model evidence. Historical inputs and scores remain unchanged.

[Aggregate](byte-categories-v1.json). With the separately retained private
inputs, run `python -B byte_categories_v1.py --visual-root <visual-root>
--output <new-output.json>` to verify the source fields and reproduce the
counts; the script does not emit stories, judgments or ratings.

## Hypothetical two-verdict sensitivity

As a post-result sensitivity, `two-verdict-sensitivity.py` changes the saved cleanliness and typography verdicts from NO to YES only for the 19 C1-containing stories, keeping every other saved verdict and penalty fixed. The calculation uses rounded saved report values and does not assert that either verdict should have been YES. It increases affected scores by 1.666667 to 1.923077 points, reverses five of 110 within-prompt pair directions, and changes equal-prompt agreement with the existing reader composites from 0.545667 to 0.551667. Among 52 pairs with one affected and one clean story, the hypothetical scores favor the affected story in 31 and the clean story in 21. No hypothetical score gap lies within 0.0002 points; the computation remains limited by the recorded rounded values.

This is neither a re-evaluation of corrected text nor an estimate of the effect of encoding. The two-verdict assumption was chosen after the original results; the human reader presentation is unknown, and stories, pairs and readers are dependent. It does not establish improvement or justify altering any historical result. The supplementary JSON contains only aggregates and can be reproduced from the existing private inputs; a separate recount from saved domain totals reproduced the pair directions.
