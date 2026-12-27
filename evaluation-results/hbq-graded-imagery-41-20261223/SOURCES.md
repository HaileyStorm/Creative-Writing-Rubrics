# Can another study confirm the graded imagery result?

**No new confirmation panel is ready from the releases checked.**
The gaps are text identity, item-level ratings and question identity.
This is an
eligibility check. No outcome comparison, prediction or recruitment.

## Mehl, Gugliano and Belfi: check text identity first

The [study](https://doi.org/10.1037/aca0000623) includes vividness
judgments. The [OSF root](https://osf.io/rhsm3/) listed a workbook
and analysis script. We checked the workbook's second sheet by subject,
type, stimulus and genre only. Out of 12,360 poetry rows, no subject
and poem key occurred twice. This sheet cannot reproduce individual
test–retest differences, even though the study used repeated stimuli.

| Pair type | Poem keys | Reader keys | Pairs | Readers in common per pair | Pairs below 20 shared readers |
|---|---:|---:|---:|---:|---:|
| Haiku | 111 | 273 | 6,105 | 13–273 | 87 |
| Sonnet | 16 | 90 | 120 | 90 | 0 |
| Across genres | 111 × 16 | 0 shared | 1,776 | 0 | 1,776 |

Every haiku reader has 40 items and every sonnet reader 16. Counting
pairs within each reader independently reproduced 212,940 haiku and
10,800 sonnet reader–pair slots. These are not independent observations.
Twenty is descriptive, not a proposed post hoc exclusion. A comparison
should separate genres and use shared readers on each pair. Different
amounts of overlap make reader resampling and support reporting necessary.

Stimulus codes run to eight characters at most. The workbook does not
supply poem bodies alongside the ratings. The [publisher supplement](https://supp.apa.org/psycarticles/supplemental/aca0000623/aca0000623_supp.html)
was listed but its document was inaccessible during this check. No
claim about its contents. Before using outcomes, verify exact stimuli,
translations, line breaks, source-use terms, overlap with previous
panels and historical exposure. Do not infer text identity from order.

## POEMetric: distinguish authorship from assessment

The [paper](https://arxiv.org/pdf/2604.03695) describes human evaluation
as well as model judging. The [repository snapshot](https://github.com/Bingru-Li/POEMetric/tree/bb0ebf8b090e91c380fc307d7705f2b7f318e122)
has a README, rule-based code and one CSV. Its 163 poem bodies are
distinct but have only 160 distinct link strings. Of 163 imagery fields,
151 are populated, all with alphabetic content; none is a standalone
decimal rating. The column name alone does not identify a human score.
The expert responses could not be joined from this release. This does
not rule out other releases. A poem URL alone is not a unique key here.

## Haiku: the third question differs across studies

The [Japanese–German comparison](https://doi.org/10.1037/aca0000497)
describes ten dimensions, with imagery vividness third. We did not
verify a public item-level linkage between ratings and the exact
Japanese and German stimuli for that study.

The [expert–novice study](https://www.sciencedirect.com/science/article/pii/S0304422X24000834)
has [public survey exports](https://osf.io/8gxsu/), but it is a
different experiment. The two export headers agree on 40 item numbers,
40 distinct graphic identifiers and all 240 item–question mappings.
The six dimensions in order are beauty, ambiguity, **interest**,
emotional valence, emotional intensity and liking. None asks about
vividness. Substituting the third field would silently change the target.

For a future beauty comparison, the matching graphic references provide
a possible join across expertise groups. They do not authenticate the
displayed pixels, transcription, response coding or participant exclusions.
No images were fetched and no respondent rows were parsed. Neither
export was used for grading or to select poems.

Run `python -B haiku_headers.py novice_cw20.csv expert_cw20.csv` on
the raw data files from that OSF project. The [script](haiku_headers.py)
checks full file hashes but parses just field names and survey labels.
The [aggregate](haiku-headers.json) contains counts, file references
and hashes only.

## Reproduction

Run `python -B eligibility.py all_data_final.xlsx POEMetric_human_poems_annotated.csv`
using the files from the two linked repositories. The [script](eligibility.py)
checks exact hashes and emits [aggregate metadata](eligibility.json).
The workbook XML is parsed in memory; no rating columns enter the
calculations. The CSV inspection checks field structure and uniqueness,
not annotation meaning. Neither source is certified unexposed.
