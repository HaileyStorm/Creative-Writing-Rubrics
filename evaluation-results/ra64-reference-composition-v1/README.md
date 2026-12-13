# RA64: sensitivity to saved research-assistant ratings

The historical 38-leaf CWR score led the three saved comparator scores on
this selected creativity panel for every allowed choice of one of two
saved research-assistant ratings per story. How far it led changed
substantially. The saved CWR candidate did not improve consistently.

The comparison used all five saved methods on 64 distinct, already-opened
frozen story records, not verified unique prose. The eight strata cross
four source cues with the two historical splits and mix author classes.
Of 224 within-stratum pairs, 194 had strictly ordered creativity means and
30 were tied. Of the 194, 69 remained directionally stable under every
saved rating choice, 32 could reverse, and 119 could tie; 26 can both
reverse and tie under different choices.

| Historical method or contrast | Creativity pair credit |
| --- | ---: |
| CWR, two-rating mean | .6771 |
| Saved CWR candidate, two-rating mean | .6773 |
| Claude 3.5 Sonnet, two-rating mean | .3186 |
| Gemini 1.5 Pro, two-rating mean | .3353 |
| GPT-4o, two-rating mean | .2728 |
| CWR minus Claude, one-rating choice range | +.0975 to +.4664 |
| CWR minus Gemini, one-rating choice range | +.1035 to +.4269 |
| CWR minus GPT-4o, one-rating choice range | +.1630 to +.4666 |
| Saved candidate minus CWR, one-rating choice range | −.0102 to +.0052 |

The table gives each nonempty stratum equal weight. Each allowed
assignment selects one saved rating per story and reuses it for every
pair involving that story. The 194 strict mean pairs stay fixed.
Correct directions receive one point; wrong directions receive zero;
a tie from the prediction or the perturbed reference receives half a
point. The analysis enumerated all 256 assignments per eight-record
stratum, then combined minima and maxima using fixed stratum weights.
Different comparisons or axes may attain extremes at different
assignments. A separate direct-credit calculation reproduced all eight
primary ranges across the two weightings using the
same retained input selector. The aggregate includes pooled sensitivity
and the three secondary axes (originality, surprise, value).

This is a retrospective comparison of previously opened ratings and
historical scores. The comparator judgments come from different
contexts, use different constructs and score scales, and differ in how
finely they can resolve ties. CWR uses its saved overall score on each
axis; the author models use their matching axis scores. The candidate
reuses CWR verdicts. The source keys do not authenticate raters, and one
of the two keys may vary by story. Pairs share stories, cues and possible
raters. The ranges are exact for the specified choices; they do not
estimate statistical uncertainty, independent-panel performance,
general method superiority, prospective confirmation, or a promotion
criterion. No new provider request or human judgment was made.

[aggregate.json](aggregate.json) contains the rounded public aggregate;
it excludes story IDs, prose, individual ratings, rater keys, and
subgroup results. The portable standard-library projector verifies the
exact retained private aggregate by SHA-256 before reading its fields.
With access to that aggregate, run:

```
python project_aggregate.py /path/to/retained-result.json
```

The projector writes UTF-8 JSON to standard output. It reproduces the
public projection, not the historical grading or the source-level
analysis.
