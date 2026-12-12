# Preparing a chapter-scoped Gutenberg text

The [basic Gutenberg-body helper](../hbq-longform-segmentation-v4/README.md#preparing-a-gutenberg-input) removes the distribution header and footer but intentionally preserves everything between the markers. Some editions put publication credits, title pages and contents there. For example, the retained [*Otherwise Phyllis*](https://www.gutenberg.org/ebooks/28017) edition contains such material before `CHAPTER I`; its front-matter unit is long enough for the current workflow to treat it as eligible for local scoring.

When the intended artifact really starts at a particular chapter or other detected heading, `extract_gutenberg_from_heading.py` creates a new UTF-8 file starting at that exact detected heading and ending before the Gutenberg end marker:

```shell
python extract_gutenberg_from_heading.py pg28017.txt selected-text.txt --heading "CHAPTER I"
```

The script uses the installed CWR version-6 segmenter, requires the supplied heading to occur exactly once among detected units, preserves the selected original bytes, and reports the source, marked body, discarded prefix and selected-output hashes and original byte range. It never overwrites an output. Inspect the source and detected headings first: this is an explicit scope choice, and it discards **everything** before the selected heading, which can include literary prologues, dedications, introductory matter or a contents list. It also excludes the Gutenberg header/footer. Do not describe the result as the complete published edition without qualifying that choice. Repeated chapter headings across volumes require a different preparation; the helper refuses an ambiguous match. Follow the edition's license and local terms.

The tool does not change segmentation defaults, prior results, the global-pass input of any existing run, or any model verdict. Its heading recognition is heuristic; it does not prove literary coverage, model accuracy or human alignment.

For the retained edition with source SHA-256 `0c07e52b465c165e630b82426e858ee150bd649aedb523dd465cfe2ddb66d993`, the selected bytes were the exact original slice `[3751, 761914)`, SHA-256 `6340e39ec46fe31269b7280c8c9bf504c979a081414ab09ae0dd84a817374e39`. The selected source reconstructed from 27 chapter units; a local CWR dry run also returned 27 units and created no workflow output. These observations apply to the inspected edition and explicit selection, not to all Gutenberg editions. No model call or human rating was involved.
