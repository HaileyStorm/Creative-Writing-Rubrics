# SNaC: Review scope when no highlight is usable

Showing the whole segment when no usable highlight was available raised mean released-mark recall from 26.74% to 85.56% across the same 17 eligible segments. It still missed some released marks on 5 segments with usable highlights. Keep a **Review whole segment** option available even when highlights are shown.

| Display | Mean marked recall (17 eligible) | Mean text shown (17 eligible) | Pooled text shown (all 24) | Characters shown (all 24) |
|---|---:|---:|---:|---:|
| Highlights only | 26.74% | 20.04% | 25.27% | 1,305 / 5,165 |
| Highlights, otherwise whole segment | 85.56% | 78.86% | 72.89% | 3,765 / 5,165 |
| Whole segment | 100.00% | 100.00% | 100.00% | 5,165 / 5,165 |

The mean columns weight segments equally. The pooled column weights Unicode code points equally; overlapping highlights count once. Whole-segment display has 100% marked recall by construction.

Fallback improved marked recall on 10 eligible segments and tied on 7 versus highlights only. It showed less text on 6 eligible segments than always showing the whole segment. The fallback branch fired on 14 of 24; one usable highlight already covered a whole segment, so fallback mode displayed the whole segment on 15.

| Reference disposition | Segments | Usable highlight | Fallback triggered |
|---|---:|---:|---:|
| Relevant released mark located | 17 | 7 | 10 |
| No relevant released mark | 5 | 2 | 3 |
| Relevant mark missing or ambiguous in segment | 2 | 1 | 1 |

A usable highlight is the union of exact, uniquely located CWR quotations on judgments of NO. If that union is empty, show **No usable highlight. Review this segment.** An exact location does not verify an error; no usable quote does not imply a clean segment.

This retrospective pilot reused already graded SNaC segments. Only 17 of 24 were eligible for recall, below the original 18-segment minimum. Released marks are incomplete; the other seven contribute only to display scope. Characters shown estimate how much text a person could be asked to review. No review time, effort, comprehension, detection quality, or new human validation was measured.

Reproduce both public files from the pinned aggregate with `python -B reproduce.py --source <aggregate-v1.json> --check`. The projection reads no segment text, individual predictions, or references.
