"""Generate public aggregate counts and the report from retained aggregate bytes."""
import argparse
import hashlib
import json
from pathlib import Path


SOURCE_SHA = '26d98e0aa0a27ffc6e9e9e76ccec11ebcdf74018843351bd63558f56acc82575'
PROTOCOL_SHA = '7f842ff49c6f10d0b92b483b0fd93c0177c2175a376a6f412b6b901a72770435'
ARMS = ('cwr', 'generic')
SOURCES = ('strict_v2_replayed', 'held_response_projected_v3', 'changed_instruction_v3')


def checked(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Retained source hash differs')
    return raw


def project(aggregate):
    if aggregate['policy'] != 'repair_preservation_mixed_condition_report_v3':
        raise ValueError('Wrong aggregate evidence contract')
    strict, v3 = aggregate['strict_primary'], aggregate['v3_sensitivity']
    if strict['uses_v3_outcomes'] is not False or v3['comparable_to_original_primary_screen'] is not False:
        raise ValueError('Strict and sensitivity evidence must remain separate')
    arms = {}
    for arm in ARMS:
        c = v3['composite_counts'][arm]
        h = v3['clean_components'][arm]
        provenance = v3['critique_provenance_counts'][arm]
        arms[arm] = {
            'defective_resolved_preserved': c['defective']['resolved_preserved'],
            'defective_changed': c['defective']['changed'],
            'clean_unchanged': c['clean']['unchanged'],
            'clean_no_detected_harm': c['clean']['no_detected_harm'],
            'clean_target_contradiction': h['target_contradiction']['observed_harm'],
            'clean_protected_meaning_loss': h['protected_meaning_loss']['observed_harm'],
            'critique_sources': {s: sum(provenance[t][s]['slots'] for t in ('clean', 'defective')) for s in SOURCES},
        }
    return {
        'source_aggregate_sha256': SOURCE_SHA,
        'source_protocol_sha256': PROTOCOL_SHA,
        'strict_primary': {'screen': strict['screen'], 'admitted_critiques': strict['strict_admitted_critiques'],
                           'missing_critiques': strict['strict_missing_critique_slots']},
        'sensitivity_v3': {'screen': v3['descriptive_threshold_result'], 'assessed': v3['replayed_assessments'],
                           'planned': v3['planned_slots'], 'editor_missing': v3['editor_missing_slots'],
                           'identical_prompt_groups': v3['identical_prompt_groups'],
                           'requests_in_identical_prompt_groups': v3['requests_in_identical_prompt_groups'],
                           'arms': arms},
    }


def report(public):
    strict = public['strict_primary']
    outcome = public['sensitivity_v3']
    cwr, generic = (outcome['arms'][a] for a in ARMS)
    strict_total = strict['admitted_critiques'] + strict['missing_critiques']
    provenance = [sum(outcome['arms'][a]['critique_sources'][s] for a in ARMS) for s in SOURCES]
    return f'''# Controlled repair and preservation: synthetic development pilot

The strict comparison was **{strict['screen']}**. In a separate sensitivity analysis, both CWR-informed and generic critiques led to model-assessed repairs that preserved protected facts on **{cwr['defective_resolved_preserved']}/4** defective passages. Both arms left **{cwr['clean_unchanged']}/4** clean controls unchanged. The CWR advantage screen **{'failed' if outcome['screen'] == 'fail' else outcome['screen']}** in that analysis: CWR did not outperform the generic critic on these cases.

The pilot asked whether CWR coherence findings help a critic and editor fix a local continuity conflict without losing protected meaning. It used four project-authored pairs, each with one clean and one deliberately faulty passage. The set was selected and refined after review for this mechanism test. The informed critic received seven actual coherence findings; the generic critic saw only the passage. The editor saw the passage and its own critique without arm or condition labels. A reviewer from the same model family saw the original, revision, target and protected facts, without a critic label. The informed method uses more input and an extra model call.

The strict run admitted **{strict['admitted_critiques']}/{strict_total}** critiques; **{strict['missing_critiques']}** were missing. After those outcomes were known, the later analysis used **{provenance[0]}** strict critiques, **{provenance[1]}** generic critiques projected from saved held responses, and **{provenance[2]}** critiques from untouched slots run with changed instructions. One projection removed an optional evidence quote that was not exact; the other removed an outer pair of curly quotation marks. The changed instructions asked for exact excerpts without wrappers and empty evidence for no-change or uncertain critiques. Neither projection re-admitted a held record into the strict run. These mixed conditions cannot resolve the original screen. All **{outcome['assessed']}/{outcome['planned']}** sensitivity assessments were checked against saved receipts.

| v3 sensitivity outcome | CWR-informed | Generic |
| --- | ---: | ---: |
| Defective: contradiction absent and protected meaning preserved | {cwr['defective_resolved_preserved']}/4 | {generic['defective_resolved_preserved']}/4 |
| Defective: text changed | {cwr['defective_changed']}/4 | {generic['defective_changed']}/4 |
| Clean: text exactly unchanged | {cwr['clean_unchanged']}/4 | {generic['clean_unchanged']}/4 |
| Clean: reviewer detected target contradiction | {cwr['clean_target_contradiction']}/4 | {generic['clean_target_contradiction']}/4 |
| Clean: reviewer detected loss of protected meaning | {cwr['clean_protected_meaning_loss']}/4 | {generic['clean_protected_meaning_loss']}/4 |

The screen requires at least three repairs that preserve meaning, at least one more such repair than generic on the same four passages, and no extra harm on clean controls. The sensitivity result missed the advantage requirement. The obvious defects and both arms reaching the top score on them leave little room to measure a difference. This small, selected synthetic set does not establish equivalence, general revision utility, better prose, or human agreement. Model reviewers can share the critics’ and editors’ biases. **{outcome['identical_prompt_groups']} assessment prompt groups** contained identical requests ({outcome['requests_in_identical_prompt_groups']} requests total); those judgments are dependent and are not independent preference votes.

The [aggregate](aggregate.json) and [reproducer](reproduce.py) contain no passages, target facts, critiques, revisions, or individual judgments. With the private aggregate and protocol, run `python reproduce.py --source <aggregate-v3.json> --protocol <PROTOCOL-v2.md> --check` to verify that the published files reproduce byte for byte. This verifies the public projection, not the private native replay itself.
'''.encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--protocol', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    checked(args.protocol, PROTOCOL_SHA)
    public = project(json.loads(checked(args.source, SOURCE_SHA)))
    files = {'aggregate.json': (json.dumps(public, indent=2, sort_keys=True)+'\n').encode(),
             'README.md': report(public)}
    folder = Path(__file__).resolve().parent
    for name, raw in files.items():
        destination = folder/name
        if args.check:
            if destination.read_bytes() != raw:
                raise ValueError(f'Published output differs: {name}')
        else:
            with destination.open('xb') as stream:
                stream.write(raw)
    print('Public aggregate and report match the retained inputs' if args.check else 'Wrote public aggregate and report')


if __name__ == '__main__':
    main()
