"""Summarize already-published pair decompositions; no private data is read."""
import argparse
import hashlib
import json
from pathlib import Path

SOURCES = {
    'plotguided': ('evaluation-results/hbq-plotguided-plausibility-20261215/pair-disagreement-v1.json',
                   '9f054bdd6d5bf499cf0de7ecac015bc47ac0a14f754492b3f40df9c154b55458'),
    'cohesentia': ('evaluation-results/hbq-cohesentia-coherence-20261215/tie-diagnostic.json',
                   '65a472b30e683d4476192652966f4c02450065a60ec2c3e5fb23ebc6e7e09494'),
    'nextchapter_crowd': ('evaluation-results/hbq-nextchapter-coherence-20261214/confidence-tie-diagnostic-v1.json',
                          'f4329350bc3c8a2be1f803d6172d7951c45245494c3655b5bbff99904be5295d'),
}


def load(repo, key):
    path, expected = SOURCES[key]
    raw = (repo/path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Published source differs: '+path)
    return json.loads(raw)


def row(cases, strict_pairs, canonical_wrong, projection_wrong, projection_correct,
        projection_tie, canonical_correct, projection_new_wrong, canonical_ties,
        projection_ties_correct, projection_ties_wrong, projection_ties_tied):
    if (projection_wrong + projection_correct + projection_tie != canonical_wrong or
            projection_ties_correct + projection_ties_wrong + projection_ties_tied != canonical_ties):
        raise ValueError('Pair partitions do not sum')
    return {'cases':cases,'strict_reference_pairs':strict_pairs,
            'canonical_wrong':canonical_wrong,'projection_still_wrong':projection_wrong,
            'projection_corrected':projection_correct,'projection_tied_former_wrong':projection_tie,
            'canonical_correct':canonical_correct,'projection_reversed_former_correct':projection_new_wrong,
            'canonical_ties':canonical_ties,'projection_on_canonical_ties':{
                'correct':projection_ties_correct,'wrong':projection_ties_wrong,'tied':projection_ties_tied}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    plot=load(args.repo,'plotguided'); cohort=load(args.repo,'cohesentia')['results']['holistic']['groups']
    next_crowd=load(args.repo,'nextchapter_crowd')['populations']['crowdsource']
    p=plot['canonical_by_projection']
    cwrong=cohort['canonical_strict_wrong']; ccorrect=cohort['canonical_strict_correct']
    ct=[cohort['canonical_ceiling_tie'],cohort['canonical_other_tie']]
    n=next_crowd['pooled_pair_groups']; nw=n['canonical_wrong']; nc=n['canonical_correct']
    nt=[n['ceiling_tie'],n['other_tie']]
    def sums(groups, method, field): return sum(g['methods'][method][field] for g in groups)
    results={
        'plotguided':row(plot['matched_cases'],plot['strict_reference_pairs'],
            sum(p['opposite'].values()),p['opposite']['opposite'],p['opposite']['correct'],p['opposite']['tie'],
            sum(p['correct'].values()),p['correct']['opposite'],sum(p['tie'].values()),
            p['tie']['correct'],p['tie']['opposite'],p['tie']['tie']),
        'cohesentia':row(49,cohort['all']['strict_pairs'],cwrong['strict_pairs'],
            cwrong['methods']['projection']['wrong'],cwrong['methods']['projection']['correct'],cwrong['methods']['projection']['tie'],
            ccorrect['strict_pairs'],ccorrect['methods']['projection']['wrong'],sum(g['strict_pairs'] for g in ct),
            sums(ct,'projection','correct'),sums(ct,'projection','wrong'),sums(ct,'projection','tie')),
        'nextchapter_crowd':row(next_crowd['common_cases'],sum(g['strict_pairs'] for g in n.values()),nw['strict_pairs'],
            nw['methods']['confidence_projection']['wrong'],nw['methods']['confidence_projection']['correct'],nw['methods']['confidence_projection']['tie'],
            nc['strict_pairs'],nc['methods']['confidence_projection']['wrong'],sum(g['strict_pairs'] for g in nt),
            sums(nt,'confidence_projection','correct'),sums(nt,'confidence_projection','wrong'),sums(nt,'confidence_projection','tie')),
    }
    combined={'canonical_wrong':sum(x['canonical_wrong'] for x in results.values()),
              'projection_still_wrong':sum(x['projection_still_wrong'] for x in results.values()),
              'projection_corrected':sum(x['projection_corrected'] for x in results.values()),
              'projection_reversed_former_correct':sum(x['projection_reversed_former_correct'] for x in results.values())}
    result={'policy':'confidence_crosspanel_diagnostic_v1','sources':{k:{'path':v[0],'sha256':v[1]} for k,v in SOURCES.items()},
        'panels':results,'descriptive_sum':combined,
        'limitations':'Post-hoc selected pair groups; pairs share stories, contexts and readers. Panels are not established independent. The sum is descriptive, not a population estimate or a meta-analysis. No new judgments or individual records.'}
    encoded=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    if args.output:
        with args.output.open('xb') as handle: handle.write(encoded)
    else:
        print(encoded.decode(),end='')


if __name__=='__main__': main()
