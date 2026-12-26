# Does feedback mention details distinctive to this story?

**A promising specificity signal missed its screen.** Counting distinctive
words shared by a critique and its story earned .800 credit for identifying
the more specific critique. Only 15 story seeds contributed, below the
[required 20](PROTOCOL.md). The lead over unrestricted word overlap was
+.100 [−.067, .267], over length +.200 [.000, .400], and over trigram
overlap +.133 [.033, .267]. Keep the other 57 seeds out of analysis.

| Signal | Specificity: right / tied / wrong | Specificity [95% range] | Correctness | Error detection |
|---|---:|---:|---:|---:|
| Distinctive shared words | 13 / 4 / 1 | .800 [.633, .933] | .587 | .658 |
| All shared words | 12 / 1 / 5 | .700 [.467, .900] | .524 | .622 |
| Feedback length | 11 / 0 / 7 | .600 [.333, .800] | .659 | .660 |
| Trigram overlap | 8 / 8 / 2 | .667 [.500, .800] | .599 | .528 |
| Constant | 0 / 18 / 0 | .500 [.500, .500] | .500 | .500 |

A distinctive word appears in the story and in at most one other
development seed's input vocabulary. This rewards quoting a rare name
even if the advice is mistaken. Of the 18 pairs rated differently on
specificity, the more specific critique rated **lower on correctness
four times**, higher 13 times and equally once. It rated lower on error
detection twice, higher 12 times and equally four times.

## Coverage and interpretation

From 58 development seeds, 79 pairs and 140 feedback items, requiring
at least three feedback tokens on both sides left 55 seeds, 75 pairs
and 132 items. Compare different generating models on the same exact
story, corruption, prompt and shot condition. No gold story is used
for scoring. Human scores are released aggregates on 0–1.

| Outcome | Items at 0 / 1 / missing | Pairs strict / tied / missing | Seeds with strict pairs |
|---|---:|---:|---:|
| Specificity | 16 / 80 / 25 | 18 / 32 / 25 | 15 |
| Correctness | 13 / 29 / 25 | 44 / 6 / 25 | 31 |
| Error detection | 21 / 39 / 25 | 32 / 18 / 25 | 24 |

Credit gives half for prediction ties, averaging within seed then equally
over seeds. Ranges use 10,000 paired seed resamples. Fourteen pairs on
12 seeds were strict on all three questions. There the distinctive-word
score earned .750, .667 and .750 respectively versus length at .583,
.667 and .750. On that subset the apparent specificity advantage does
not extend to either other question.

Trigram overlap reached zero on 71 items and one on a single item.
Word counts have no fixed upper scale endpoint. These are deterministic
lookups, not repeated grades or CWR predictions. Aggregate scores do not
identify individual annotator agreement. No revised text was compared;
this cannot show that following advice improved a story.

## Reproduction

Source: [StoryFeedback](https://github.com/google-deepmind/igen/tree/c4a89ac6d8803df461be3a306868604b340dfb96)
by [Rashkin, Clark, Huot and Lapata (ACL 2025)](https://aclanthology.org/2025.acl-long.1254/).
Put the authors' data.zip and the original
[matched plan](../storyfeedback-specificity-baselines-v1/freeze_matched_feedback_v1.py)
in the same private directory. Run `python -B design.py DIRECTORY`,
then `python -B analyze.py DIRECTORY`. The [analysis](analyze.py)
checks the prediction digest frozen at 7d7cfe1. A separate enumeration
from the original feedback file reproduced all 30 credits and pooled
counts. [All intervals and comparisons](result.json).
