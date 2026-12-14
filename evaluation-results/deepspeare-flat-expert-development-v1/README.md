# Flat-poetry expert comparison: availability result

In this 12-excerpt development study, the frozen CWR comparison produced
**no eligible overall scores**. All 12 saved CWR reports were provisional;
their weighted coverage ranged from 0.4768 to 0.7625. The matched direct
evaluator produced 12 admitted responses. Consequently, neither readability
nor emotion had any pairs with both methods available, and the study cannot
establish which method better agrees with the expert.

The 12 cases had 95 planned CWR criterion positions each. All 1,140 states
were admitted; 413 were `CANNOT_ASSESS`. A separate fixed-verdict ladder
projection was recorded for all 12 cases and changed no threshold states; it
produced no eligible paired scalar. This does not show that changing the
ladder would solve the coverage problem, or that the missing assessments were
caused by any one feature of the inputs.

A post-hoc diagnosis found that 230 of the 413 `CANNOT_ASSESS` states belonged to the task-context and form domains. Recomputing coverage after hypothetically removing both domains still left most excerpts below the original 0.88 threshold. This is arithmetic on the same saved verdicts: it is not a new model run, a valid replacement score, or proof of the reason for any judgment. Removing domains also changes what the score would mean. `python coverage_diagnostic.py PRIVATE_FREEZE.json PRIVATE_COMPILED_BUNDLE.json` reproduces these aggregate findings from the pinned private inputs without opening expert ratings.

The comparison used a fixed selection from the [Deep-speare expert release](https://github.com/jhlau/deepspeare/blob/08bd93ee5b023f6097261a51845929deb86296cd/evaluation_annotation/README.md).
The [study paper](https://aclanthology.org/P18-1181.pdf) describes one
literature professor who was also a coauthor, rather than an expert panel.
Both methods received the same flattened excerpt text. The expert's actual
display and line breaks are not established, and meter and rhyme were not
treated as measurable reference comparisons. Four selected excerpts matched
public supplement examples; other prior exposure and model training are
unknown. This small, dependent development sample is not independent human
validation, a population estimate, or grounds to promote a candidate.

The primary comparison froze the predictions before opening the selected
expert readability and emotion values. It retained 52 strict readability
pairs and 47 strict emotion pairs, but zero pairs had eligible predictions
from both methods. The absence of common pairs is not an estimate of either
method's relative accuracy. A prespecified sensitivity excluded the four
known public-example matches; it likewise cannot supply a CWR-versus-direct
comparison when no CWR scalar is eligible.

The local original worker reported 108 starts and was joined successfully.
Saved evidence was checked offline; the transcribed join summary and local
receipts do not independently authenticate provider identity or remote
settlement. No poems, individual ratings, verdicts or predictions are
published here.

[aggregate.json](aggregate.json) contains the counts above. To regenerate it
from the retained private primary analysis and candidate freeze, run
`python project.py PRIVATE_PRIMARY.json PRIVATE_CANDIDATE.json`. The projector
checks both saved SHA-256 commitments; it does not reproduce the private
reference join or authenticate the original provider. Those inputs are not
included in this repository.
