# Plot-outline preference pilot

This is an in-progress, 16-pair comparison using the authors' published
[DOC plot comparison data](https://github.com/facebookresearch/doc-storygen-v2#human-evaluation).
It tests the unchanged CWR coarse-outline bundle against a direct pairwise
judge and simple controls on human plot-interest judgments. These are
generated plot outlines and individual comparative ratings, not finished
stories, expert-panel consensus or a test of revision utility.

[DESIGN-v1.md](DESIGN-v1.md) was frozen before model collection and before
selected human responses were interpreted. [POSITION-CONTROLS-v1.md](POSITION-CONTROLS-v1.md)
was added after collection began, but before the selected human responses or
model predictions were examined; the published source-wide position
distribution was already known. Both documents are being published while
collection is in progress. Public Git publication did not precede launch.

No pilot results are reported here. The intended analysis freezes and
verifies the model predictions before projecting the selected human
responses. The private outlines, prompts, individual ratings and model
records are not included. This small, single-reference-per-pair pilot is
exploratory and does not by itself establish an independently confirmed
improvement or justify a change to CWR defaults.
