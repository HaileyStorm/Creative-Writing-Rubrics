"""Make or verify an allowlisted public projection of the pinned saved aggregate."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE = 'f7114eaa1cbda0cd8d85b8c280952ff294a5196ccb58ab3a5c290d98e44ff9f3'
REPRODUCER = '7e8f3e0347e29a0018df93f09f3e5fbd386859562664ee3f2935c885cbae81b0'
METHODS = {'chaudhuri':('cwr','direct','words'), 'on006648':('cwr','direct','words','sensory'),
           'porter_machery':('cwr','direct','words')}


def partition(records, names, total):
    result = {}
    for name in names:
        obj = records[name]
        counts = {k:obj[k] for k in ('agree','oppose','tie')}
        if sum(counts.values()) != total or any(type(n) is not int or n < 0 for n in counts.values()):
            raise ValueError('Strict denominator differs')
        ratio = Fraction(2*counts['agree']+counts['tie'],2*total)
        if ratio != Fraction(obj['credit_exact']):
            raise ValueError('Credit and partition differ')
        result[name] = {**counts,'credit':str(ratio)}
    return result


def project(data):
    panels = {}
    for name, methods in METHODS.items():
        raw = data[name]
        full, near = raw['full_strict_pairs'], raw['near_strict_pairs']
        full_methods = methods + (('source_dsi','source_ld') if name == 'chaudhuri' else ())
        boot = raw['bootstrap']
        interval = {k:boot['direct_minus_percentile_95'][k] for k in ('cwr','words')} if 'direct_minus_percentile_95' in boot else None
        panels[name] = {'poems':raw['n_common'],'full_strict_pairs':full,'full_reader_ties':raw['full_reference_ties'],
            'near_strict_pairs':near,'near_reader_ties':raw['near_reference_ties'],
            'near_exact_same_length':raw['near_pairs_exact_same_length_strict'],
            'near_contributing_poems':raw['contributing_poems_strict_near_pairs'],
            'full_methods':partition(raw['full'],full_methods,full),
            'near_methods':partition(raw['near_partition'],methods,near),
            'near_direct_minus':{k:raw['delta_direct_minus'][k] for k in ('cwr','words')},
            'bootstrap':{'status':boot['status'],'valid_draws':boot.get('valid'),'intervals_direct_minus':interval}}
    return {'retained_aggregate_sha256':SOURCE,'source_script_sha256':REPRODUCER,'panels':panels,
            'near_rule':'10 * longer_words <= 11 * shorter_words',
            'bootstrap_seed':20261217,'bootstrap_draws':10000,'bootstrap_minimum_poems':8,'bootstrap_minimum_strict_pairs':20}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,required=True)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args = ap.parse_args()
    raw = args.source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Wrong retained aggregate')
    projected = (json.dumps(project(json.loads(raw)),indent=2,sort_keys=True)+'\n').encode()
    dest = Path(__file__).resolve().with_name('aggregate.json')
    if args.check:
        if dest.read_bytes() != projected:
            raise ValueError('Public aggregate does not reproduce')
        print('Public aggregate verifies byte for byte')
    else:
        with dest.open('xb') as stream:
            stream.write(projected)


if __name__ == '__main__':
    main()
