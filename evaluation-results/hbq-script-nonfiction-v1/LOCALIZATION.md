# Can position alone locate the edited passage?

**Yes for every nonfiction text.** Choosing the third line from the end
finds the changed block in all 16 nonfiction texts and 10 of 16 scripts.
Even perfect localization on the nonfiction fixtures cannot distinguish
reading for factual fidelity from a position rule. This does not imply
that any judge used that shortcut.

| Locator | Script hits / 16 | Nonfiction hits / 16 |
|---|---:|---:|
| Fixed offset chosen on the other seven families | 4 | 16 |
| Third line from the end, selected after inspecting positions | 10 | 16 |
| Longest line | 7 | 3 |
| Expected under a uniform single-line draw | 2.21 | 5.00 |

These are **fixture properties**, calculated without any live judgments.
The first rule chooses the offset from either end that hits the most
changed blocks in the other 14 texts of the same form. Ties prefer the
smaller offset, then counting from the start. In scripts the preferred
offset shifts when families are omitted. The longest-line rule uses the
first maximum character count, excluding printed line numbers. A position
outside the text misses. The uniform expectation sums the fraction of
changed lines per text. No fixed lookup is repeat evidence.

Compare each original with its edit as numbered by the frozen renderer.
There is one contiguous replacement per pair. A hit is any line of the
replaced block on that version. One script version and two nonfiction
versions have two such lines. In the ticket interview, the quotation and
introductory sentence share one line in both versions. The position check
cannot establish what part of the line supports an answer. It also cannot
tell whether a nearby unchanged line provides a legitimate explanation.

Run `python -B localization.py --controls` for the table. After full
verification, `python -B localization.py PROJECTION_JSON` separately compares
the first question's locator and the direct rating's locator to the
changed block, without dropping abstentions. Count hits in each pass,
hits twice, exact repeat line agreement and repeated misses on the same
line. A fully located family has four hits (two versions × two passes).
Cross these with the original decision rule. Compare each method's hit
fraction with each control using equal family weights and omit-one-family
ranges. This supplementary diagnostic was added after collection began,
before inspecting judgments. It cannot change the [frozen screen](PROTOCOL.md).
For future localization studies, vary the position of the edited passage
independently of intent and score the supporting claim separately.
