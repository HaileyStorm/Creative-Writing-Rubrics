# Synthetic focal-state diagnostic

An experimental evaluator that explicitly traces a specified focal state distinguished change from no demonstrated change in all **three** project-authored passage pairs. The existing seven-question CWR comprehensibility score tied all three. This is a small factual diagnostic, not a literary-quality test or evidence of human alignment.

| Method | Correct direction | Ties | Reverse direction | Missing pairs |
| --- | ---: | ---: | ---: | ---: |
| Explicit focal-state transition count | 3 | 0 | 0 | 0 |
| Seven-question CWR score | 0 | 3 | 0 | 0 |
| Experimental CWR confidence projection | 1 | 0 | 2 | 0 |
| Word count, longer favored | 1 | 0 | 2 | 0 |

The six passages were authored for this test. An independent agent reviewed eight anonymous passages before model judging; it found one intended unchanged example ambiguous, so that entire fourth pair was excluded. For the retained examples the reviewer agreed with the intended factual directions. It noted that one pair also differs in whether written marks accumulate, creating a shortcut besides the focal state; other lexical and length differences also remain. This was agent review, not human annotation.

The new prompt specified the focal state and asked for zero, one, or two-or-more persistent transitions plus two or three short verbatim quotations. All 12 model requests completed under the current-account Sol/high serial setup, and the saved receipts were replayed before analysis. A quotation check verified exact occurrence in the supplied passage, not whether a quotation supports the conclusion or the model actually reasoned from it. CWR and the candidate measure different things, and the candidate was told what to track; the diagnostic does not test whether it can discover a relevant focus unaided. Purposeful stasis can be effective writing, so more transitions do not imply better prose.

Three pairs cannot establish general performance, improved human judgment, calibration, revision utility, or justify promoting a rubric. The result supports a more realistic and separately evaluated state-tracking study, including cases where repetition is intentional. The [aggregate](aggregate.json) reports directional counts only; the [analysis source](analyze.py) can regenerate it with the retained private prediction and stimulus files copied beside the script. It requires their SHA-256 hashes as `--prediction-sha256` and `--stimuli-sha256`, and creates its output exclusively. The public artifact does not contain passages or individual outputs.
