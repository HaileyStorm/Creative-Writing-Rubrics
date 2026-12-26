# Does the sentence help recover an apt metaphor?

Development only. [Pissani & de Almeida](https://doi.org/10.3758/s13428-025-02902-0)
measured how well a two-word expression captures relevant features of
its topic. This gives a fit judgment distinct from sensory concreteness.
It does not measure a poem's overall quality or revision benefit.

Use [OSF Norms.csv](https://osf.io/download/kg6uh/) from
[project xk3j9](https://osf.io/xk3j9/), SHA-256
`9349887e8247c275d89cd74a1dc5b53ce4ad8f5b17caac5d7cdfc98f1a5ba7e0`.
The file was decoded and text, categories and structure inspected;
no rating values were interpreted for design. The paper and metadata
are public. No claim that the items are unknown to a pretrained model.

[Partition](partition.py) by connected components of case-folded
modifier and head words, including cross-position matches. Sort by
SHA-256 of sorted distinct component words joined by LF, UTF-8, no
trailing newline. Take positions 1, 3, … for development: 143 items
in 74 components. Keep the other 157 items in 74 components closed.
This does not separate morphological variants or sentence vocabulary.

[Predict](predict.py) offline with the pinned quantized
[multilingual BERT](https://huggingface.co/Xenova/bert-base-multilingual-cased/tree/17016e764a76e30ed904bc251df4510f27b7f23f).
All 143 expressions match once in their sentence. Lowercase both target
words, retain surrounding text, mask all pieces of one word at once,
average log probability over its pieces, then average over both words.
Repeat without surrounding text. Primary predictor: sentence score
minus isolated score. Round predictors to six decimals before ranking.
A positive value could reflect syntactic constraint or conventionality,
not aptness. No fitting, external inference or new labels.

Freeze predictions before converting development ratings. Primary target:
APTc (contextual aptness). Secondary: APTc minus APTi, a contrast of
means, not individual change. Compare higher values of sentence score,
isolated score, sentence word count (whitespace), and the supplied CON
and FAMc norms. The latter are human controls, not deployable methods.
Include a constant. Use exact decimal references; report ties and half
credit on strict reference pairs, counting all items equally. Also show
within-component results as a sensitivity check. Report support and
missingness. Resample 74 components with replacement 4,000 times
(seed 20261226), using multiplicity products for distinct item pairs.
Report paired percentile ranges and unsupported draws. These condition
on published means and do not measure reader or judge repeatability.

Only consider further testing if contextual lift reaches .60 on APTc,
beats each nonhuman control by .03 or more, and the paired lower limit
against isolated score exceeds zero. Report negative results. No
automatic reserve access or change to CWR.
