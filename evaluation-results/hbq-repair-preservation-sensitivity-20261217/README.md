# Controlled repair and preservation: synthetic development pilot

The strict comparison was **indeterminate**. In a separate sensitivity analysis, both CWR-informed and generic critiques led to model-assessed repairs that preserved protected facts on **4/4** defective passages. Both arms left **4/4** clean controls unchanged. The CWR advantage screen **failed** in that analysis: CWR did not outperform the generic critic on these cases.

The pilot asked whether CWR coherence findings help a critic and editor fix a local continuity conflict without losing protected meaning. It used four project-authored pairs, each with one clean and one deliberately faulty passage. The set was selected and refined after review for this mechanism test. The informed critic received seven actual coherence findings; the generic critic saw only the passage. The editor saw the passage and its own critique without arm or condition labels. A reviewer from the same model family saw the original, revision, target and protected facts, without a critic label. The informed method uses more input and an extra model call.

The strict run admitted **5/16** critiques; **11** were missing. After those outcomes were known, the later analysis used **5** strict critiques, **2** generic critiques projected from saved held responses, and **9** critiques from untouched slots run with changed instructions. One projection removed an optional evidence quote that was not exact; the other removed an outer pair of curly quotation marks. The changed instructions asked for exact excerpts without wrappers and empty evidence for no-change or uncertain critiques. Neither projection re-admitted a held record into the strict run. These mixed conditions cannot resolve the original screen. All **16/16** sensitivity assessments were checked against saved receipts.

| v3 sensitivity outcome | CWR-informed | Generic |
| --- | ---: | ---: |
| Defective: contradiction absent and protected meaning preserved | 4/4 | 4/4 |
| Defective: text changed | 4/4 | 4/4 |
| Clean: text exactly unchanged | 4/4 | 4/4 |
| Clean: reviewer detected target contradiction | 0/4 | 0/4 |
| Clean: reviewer detected loss of protected meaning | 0/4 | 0/4 |

The screen requires at least three repairs that preserve meaning, at least one more such repair than generic on the same four passages, and no extra harm on clean controls. The sensitivity result missed the advantage requirement. The obvious defects and both arms reaching the top score on them leave little room to measure a difference. This small, selected synthetic set does not establish equivalence, general revision utility, better prose, or human agreement. Model reviewers can share the critics’ and editors’ biases. **5 assessment prompt groups** contained identical requests (10 requests total); those judgments are dependent and are not independent preference votes.

The [aggregate](aggregate.json) and [reproducer](reproduce.py) contain no passages, target facts, critiques, revisions, or individual judgments. With the private aggregate and protocol, run `python reproduce.py --source <aggregate-v3.json> --protocol <PROTOCOL-v2.md> --check` to verify that the published files reproduce byte for byte. This verifies the public projection, not the private native replay itself.
