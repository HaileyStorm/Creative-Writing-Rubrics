# Eontropy → CWR literary-source acquisition, 2026-12-27

This is a source-first research handoff from Eontropy's grader investigation, not a
CWR rubric release or a fitted-judge result. It contains public-source identifiers,
content digests, externally published human ratings and evaluation roles. No newly
generated Qwen4 scores, private prose, private prompts, reviewer free text,
model reasoning, or unpublished provider transcripts are included. The linked
upstream source artifacts remain authoritative; the data licenses below apply
separately from the CWR project's own license.

| Bank | Actual acquired evidence | Role |
|---|---|---|
| Shared-Character Stories | 100 rated five-sentence stories, 623 individual human assessments; 759 original stories available from source | Short-fiction auxiliary candidate, group by original story |
| Tell Me A Story | 230 distinct commissioned narratives; 177 at least 1,000 words and 41 at least 2,000 | Unrated inputs, preserve train 123 / validation 52 / test 55; no published expert comparisons |
| latkes / TMAS revisions | 578 distinct candidate text hashes, 1,040 observations across two pinned runs on the 52 TMAS validation families | **Held only**; no training, teacher calibration, or fabricated preference labels |
| BookRank / Project Gutenberg | 167 candidate metadata joins, 9 strictly verified U.S. public-domain works across 7 new author families, 420,225 cleaned words | 7 weak reader-reception candidates, 2 author-disjoint held works; popularity is not literary judgment |
| Fiction Eval | 36 standalone open-model English stories, 4,219–8,260 parsed words, ten human-rated criteria each | **Noncommercial research only**, separate from unrestricted training or release |

Only the first and last rows contain direct human literary ratings. All scales are
the native reference scales. No conversion to absolute CWR score, no human
preference inferred from an ungraded revision, and no claim of independent
professional editor validation. In Shared-Character Stories, only four perturbed
examples have a rated original and each had a higher original holistic mean.
Individual rater identities and paired-voter histories are not provided.

## Source attribution, rights and recovery

- **Shared-Character Stories** (Mori, Yamane, Ushiku and Harada, 2019,
  [paper](https://doi.org/10.1016/j.ipm.2019.03.006);
  [pinned data](https://github.com/mil-tokyo/SharedCharacterStories/tree/0ade6bfe9f97ec9b9a96852b50b9392f640cf64f)).
  Data explicitly [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/);
  source code MIT. `shared-character-cc-by-sa/` contains an adapted numeric
  projection under the same data license, including raw six evaluation dimensions
  plus sentence-emotion fields and exact source CSV row numbers. The summary
  contains original-family IDs, hashes of newline-joined five sentences, and
  means. Get original source text and free-text reviews from upstream only if
  needed; this projection deliberately excludes the reviews. Preserve attribution
  and share-alike obligations; group all alterations with their original.
- **Tell Me A Story** (Huot et al., Agents' Room, 2024,
  [paper](https://arxiv.org/abs/2410.02603);
  [pinned release and public recovery instructions](https://github.com/google-deepmind/tell_me_a_story/tree/e4910ea1d2bae82efcaf8ba9fde50ab3a419320e)).
  Copyright DeepMind Technologies Limited; dataset [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Official source releases three encrypted JSONL files and provides the public
  dataset decoding method. Manifest hashes refer to the exact decoded bytes;
  source IDs repeat across splits, while prompts and targets are uniquely hashed.
  Use split+ID or text hash; the expert preference ballots described in the paper
  are not among the released fields. Do not invent labels. Retain source splits.
- **latkes story-writing feedback** (public dataset cards in pinned manifests,
  both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Exact row
  indexes/run/stage, word counts, text hashes and SHA-pinned archive URLs allow
  recovery without committing the large response archives. Open Qwen3.8-27B
  generation locally via vLLM; no quality labels established. The 52 underlying
  prompts are TMAS validation, hence held-only. Repeated candidate text hashes
  are deduplicated and all observed references retained. A revision condition
  does not indicate that it wrote a better story.
- **BookRank OpenData** (credit [BookRank](https://openbookrank.com);
  [pinned data](https://huggingface.co/datasets/grynien/bookrank/tree/2b2180e62a49f4899330224e75e9fd7ff4bbcb5f),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), identifiers CC0).
  Source rating metadata is retained without scale conversion; it measures
  reader reception and is susceptible to popularity, language and genre bias.
  The nine verified edition records contain official Gutenberg URLs, U.S.
  public-domain statements, printed edition-year evidence, raw SHA-256,
  cleaned-body SHA-256, extraction boundaries and transformation flags. Fetch
  official text only from the specific pinned edition, verify raw digest and
  recheck U.S. rights; prior or later editions and translations can differ.
  The broader candidate roster is not a verified corpus; do not fit from it.
- **Fiction Eval** (Wang et al., [paper and ethics/rights statement](https://aclanthology.org/2025.findings-acl.1114/);
  [pinned source](https://github.com/wenqing-01/Fiction_Eval/tree/a87bcc9202b657aeb1d5e848d04f5510fc6186b5)).
  Release license explicitly [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
  `fiction-eval-cc-by-nc-research-only/` is separately licensed **noncommercial
  research only**, not covered by CWR's Apache/community commercial rights.
  The workbook's 250 English annotations are raw human rubric values; this
  projection is restricted to 36 independently generated GLM/LongWriter
  English stories (excluding 14 with existing literary titles, GPT writer,
  collaborative rewrites, authentic copyrighted texts and non-English).
  Title/member matches and exact DOCX and extracted-text digests are provided.
  Do not use in commercial training or distribute a commercial derivative
  without confirming applicable rights. Human annotators were trained readers,
  not proven professional editors. The paper's score quality controls also
  constrained ratings of award-winning works; treat as a distinct source.

## Handoff and next steps

The new banks are deliberately separate from earlier opened development
panels. Check all source and author/prompt-family overlaps before assigning
fit/calibration/held roles. Keep raw source ratings, CWR module outputs,
holistic CWR scores, preference-only decisions and deterministic metrics
separate. English prose (especially full longer narrative) is the priority.
No fitting is authorized by this handoff. Local CWR/Eontropy teams should
pull this directory when resuming; no laptop research job needs to restart.
Future independently judged, publishable numeric grade records should be
appended in separately versioned evidence packs with exact rubric provenance
and no private transcripts. Qwen4 self-grading is a distinct weak-label source,
not included here.

Still missing: large independently human-judged, same-prompt/same-generator
long-fiction comparison bank. Additional broad searches did not establish clear
reuse rights or required evidence for LiteraryTaste, gated Death of Novel(ty),
Re³/DOC, LongStoryEval, ConStory, StoryFeedback, generic large chat preference
collections, and miscellaneous Reddit-derived creative writing corpora.
Some contain useful research methods but are not eligible data by default.
No external grading, fitting or new paid calls were made while acquiring these
sources. Do not infer absence of data in the field from this bounded search.
