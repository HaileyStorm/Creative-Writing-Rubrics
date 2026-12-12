# Whole-novel development preparation: Otherwise Phyllis

This package describes a prepared book input and a provider-free plan. It is
not a completed model evaluation, a human-alignment result or a release claim.

Meredith Nicholson's 1913 *Otherwise Phyllis* is available as [Project
Gutenberg ebook 28017](https://www.gutenberg.org/ebooks/28017), identified there
as public domain in the United States. A previously selected Chicago-corpus
metadata lead matches this title, author and year. This is a work-level match,
not proof that the ebook is the exact edition represented by any reception
record, that the record has a usable rating, or that its data can be reused.
The corpus documents Goodreads values as title-level reception measures; they
are not direct expert judgments of the individual chapters. See the
[corpus field documentation](https://github.com/centre-for-humanities-computing/chicago_corpus/blob/main/data/corpus_description.md).
No reference rating was read for this preparation.

The input starts with chapter I and ends at the explicit `THE END` marker
after chapter XXVII. It omits front matter, publisher advertisements,
transcriber's notes and the Gutenberg license footer. The recorded source
contains a 27-chapter contents list, the body has those 27 chapter headings,
and the actual version-7 segmenter found exactly those boundaries and
reconstructed the body. The body is 737,590 UTF-8 bytes and approximately
132,088 whitespace-delimited words. This supports the stated scope of the
selected digital edition; it does not prove textual identity to other editions.

Before opening reception outcomes, the plan fixed five local chapter ordinals:
1, 7, 14, 20 and 27. The global workflow is configured for the complete body,
but local diagnostics cover only these five chapters. With an empty development
task contract, `prose.novel` globally and `prose.long_form` locally, the actual
CLI dry run planned 221 global and 1,060 local criterion positions in 109
first-pass binary batches. Routing, map and synthesis are additional
structured stages. These counts are planning geometry, not provider contacts,
completed verdicts or proof that the model can accept the full context. The
empty contract is not an author's brief.

A separate six-dimension compact comparator was prepared with the same body
directly in its 738,747-byte prompt. It is a descriptive baseline, not a
validated strong competitor; CWR's long-form workflow uses different generated
context and sampled chapter diagnostics. Neither model was called. Real token
count, model context acceptance, source-edition matching, rating availability
and possible prior model exposure remain unknown. This is development material,
not unused independent confirmation.

## Reproduce the body extraction

Download the recorded Gutenberg plain-text edition separately and check its
SHA-256 against `summary.json`. Then run:

```text
python extract_body.py --source <gutenberg-plain-text> --output <new-body-file>
```

The script checks the exact source hash, 27 ordered chapter headings, the
ending and its following publisher marker, and the extracted body hash. It
creates a new file without overwriting. The actual dry run and comparator
preparation used locally retained inputs and the CWR revision recorded in the
summary; the text, individual ratings and private metadata are not included
in this package. The initial dry run stopped before contact because its local
Codex-home setting was missing; the corrected dry run reused identical input
bytes. No provider, held request or existing scheduled job was changed.
