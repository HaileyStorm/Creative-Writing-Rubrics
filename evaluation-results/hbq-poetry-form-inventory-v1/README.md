# A poetry-form source for CWR diagnostics

The public-domain subset released with [Sonnet or Not, Bot?](https://aclanthology.org/2024.findings-emnlp.914/) contains 1,453 poem rows with institutional form labels. The exact released texts contain 1,361 unique byte-identical text values; 92 groups occur twice. Form labels may overlap and are not exhaustive negative labels or human ratings of literary quality.

Among 585 rows labeled sonnet, all with distinct exact text values, 507 contain exactly 14 nonblank lines in the released `poem_text` field and 78 contain a different count. This is a count of the released strings, not an adjudication of poetic lineation or institutional labels. Some entries contain multiple versions, and rendering or transcription can affect the count.

The CWR sonnet module's fourteen-line question is a hard gate when active, while its wording permits an explicitly licensed variant. The [Poetry Foundation's sonnet glossary](https://www.poetryfoundation.org/education/glossary/Sonnet) describes both shortened and stretched variations. Therefore the source is useful for examining whether a selected task and variant are represented accurately; a non-14-line source row alone is not proof that a gate or judgment is wrong. No CWR judgment was run for this inventory, and these form tags do not establish expert quality alignment. Public poem exposure and possible model memorization also prevent an unseen-data claim.

## Reproduce

Obtain `data/poetry-evaluation_public-domain-poems.csv` from [the authors' pinned revision](https://github.com/maria-antoniak/poetry-eval/tree/d0e99a095ad793f20659d646b0d8f238f51005df). Its SHA-256 is `0561f52eafd63257639a0307098a3455e97799574a637f10b3c024bf45efd9dc`. Run `python form_inventory_v1.py <path-to-source.csv>`; the script checks that hash and outputs only aggregate counts. It counts nonblank Python `splitlines` entries, not verified verse lines. The authors identify the released poems as public-domain; this repository does not redistribute the source CSV, and the rights in annotations or specific editions should not be assumed from that description.
