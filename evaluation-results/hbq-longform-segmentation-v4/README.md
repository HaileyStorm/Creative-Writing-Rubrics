# Long-form chapter boundary check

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
