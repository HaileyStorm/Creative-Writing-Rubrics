# Matched TTCW prompt-calibration development comparison

Four selected synthetic development stories were each evaluated once with the original
TTCW judging instructions and once with a calibration paragraph. The same
story, 14-criterion schema and local admission were used within each pair.
The order alternated across stories; it was not randomized. These examples were
selected after earlier development work and are not human-labeled test data.

All eight saved responses passed local admission and receipt re-verification.
Across the 56 matched criterion positions, 52 retained the same four-state
verdict. Four changed:

| Criterion | Original → calibrated | Number of stories |
| --- | --- | ---: |
| 09, cliché/originality | Cannot assess → yes | 2 |
| 12, subtext | Cannot assess → yes | 1 |
| 13, sensory setting | No → yes | 1 |

Criterion 11, the predicted distinct reader takeaway, was unchanged on all
four stories. The interrupted example remained cannot-assess on criteria 09
and 11 in both arms, but changed on criterion 12. The two criterion-09 changes
were accompanied by explanations distinguishing familiar motifs from clearly
exhausted treatment. The text alone does not establish which verdict is right:
reducing abstention can mean either useful judgment or unwarranted confidence.

These are one-off judgments on four synthetic examples with correlated
criteria and no randomized repeated trials. They do not establish accuracy,
repeatability, human alignment, a population effect, or a reason to promote
the calibration. The model-facing conditions differ in their instruction
paragraph, and the original process exit was unavailable even though all eight
saved response receipts were independently checked. No human reference ratings
were used.

An independent agent, shown the stories and original criteria without either
saved set of verdicts, agreed with the calibrated arm on all four criterion-09
judgments and with the original arm on two. On criterion 11 it agreed with
both arms on three of four; its differing NO was low-confidence while both
arms abstained. All eight cited text fragments appeared in the pinned inputs.
The agent also saw the stories' design notes; prior model exposure and error
independence are unknown. This single post-result agent review is not a human
reference, a measure of accuracy, or independent confirmation.

`calibration-matched-summary-v1.json` contains the aggregate transition table.
`analyze_saved_calibration_v1.py` reproduces it from the separately retained
private request manifests and verified responses when those inputs are made
available in their original directory structure. This publication does not
include the story text, individual outputs, prompts, or credentials. The
source commitments in the aggregate identify those retained inputs; they do
not make the private inputs public or establish external reproducibility by
themselves.
