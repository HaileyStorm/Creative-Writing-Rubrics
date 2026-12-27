# Can punctuation and phrasing predict perceived style?

Freeze before computing these features. Exposed corpus 3 only, after
seeing the character-trigram baseline. Use the same 56 texts, 1,680
ordered triplets and 11,090 non-golden choices. No external submission,
training, additional corpus or rating collection.

Primary cadence profile: tokenize case-folded Unicode word runs with
internal straight or curly apostrophes, and individual commas, colons,
semicolons, periods, question and exclamation marks, dashes (em or en),
and line breaks. Count words since the last boundary. On punctuation
or newline record the pair (boundary type, preceding run size binned
as 0, 1–3, 4–7, 8–15, 16+), then reset. Merge colons with semicolons,
dashes together and terminal marks together. Record a nonempty final
run at end. Cosine on counts; ties half. Compare boundary counts and
run bins separately, the earlier character trigrams, word-set Jaccard,
closest word count, always second-position candidate, always first
candidate and constant tie. Check whether removing line breaks changes
strict orders, including ties. This is input sensitivity, not repeats.

Primary credit: average the fraction of matching choices per triplet,
then average across triplets. Also report pooled credit, majority
credit omitting human ties, ties and position counts, and strict
disagreements with word overlap. Resample 56 anchors with replacement
10,000 times, seed 20261210, pairing methods; report percentile ranges.
Check the same fixed methods on the six invented [voice families](../hbq-voice-preservation-v1/PROTOCOL.md)
using intended contrasts only, not model responses. Those examples were
balanced on word overlap. Do not combine these targets.

To warrant a separate test require primary ≥.55, positive lower paired
limits against trigrams, Jaccard and both position rules, and ≥8/12
intended orders. No change to CWR scoring, no claim of reader judgment
of revision benefit, and no inference about the six held-back P5 roots.
