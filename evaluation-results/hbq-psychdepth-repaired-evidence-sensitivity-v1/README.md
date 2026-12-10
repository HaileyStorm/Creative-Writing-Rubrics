# Evidence-repair sensitivity in a short-story panel

This post-hoc analysis asks how CWR's reported scores would change if verdicts whose only evidence item was a non-verbatim quotation, subsequently converted to a summary, were instead treated as `CANNOT_ASSESS`. It is a sensitivity calculation, not a proposal to recode those verdicts or a finding that they were wrong.

The 51 selected, current-runtime short stories came from the [PsychDepth study](https://aclanthology.org/2024.emnlp-main.953/). Twelve stories contained one such sole-evidence verdict: 11 were `NO` and one was `YES`. After the saved scores were reproduced, the hypothetical recoding raised the observed score in the 11 `NO` cases and lowered it in the `YES` case. The changes ranged from -0.2489 to +0.5572 points, with a mean of +0.3622. Coverage decreased in all 12 cases; every result retained `SCORED` status. The upper bound rose in the former `NO` cases and the lower bound fell in the former `YES` case.

Across all 1,275 pairs of the 51 stories, the hypothetical reversed eight strict orderings of the rounded observed scores. One of 110 pairs sharing a premise reversed. Other pairs retained their point-score order or tie. The original verdicts and scores were not changed. For all eight reversed point-score pairs, the original reported bounds overlapped or touched, and the existing strict comparator returned `INCOMPARABLE` because the report-visible scoring contexts differed. The single same-premise reversal had the same two properties. The comparator does not independently establish full-context equivalence or semantic validity.

## Interpretation

An invalid exact quotation can still be a useful summary, and a non-verbatim match does not establish that the judgment is unsupported. The counterfactual demonstrates a consequence of excluding a judgment from the observed score; it does not establish which verdict or ordering is correct. Applicability and coverage may differ between stories. Cases and pairs are dependent, the 51-story subset and the analysis were selected after earlier outcomes were available, and the experiment does not estimate a population error rate, human alignment, or prospective policy performance. No model was queried for this calculation.

The [aggregate sensitivity](repaired-quote-uncertainty-all-v1.json), [pair-order summary](repaired-quote-pair-order-v2.json), and [comparison qualification](repaired-quote-pair-order-v3.json) contain no story text, prompts, individual reader ratings, or individual prediction records. Their SHA-256 values are respectively `eb5bfb494f21b20c5b62dd0651ae95371ce8c8a893d0c37c8045ffb0d3019384`, `9b44b798201c866b07f3154ac9b4cdf92e906c22fd47e892465d329cf97f52b0`, and `cb31763b497c3f912fa34facffb9f61ddfc41ca76af178953811c74abd22b55b`.

## Reproduction

The three scripts reproduce these aggregates from the original retained local CWR run directories and the corresponding scorer checkout. Those underlying per-story inputs and receipts are not included in this package, so the published aggregates alone do **not** permit independent reproduction or authenticate provider behavior. The scripts check their expected saved manifest and score bindings; the pair-order script also checks the scorer, registry and bundle against the first aggregate's recorded hashes. They do not alter the saved inputs.

With the retained study tree and matching CWR checkout available, set `CWR_PRIVATE_STUDY` to the study directory containing `verified-predictions` and `case-*`, and set `CWR_REPO` to that scorer checkout. Run from a new empty output directory with that checkout's Python dependencies installed:

```powershell
$env:CWR_PRIVATE_STUDY = '<retained-study-directory>'
$env:CWR_REPO = '<matching-cwr-checkout>'
python '<package-directory>/repaired_quote_uncertainty_all_v1.py'
python '<package-directory>/repaired_quote_pair_order_v2.py'
python '<package-directory>/repaired_quote_pair_order_v3.py'
```

All three scripts create output files exclusively and will not overwrite existing results. The pair-order script verifies the original retained first aggregate in the study directory; it does not substitute a newly generated file for that retained evidence. Running the adapted scripts against the retained inputs reproduced all three published aggregate hashes. That local replay does not establish provider authenticity, remote settlement, or the correctness of the original judgments.
