# Can visual word ratings find descriptive passages?

**Do not use the lookup to select passages automatically.** Among 1,102
pairs of equally long passages with opposite accepted labels, the sum
of the three strongest visual words earned .522 credit. The highest
visual word alone earned .510. Across all lengths, word count alone
slightly exceeded the three-word score. The [screen](PROTOCOL.md) failed.

| Signal | Right / tied / wrong, equal length | Equal-length credit [95% range] | All lengths | Top 63 precision |
|---|---:|---:|---:|---:|
| Three visual words | 575 / 0 / 527 | .522 [.402, .644] | .690 | .952 |
| Highest visual word | 554 / 16 / 532 | .510 [.400, .618] | .646 | .861 |
| Three perceptual words | 584 / 0 / 518 | .530 [.451, .616] | .682 | .921 |
| Word count | 0 / 1,102 / 0 | .500 [.500, .500] | .693 | .910 |
| Constant | 0 / 1,102 / 0 | .500 [.500, .500] | .500 | .805 |

Credit awards half for tied predictions. Top-decile precision splits
cutoff ties proportionally and starts from a high .805 prevalence.
On equal lengths the visual sum minus peak was +.012 [−.028, .102],
and minus perceptual strength −.008 [−.069, .059]. On all 61,488
opposite-label pairs the visual sum minus length was −.004 [−.070, .063].
The visual sum reached neither 0 nor 15; peak reached 5 on 39/626
and 0 on none. These are fixed scores, not independent repeat judgments.

## What the labels support

Jonathan Reeve's [chapter](https://dissertation.jonreeve.com/03-images/ch-3-v01.html)
describes manually selected literary descriptions. His [file](https://github.com/JonathanReeve/description-detection/tree/9d037dc21753e26f780c3d56d5a880340963451a)
contains 524 accepted descriptions, 130 accepted non-descriptions and
412 rejected descriptions. Of 1,035 distinct passages, 408 lacked an
accepted label and one had contradictory accepted labels. All 504
descriptions and 122 non-descriptions remaining had vocabulary coverage;
373 and 121 respectively participated in equal-length pairs.

**Ordering matters for uncertainty.** The last three of 20 file blocks
contained 121/122 accepted non-descriptions. Of 4,000 block resamples,
38 had no equal-length pair and 37 had no unrestricted pair. Ranges
exclude undefined draws. Omitting one block at a time gave .484–.562
for the equal-length visual sum. The file does not identify books,
authors or raters. Neither this resampling nor the number of overlapping
pairs establishes precision across books.

Treating rejected descriptions as non-descriptions added 402 covered
items after grouping. On 4,610 equal-length pairs the visual sum earned
.574 [.496, .649], peak .569 and perceptual strength .508. Rejection is
not explicit acceptance of the other label. This sensitivity analysis
does not replace the primary result.

The [Oz test](../vdl-visual-anchor-v1/README.md) measured where to look
**within** a sentence already containing visual description. This new
test asks which passage is descriptive, a different task. Neither
measures whether a writer used an image effectively.

## Reproduction

[Predictions frozen at 3ba9d24](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/3ba9d246460b79e00d4ee87038c4cdcfad9ed193).
Run [freeze.py](freeze.py) and [analyze.py](analyze.py) with Reeve's
data.json and the [Lancaster CSV](https://osf.io/48wsc/) in that order.
A separate decimal recount matched all 16 nonconstant right, tied and
wrong totals. [Aggregate results and file-block support](result.json).
No additional VILD or VDL labels were opened.
