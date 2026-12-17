"""Reproduce the public, aggregate-only Plot-guided sensitivity report."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


AGGREGATE_SHA = '5c66dc4fca6dabff61e90e5ab0c1a1aba45adb04fd0c44ef275bf8c2ba86dae3'
REPORT_SHA = 'c2ea388671b2af7f7e0fb7bb60f460489b8d8f9cc388cc3a2c74e525d46e3e68'
METHODS = ('direct', 'direct_then_local', 'direct_then_full', 'leave_worker_out_peer')
COUNTS = ('agree', 'tie', 'oppose')
STRATA = {'other_four':'same_worker_other_four', 'common_peers':'same_worker_common_other_workers'}


def checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError('Retained input differs: '+path.name)
    return data


def partition(counts):
    return {key:counts.get(key, 0) for key in COUNTS}


def credit(counts, total):
    if sum(counts.values()) != total or any(type(x) is not int or x < 0 for x in counts.values()):
        raise ValueError('Partition does not cover its strict slots')
    return Fraction(2*counts['agree']+counts['tie'], 2*total)


def project(raw):
    if raw['policy'] != 'plotguided_followup_same_worker_sensitivity_v1':
        raise ValueError('Unexpected sensitivity source policy')
    result = {'private_aggregate_sha256':AGGREGATE_SHA, 'private_report_sha256':REPORT_SHA,
              'stories':raw['selected_cases'], 'ratings':raw['selected_rating_count'],
              'readers':raw['workers_in_selected_ratings'], 'possible_story_pairs':raw['story_pairs'],
              'original_local_screen':raw['prespecified_local_screen'], 'strata':{}}
    original = raw['reproduced_published_mean']
    result['original_reader_mean'] = {'strict_pairs':original['strict_pairs'], 'tied_pairs':original['tied_pairs'],
        'direct':str(credit(partition(original['methods']['direct']), original['strict_pairs'])),
        'direct_then_local':str(credit(partition(original['methods']['direct_then_local']), original['strict_pairs'])),
        'direct_then_length':str(credit(partition(original['methods']['direct_then_longer']), original['strict_pairs']))}
    for label,key in STRATA.items():
        row = raw[key]
        n = row['strict_co_rated_slots']
        available = {'strict_slots':n, 'tied_slots':row['tied_co_rated_slots'],
            'excluded_peer_slots':row['slots_without_eligible_peer_set'], 'distinct_strict_pairs':row['distinct_pairs_with_strict_eligible_slot'],
            'readers_with_pairs':row['workers_with_any_slot'], 'readers_with_strict_pairs':row['workers_with_strict_slots'],
            'mean_common_peer_count_on_strict_slots':row['average_common_peer_count_on_strict_slots']['exact'], 'methods':{}}
        for method in METHODS:
            data = row['methods'][method]
            counts = partition(data)
            pooled = credit(counts,n)
            equal = Fraction(data['equal_worker_credit']['exact'])
            if pooled != Fraction(data['pooled_credit']['exact']) or not 0 <= equal <= 1:
                raise ValueError('Method credit differs from the retained counts')
            available['methods'][method] = {**counts,'pooled_slot_credit':str(pooled),'equal_reader_credit':str(equal)}
        available['direct_tie_partition'] = {m:partition(row['direct_tie_partition'][m]) for m in METHODS[1:3]}
        if any(sum(c.values()) != available['methods']['direct']['tie'] for c in available['direct_tie_partition'].values()):
            raise ValueError('Direct ties do not match the tie-break partitions')
        result['strata'][label] = available
    return result


def decimal(fraction, signed=False):
    return format(float(Fraction(fraction)), '+.4f' if signed else '.4f')


def report(projected):
    strata = projected['strata']
    base, common = strata['other_four'],strata['common_peers']
    original = projected['original_reader_mean']
    diff = Fraction(original['direct_then_local'])-Fraction(original['direct'])
    lines = []
    for label,data in (('Other four ratings per story',base),('Same other readers for both stories',common)):
        for weight,name in (('equal_reader_credit','equal reader'),('pooled_slot_credit','pooled slot')):
            values = ' | '.join(decimal(data['methods'][method][weight]) for method in METHODS)
            lines.append(f"| {label}, {name} | {data['strict_slots']:,} / {data['tied_slots']:,} | {values} |")
    table = '\n'.join(lines)
    methods = base['methods']
    gains = [decimal(Fraction(methods[m]['equal_reader_credit'])-Fraction(methods['direct']['equal_reader_credit']), True)
             for m in METHODS[1:3]]
    part = [' / '.join(str(base['direct_tie_partition'][m][k]) for k in COUNTS) for m in METHODS[1:3]]
    return f'''# Plot-guided second 40: same-reader sensitivity

On the same {projected['stories']} stories, both CWR tie-breaks improved the direct plausibility judge’s ordering agreement with individual readers who rated both stories. With equal weight per reader, the local-sequence tie-break gained **{gains[0]}** and the full seven-leaf confidence projection **{gains[1]}**. This was a retrospective comparison. The original prespecified local-sequence screen remains failed.

The primary sensitivity uses **{base['strict_slots']:,} strict and {base['tied_slots']:,} tied reader–pair slots** across {base['distinct_strict_pairs']} distinct story pairs with a strict slot. Each slot is one reader rating both stories in a pair. Of {projected['readers']} readers who supplied the {projected['ratings']} selected ratings, {base['readers_with_pairs']} co-rated at least one pair and **{base['readers_with_strict_pairs']}** supplied a strict slot. Agreement earns 1, a method tie earns ½, and reversal earns 0; reference ties are excluded. Equal-reader weighting averages per-reader credit; pooled-slot weighting gives every strict slot the same weight.

| Peer set and weighting | Strict / tied reference slots | Direct | Then local | Then full | Peer mean |
| --- | ---: | ---: | ---: | ---: | ---: |
{table}

The peer comparison ranks stories by their other readers’ mean ratings, excluding the focal reader. The other four readers per story can differ. The common-peer estimate uses only readers who rated both stories after excluding the focal reader; it drops {common['excluded_peer_slots']} co-rated slots and can rely on just one other reader. Both tie-breaks trail the other-four peer estimate with equal-reader weighting and exceed it with pooled-slot weighting. Both exceed the common-peer estimate under either weighting. These comparisons depend on peer matching and weighting; the peer mean is neither a human ceiling nor evidence that a model is superior to humans.

Both rules preserve strict direct judgments. Among {methods['direct']['tie']} direct ties on strict reference slots, local yields {part[0]} and full yields {part[1]} (agree / tie / oppose). The added correct orders therefore come with added reversals.

The [original reader-mean study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/622ecb90c0e94ecfbabe8bc0e26d781089a20666/evaluation-results/hbq-plotguided-local-followup-20261216) used {original['strict_pairs']} strict story pairs ({original['tied_pairs']} reference ties excluded). The local tie-break scored {decimal(original['direct_then_local'])} versus {decimal(original['direct'])} direct, a gain of {decimal(diff,True)}, below its required +0.03 even though it exceeded the length tie-break control. That screen used reader means, a different comparison unit. The full tie-break was a comparator, not the preselected candidate.

The sensitivity reuses the already-opened second 40-story panel, the same frozen model judgments, and the same selected human answers. Stories, focal readers, peer ratings and repeated pair slots are dependent. These are descriptive estimates, with no population interval, calibrated-probability claim, independent confirmation or basis to promote a rubric.

[Aggregate](aggregate.json) · [Reproducer](reproduce.py). The package has no individual reader IDs, scores, stories or predictions. With the retained aggregate and report, run `python reproduce.py --source <aggregate-v1.json> --record <REPORT.md> --check` to verify the published projection byte for byte. This does not recount the private raw ratings.
'''.encode('utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--record',type=Path,required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args = ap.parse_args()
    checked(args.record,REPORT_SHA)
    projected = project(json.loads(checked(args.source,AGGREGATE_SHA)))
    folder = Path(__file__).resolve().parent
    for name,raw in (('README.md',report(projected)),('aggregate.json',(json.dumps(projected,indent=2,sort_keys=True)+'\n').encode())):
        f = folder/name
        if args.check:
            if f.read_bytes() != raw:
                raise ValueError('Public output differs: '+name)
        else:
            with f.open('xb') as stream:
                stream.write(raw)
    print('Public files reproduce byte for byte' if args.check else 'Wrote public aggregate and report')


if __name__ == '__main__':
    main()
