# Long-form chapter boundary check

## Volume boundaries in Emma

On the pinned [Gutenberg 158](https://www.gutenberg.org/cache/epub/158/pg158.txt)
file below, version 9 left Volume I in front matter and Volumes II and III
at the ends of preceding chapters (units 1, 19 and 37). Opt-in version 10
starts units 2, 20 and 38 at those headings. Both return one front-matter
unit and 55 chapters, reconstructing all 933,709 bytes. The printed chapter
label remains Chapter I for all three. Run `python -B volume_check.py pg158.txt`
with the updated package to verify every chapter offset and the source hash.

A local CLI dry run selected those three units without grading. On six
retained inputs (*Emma*, *Sense and Sensibility*, *Treasure Island*,
*Phases of an Inferior Planet*, *Otherwise Phyllis* and the Joyce novel
development input), versions 2–9 reproduced the 1.4.7 wheel's complete
segmentation outputs. Only *Emma* differed between 9 and 10. This checks
input scope, not model accuracy, human reception or literary quality.

## Historical version 4 check

The version 4 segmenter was developed after a Gutenberg edition of *Sense and Sensibility* exposed a contents-list failure in version 3. This additional development check uses three other public Gutenberg plain-text editions, identified by their SHA-256 hashes in `observed.json`:

| Source edition | Body chapter headings | Matched offsets | Extra detected headings |
| --- | ---: | ---: | ---: |
| [Great Expectations, ebook 1400](https://www.gutenberg.org/cache/epub/1400/pg1400.txt) | 59 | 59 | 0 |
| [Emma, ebook 158](https://www.gutenberg.org/cache/epub/158/pg158.txt) | 55 | 55 | 0 |
| [Wuthering Heights, ebook 768](https://www.gutenberg.org/cache/epub/768/pg768.txt) | 34 | 34 | 0 |

For these exact editions, the check treats unindented Roman-numbered chapter lines as body headings and compares their character offsets with the segmenter's boundaries. It reconstructs the complete text between the Gutenberg start and end markers from the returned units. *Emma* restarts chapter numbering across volumes. The comparison was made after inspecting these source formats; it is not a randomized benchmark or proof that all headings or tables of contents are handled correctly. Front matter remains in the output and may be eligible for local evaluation, so inspect it before use. These checks do not assess literary quality or human alignment.

To reproduce, install a CWR revision with segmentation version 4, save the three linked exact source files as `pg1400.txt`, `pg158.txt`, and `pg768.txt` in one directory, and run:

```shell
python reproduce.py PATH_TO_SOURCE_DIRECTORY
```

The script verifies the saved input hashes and prints aggregate boundary and reconstruction counts; it does not print or redistribute the books. Updated upstream files may have different hashes and should be evaluated separately. The three texts remain subject to the Gutenberg terms for the user's location.

## Preparing a Gutenberg input

The full downloaded Gutenberg file also contains distribution material. On the exact *Sense and Sensibility* edition checked here, sending that complete file to the long-form workflow made the Gutenberg header part of an eligible front-matter unit and appended the Gutenberg license footer to the final chapter. The scorer does not automatically distinguish those additions from the artifact to evaluate.

For files with exactly one standard Gutenberg ebook start marker and one end marker, the optional helper creates a **new** UTF-8 file containing precisely the original bytes between those marker lines:

```shell
python extract_gutenberg_body.py pg161.txt pg161-body.txt
```

The helper refuses to overwrite an existing file or extract an ambiguous, empty or non-UTF-8 body. It prints the original and extracted SHA-256 hashes and the byte offsets so the derived input can be traced to its source. Keep the complete original file and comply with the edition's license and local terms. Marker formats that differ from the supported form require separate inspection.

On the pinned *Sense and Sensibility* file, a real provider-free long-form dry run of the extracted body retained all 50 chapter headings. The last chapter became 14,777 characters instead of 32,979 with the distribution footer. This preparation preserves all bytes between the markers, including the book's own front matter and table of contents; those can still be eligible for scoring and should be reviewed for the intended task. It does not claim to remove all non-literary content or change the segmenter's historical behavior.
