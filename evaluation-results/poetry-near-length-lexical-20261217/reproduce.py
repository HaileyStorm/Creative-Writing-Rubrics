"""Build the public Chaudhuri lexical supplement from the pinned aggregate."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE_SHA = '988a7b504a011b68e605b221e90733e7533085d5db992dab600f311301626a18'
METHODS = dict(direct='Direct vividness', cwr='CWR imagery', words='Word count',
               source_dsi='Source DSI, higher first', source_ld='Source lexical diversity (LD), higher first')
COUNTS = ('agree', 'oppose', 'tie')


def credit(counts, n):
    if sum(counts.values()) != n or any(type(v) is not int or v < 0 for v in counts.values()):
        raise ValueError('Pair partition differs')
    return Fraction(2*counts['agree']+counts['tie'],2*n)


def project(source):
    if (source['policy'] != 'chaudhuri_near_length_lexical_controls_v1'
            or source['near_rule'] != '10 * longer_words <= 11 * shorter_words'):
        raise ValueError('Wrong source policy')
    data = {key:source[key] for key in ('poems','missing_common_cases','full_strict_pairs','full_reader_ties',
            'near_strict_pairs','near_reader_ties','near_exact_same_length','near_contributing_poems','near_rule')}
    data.update(policy='chaudhuri_near_length_lexical_public_v1', source_aggregate_sha256=SOURCE_SHA)
    for scope in ('full','near'):
        rows = {}
        for name in METHODS:
            typ = source[scope+'_methods'][name]
            counts = {k:typ[k] for k in COUNTS}
            ratio = credit(counts,data[scope+'_strict_pairs'])
            if ratio != Fraction(typ['credit']):
                raise ValueError('Credit does not match counts')
            rows[name] = {**counts,'credit':str(ratio)}
        data[scope+'_methods'] = rows
    near = data['near_methods']
    data['near_direct_minus'] = {}
    data['bootstrap'] = {k:source['bootstrap'][k] for k in ('seed','draws','valid_draws','conditioning')}
    data['bootstrap']['intervals_direct_minus'] = {}
    for name in METHODS.keys()-{'direct'}:
        delta = Fraction(near['direct']['credit'])-Fraction(near[name]['credit'])
        if delta != Fraction(source['near_direct_minus'][name]):
            raise ValueError('Difference does not match counts')
        data['near_direct_minus'][name] = str(delta)
        data['bootstrap']['intervals_direct_minus'][name] = source['bootstrap']['intervals_direct_minus'][name]
    # Purely post-hoc arithmetic: swapping directions keeps ties and exchanges correct/incorrect.
    ld = near['source_ld']
    reverse = {'agree':ld['oppose'],'oppose':ld['agree'],'tie':ld['tie']}
    data['post_hoc_reversed_ld'] = {**reverse,'credit':str(credit(reverse,data['near_strict_pairs'])),
                                   'validated_comparator':False}
    return data


def number(x, signed=False):
    return format(float(Fraction(x)), '+.4f' if signed else '.4f')


def report(p):
    bootstrap = p['bootstrap']
    intervals = bootstrap['intervals_direct_minus']
    rows = []
    for name,label in METHODS.items():
        near = p['near_methods'][name]
        counts = ' / '.join(str(near[k]) for k in COUNTS)
        interval = ('—' if name not in intervals else '['+', '.join(number(v,True) for v in intervals[name])+']')
        rows.append(f"| {label} | {number(p['full_methods'][name]['credit'])} | {counts} | {number(near['credit'])} | {interval} |")
    table = '\n'.join(rows)
    return f'''# Chaudhuri near-length poetry: lexical controls

On {p['near_strict_pairs']} near-length pairs, direct vividness had higher ordering credit than both fixed lexical controls. Its lead over source DSI was **{number(p['near_direct_minus']['source_dsi'],True)}**, but the conditional interval crossed zero. Reversing the direction of lexical diversity (LD) after looking at the results gives **{number(p['post_hoc_reversed_ld']['credit'])}**, above direct’s **{number(p['near_methods']['direct']['credit'])}**. That reversal is a direction sensitivity, not a validated comparator.

This supplement reuses the same {p['poems']} Chaudhuri poems, frozen model scores, and previously interpreted reader means. The original analysis compared {p['full_strict_pairs']} strict pairs (one reader-mean tie). The near-length rule keeps pairs for which the longer poem is at most 10% longer than the shorter, using frozen word counts (`10 × longer ≤ 11 × shorter`). All {p['near_strict_pairs']} near-length pairs had different reader means; {p['near_exact_same_length']} were exactly the same length. The original feature values and outcomes were already available when this supplement was designed. The fixed rule for both supplied lexical scores is “higher predicts more vivid.” It is a descriptive heuristic, neither trained here nor justified as a universal direction. Correct order earns 1, a method tie ½, and opposite order 0.

| Method | Full-panel credit | Near-length agree / oppose / tie | Near-length credit | Conditional 95% interval: direct minus method |
| --- | ---: | ---: | ---: | ---: |
{table}

The bootstrap resamples poems with replacement and weights a pair by the product of its poems’ multiplicities; it uses {bootstrap['valid_draws']:,}/{bootstrap['draws']:,} valid draws (seed {bootstrap['seed']}) and holds the observed reader means fixed. The intervals do not resample readers, address prior exposure, or show a population advantage. No interval is supplied for the post-hoc reversed direction. Length matching is a restriction on observed counts, not a causal control for length or other differences. The pairs share poems, and this selected panel provides neither independent confirmation nor a reason to promote a scoring change.

[Public aggregate](aggregate.json) · [Reproducer](reproduce.py). With the retained aggregate, run `python reproduce.py --source <retained-aggregate.json> --check` to verify the public files byte for byte. The public package contains no poem text, individual scores, or reader IDs. The projection does not reopen private inputs or rerun grading.
'''.encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--write', action='store_true')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Wrong retained aggregate hash')
    public = project(json.loads(raw))
    folder = Path(__file__).resolve().parent
    for name, contents in (('README.md',report(public)),('aggregate.json',(json.dumps(public,indent=2,sort_keys=True)+'\n').encode())):
        path = folder/name
        if args.check:
            if path.read_bytes() != contents:
                raise ValueError('Public file differs: '+name)
        else:
            with path.open('xb') as stream:
                stream.write(contents)
    print('Public files reproduce byte for byte' if args.check else 'Wrote public report and aggregate')


if __name__ == '__main__':
    main()
