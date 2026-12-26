# Find a visual detail to inspect

Use this optional lookup when you already have an English sentence with
visual description and want a starting point for close reading. It finds
the word or words most associated with vision in a general English lexicon.
It does not decide whether an image is present or contributes to the work.

Download the original [Lancaster Sensorimotor Norms CSV](https://osf.io/download/48wsc/)
from [Lynott, Connell, Brysbaert, Brand and Carney](https://doi.org/10.3758/s13428-019-01316-z).
Keep the file as downloaded. The loader checks its exact bytes against
the study's SHA-256 and reads it locally. Load once for multiple sentences.

```python
from hbqrs import VisualAnchorLookup

lookup = VisualAnchorLookup("Lancaster_sensorimotor_norms_for_39707_words.csv")
sentence = "The red umbrella tilted."
result = lookup.locate(sentence)
print(result["matched"], result["tokens"])  # 3 of 4
for anchor in result["anchors"]:
    print(sentence[anchor["start"]:anchor["end"]])  # umbrella
```

Offsets are Python character indices in the supplied string, with an
exclusive end. Every tied maximum is returned in source order, preserving
case and spelling. The lookup uses letter sequences with internal
apostrophes, case-folds and normalizes curly apostrophes, then compares
the original `Visual.mean` values. It does not stem words or infer missing
values. An empty list means no words matched. Even a sentence with no
visual description will return an anchor if at least one word matches.

Use the surrounding phrase to check what the detail does. In the example,
the lookup points to the object; only the sentence tells you it tilted.
An anchor is not an evidence quotation that can justify a rubric verdict
on its own.

The [source-transfer study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/4c7377cc8bf7e9b14ebea915c3ec22eb23db113e/evaluation-results/vdl-visual-anchor-v1)
found .719 hit credit in mixed sentences from eight chapters of one book,
versus .668 for general sensory strength and .542 for random selection.
The test used human-marked descriptions, not ratings of literary quality.
When applied to every line of the same chapters, the lookup returned
suggestions on 897 of 916 lines. With ties sharing credit, only 35.6%
of suggestions fell inside descriptions marked by both annotators
(equal chapter weights). A returned word is a poor reason on its own
to flag a sentence as visual.
For [pictured objects in captions](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/flickr-visual-anchor-v1),
general sensory strength outperformed the visual lookup. Use the lookup
for close reading, not to identify objects in an image. It does not
alter HBQ-RS scoring or require a model call.

For [literary passages in a separate collection](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/reeve-description-v1),
the highest visual word ranked the descriptive passage above an equally
long non-description with .510 credit. Using the three strongest words
gave .522. Choose a passage before running the lookup; a high-scoring
word alone is not a reliable way to find one.
