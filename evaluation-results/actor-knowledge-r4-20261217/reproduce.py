"""Reproduce the public R4 aggregate and report from pinned retained sources."""
import argparse
import hashlib
import json
from pathlib import Path


PINS = {
    'aggregate':'219f6ae256fb34ea1217b15950e29c3db60706f06b1aaea409170a9a322b9f54',
    'protocol':'fe40ffadbc1f886d171f80e27e8c0cd36034b2b4cb630edd1b53650dc9693d18',
    'r4':'92558e0a5becb5427363c6e6b08fa33eda190f37cf8f7fd55bf69adc3f550c17',
    'execution':'e4fef5aabd26ca548ad1539d32ddd5b68ae520c7598c52e2120abb7d014cd967',
}
ARMS = ('direct','candidate')
STATUSES = ('supported','premature','indeterminate')
FAMILIES = ('routing','flashback','inference','focalization')


def checked(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[pin]:
        raise ValueError('Retained source differs: '+pin)
    return raw


def take(obj, fields):
    return {k:obj[k] for k in fields}


def project(data):
    if (data['policy'] != 'actor_knowledge_r4_aggregate_v1'
            or data['source_pins']['protocol_sha256'] != PINS['protocol']
            or data['source_pins']['protocol_addendum_sha256'] != PINS['r4']
            or data['protocol_amendment_sha256'] != PINS['execution']):
        raise ValueError('Frozen study sources differ')
    terms = take(data['advancement'], ('status','full_join_bound_replay','candidate_grounded_minimum',
                                       'maximum_premature_or_indeterminate_losses','minimum_gain','observed_grounded_count_difference'))
    paired = take(data['paired'], ('planned','both_admitted','both_grounded','direct_only','tracing_only',
                                  'neither_grounded','incomplete_pair','observed_control_losses'))
    arms = {}
    for name in ARMS:
        arm = data['arms'][name]
        overall = take(arm, ('planned','admitted','status_correct','grounded_correct','held','invalid','missing'))
        by_status = {s:take(arm['by_true_status'][s], ('planned','status_correct','grounded_correct')) for s in STATUSES}
        by_family = {f:take(arm['by_family'][f], ('planned','admitted','status_correct','grounded_correct')) for f in FAMILIES}
        confusion = {s:take(arm['confusion'][s], (*STATUSES,'held','invalid','missing')) for s in STATUSES}
        if (sum(overall[k] for k in ('admitted','held','invalid','missing')) != overall['planned']
                or any(sum(x[k] for x in a.values()) != overall[k] for a in (by_status,by_family)
                       for k in ('planned','status_correct','grounded_correct'))
                or any(sum(confusion[s].values()) != by_status[s]['planned'] or confusion[s][s] != by_status[s]['status_correct']
                       for s in STATUSES)):
            raise ValueError('Arm counts do not reconcile')
        arms[name] = {**overall,'by_status':by_status,'by_family':by_family,'status_confusion':confusion}
    target = arms['candidate']['grounded_correct']
    direct = arms['direct']['grounded_correct']
    replay = take(data['original'], ('planned_slots','prefix_replayed_requests','exit_code'))
    calculated = ('indeterminate' if not terms['full_join_bound_replay'] else 'advance'
                  if target >= terms['candidate_grounded_minimum'] and target-direct >= terms['minimum_gain']
                  and paired['observed_control_losses'] <= terms['maximum_premature_or_indeterminate_losses'] else 'do_not_advance')
    if (paired['both_grounded']+paired['direct_only'] != direct or paired['both_grounded']+paired['tracing_only'] != target
            or sum(paired[k] for k in ('both_grounded','direct_only','tracing_only','neither_grounded')) != paired['both_admitted']
            or paired['both_admitted']+paired['incomplete_pair'] != paired['planned']
            or target-direct != terms['observed_grounded_count_difference'] or terms['status'] != calculated
            or sum(arms[a]['admitted'] for a in ARMS) != replay['prefix_replayed_requests']):
        raise ValueError('Paired coverage or result differs')
    return {'policy':'actor_knowledge_r4_public_summary_v1','source_commitments':PINS,
            'instruction_condition':data['instruction_condition'], 'model':data['model'],'reasoning':data['reasoning'],
            'replay':replay,'arms':arms,'paired':paired,'advancement':terms}


def report(public):
    direct,candidate = (public['arms'][k] for k in ARMS)
    p, terms, replay = (public[k] for k in ('paired','advancement','replay'))
    n = p['planned']
    rows = '\n'.join(f"| {s.title()} | {direct['by_status'][s]['planned']} | {direct['by_status'][s]['grounded_correct']} | {candidate['by_status'][s]['grounded_correct']} |"
                     for s in STATUSES)
    return f'''# Actor knowledge before action: synthetic R4 screen

Both methods correctly classified actor knowledge on **{direct['status_correct']}/{n}** passages. The direct judge also cited a complete prespecified evidence set on **{direct['grounded_correct']}/{n}**; the explicit tracing judge did so on **{candidate['grounded_correct']}/{n}**. The tracing method **failed the advancement screen**: it needed {terms['candidate_grounded_minimum']}/{n} and at least {terms['minimum_gain']} more grounded answers than direct. It gained {terms['observed_grounded_count_difference']}. No premature or indeterminate case passed the grounded rule only under direct, so the no-loss condition was met.

The task asked whether a specified character could know a supplied fact by a specified action. Both arms received the same eight numbered sentences and focal question. They answered `supported`, `premature` or `indeterminate` and cited two to four distinct sentence IDs. The tracing prompt added a short procedure for following story time and access through observation, communication or inference. Neither arm had to discover which fact to check. The result does not compare the production CWR leaf’s native outputs or change that rubric.

| Authored status | Cases | Direct: correct status plus evidence | Tracing: correct status plus evidence |
| --- | ---: | ---: | ---: |
{rows}

The evidence check asks whether the cited IDs contain every member of one preselected decisive set; it permits extra IDs within the cap. It does not require exact equality to that set, and it does not verify that cited sentences semantically justify the answer or reveal the judge’s reasoning. Both methods passed this combined check on {p['both_grounded']} cases, tracing alone on {p['tracing_only']}, direct alone on {p['direct_only']}, and neither on {p['neither_grounded']}.

The original joined run replayed all {replay['prefix_replayed_requests']}/{replay['planned_slots']} saved native receipts. Both methods used the same pinned augmented home-instruction condition and the same requested Sol/high, tools-disabled serial setup. Native fields such as time and working directory could vary. This was not neutral instruction isolation. The first arm was balanced within each status before grading; balance is not randomization or proof that order had no effect.

These are four dependent, project-authored triads: routing, flashback, inference and focalization. Variants within each family share almost all their wording and the same focal action. Blind model review prompted revisions before grading. The inference triad was revised to separate narrator access from character access and close an unintended earlier observation route; the final R4 timing clarification followed that review and was not a fresh independent review. This is a constructed diagnostic, not human validation, a general reliability estimate, or evidence of literary quality. No statistical interval or promotion follows.

[Public aggregate](aggregate.json) · [Reproducer](reproduce.py). The files publish no excerpts, item-level responses, or key. Verify the public files byte for byte from the retained study directory with `python reproduce.py --study-root <retained-directory> --check`. This checks the public projection and arithmetic without reading private case files or replaying provider evidence.
'''.encode('utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--study-root',type=Path,required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args = ap.parse_args()
    root = args.study_root
    for pin, path in (('protocol','PROTOCOL.md'), ('r4','review-r4/PROTOCOL-ADDENDUM.md'),
                      ('execution','execution-prep/PROTOCOL-AMENDMENT.md')):
        checked(root/path,pin)
    public = project(json.loads(checked(root/'analysis-stage/aggregate-v1.json','aggregate')))
    here = Path(__file__).resolve().parent
    for name, raw in (('README.md',report(public)),('aggregate.json',(json.dumps(public,indent=2,sort_keys=True)+'\n').encode())):
        destination = here/name
        if args.check:
            if destination.read_bytes() != raw:
                raise ValueError('Public output differs: '+name)
        else:
            with destination.open('xb') as stream:
                stream.write(raw)
    print('Public files reproduce byte for byte' if args.check else 'Wrote aggregate and report')


if __name__ == '__main__':
    main()
