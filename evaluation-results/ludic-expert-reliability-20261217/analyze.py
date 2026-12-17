"""Compare retained judgments to individual experts; emit aggregate counts only."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
from random import Random
from zipfile import ZipFile
import csv
import json
import sys

if len(sys.argv) != 3:
    raise SystemExit('usage: analyze.py RESEARCH_ROOT OUTPUT_JSON')
ROOT, OUTPUT = Path(sys.argv[1]), Path(sys.argv[2])
FIRST, SECOND = ROOT/'ludic-source-20261216', ROOT/'ludic-table-entry-suffix-20261216'
PINS = {
    'first_prediction': (FIRST/'predictions-freeze-v1.json', '365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f'),
    'first_reference': (FIRST/'reference-projection-v1.json', 'b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82'),
    'second_prediction': (SECOND/'combined-predictions-v1.private.json', 'f4c5026fb0bbafe1aaf42c2bf439290fca371772778acf41c887357b0b13b542'),
    'second_reference': (SECOND/'reference-q4-v1.private.json', '86add619397fcd45b490afa0e46305d3ba0335bfdb746f4e1cf0afc271c5c709'),
    'source': (FIRST/'ludicmetrics_dataset_v1.1.0.zip', '8a6eb34c0b27d892257e9fb3003c770d342c44deeefa6b1f16faac92fe8829e0'),
}
METHODS = ('cwr', 'direct', 'lpi', 'words', 'peer')
SEED, DRAWS = 20261217, 4000


def read(name):
    path, expected = PINS[name]
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Input hash differs: '+name)
    return raw


def index(rows):
    result = {r['item_id']: r for r in rows}
    if len(result) != len(rows):
        raise ValueError('Duplicate item')
    return result


def sgn(a, b):
    return (a > b) - (a < b)


def main():
    p1,r1,p2,r2 = [json.loads(read(x)) for x in ('first_prediction','first_reference','second_prediction','second_reference')]
    if r1['freeze_sha256'] != PINS['first_prediction'][1] or r2['combined_sha256'] != PINS['second_prediction'][1]:
        raise ValueError('Study binding changed')
    first, firstref, second, secondref, lpi2 = (index(x) for x in
        (p1['cases'], r1['cases'], p2['rows'], r2['rows'], p2['source_lpi']))
    if len(first)!=36 or len(second)!=36 or set(first)&set(second):
        raise ValueError('Selection changed')
    cases={}
    for item,p in first.items():
        r=firstref[item]
        vals=(p['canonical'],p['direct'],r['author_lpi'],p['word_count'])
        if r['reference_state']=='eligible' and all(v is not None for v in vals):
            cases[item]={'method':tuple(Fraction(str(v)) for v in vals),'mean':Fraction(r['overall_mean_fraction']),
                         'count':r['rater_count']}
    for item,p in second.items():
        r=secondref.get(item)
        if r is None or r['reference_state']!='eligible':continue
        vals=(p['cwr']['score'],p['direct']['score'],lpi2[item]['author_lpi'],p['words'])
        if all(v is not None for v in vals):
            cases[item]={'method':tuple(Fraction(str(v)) for v in vals),'mean':Fraction(r['overall_mean_fraction']),
                         'count':r['rater_count']}
    if len(cases)!=62:
        raise ValueError('Matched case count differs')
    with ZipFile(BytesIO(read('source'))) as z:
        names=[n for n in z.namelist() if n.endswith('/data/human_ratings.csv')]
        if len(names)!=1:raise ValueError('Unexpected ratings member count')
        raw=z.read(names[0])
    member_hash=sha256(raw).hexdigest()
    if member_hash != r1['rating_file_sha256'] or member_hash != r2['expert_member_sha256']:
        raise ValueError('Expert source differs from both frozen projections')
    # Latin-1 is used only as a reversible CSV byte transport. Interpret
    # numerical values solely for the 62 cases already selected and scored.
    if raw.startswith(b'\xef\xbb\xbf'):raw=raw[3:]
    reader=csv.reader(StringIO(raw.decode('latin1'),newline=''),strict=True)
    header=next(reader)
    if len(set(header))!=len(header) or not {'item_id','rater_id','overall'} <= set(header):
        raise ValueError('Source columns differ')
    ix,ir,iv=(header.index(x) for x in ('item_id','rater_id','overall'))
    wanted={k.encode('utf-8').decode('latin1'):k for k in cases}
    ratings={k:{} for k in cases}
    for row in reader:
        if len(row)<=ix or row[ix] not in wanted:continue
        if len(row)!=len(header):raise ValueError('Malformed selected row')
        item=wanted[row[ix]];rater=row[ir].encode('latin1').decode('utf8');value=row[iv].encode('latin1').decode('utf8')
        if not rater.strip() or rater in ratings[item] or value not in ('1','2','3','4','5','6','7'):
            raise ValueError('Duplicate or invalid selected expert value')
        ratings[item][rater]=int(value)
    for item,values in ratings.items():
        if len(values)!=cases[item]['count'] or Fraction(sum(values.values()),len(values))!=cases[item]['mean']:
            raise ValueError('Reconstructed expert mean differs')
    by_rater=defaultdict(list)
    for item,values in ratings.items():
        for rater in values:by_rater[rater].append(item)
    results={}; observations={}
    for mode in ('all_other_experts','same_pair_other_experts'):
        per=defaultdict(list); possible=ties=unavailable=0; unique_pairs=set(); peer_count=Counter()
        for rater,items in sorted(by_rater.items()):
            for a,b in combinations(sorted(items),2):
                possible+=1; human=sgn(ratings[a][rater],ratings[b][rater])
                if not human:
                    ties+=1;continue
                other_a={k:v for k,v in ratings[a].items() if k!=rater}
                other_b={k:v for k,v in ratings[b].items() if k!=rater}
                if mode=='same_pair_other_experts':
                    common=other_a.keys() & other_b.keys()
                    other_a={k:other_a[k] for k in common};other_b={k:other_b[k] for k in common}
                if not other_a or not other_b:
                    unavailable+=1;continue
                peer_count[min(len(other_a),len(other_b))]+=1
                amean=Fraction(sum(other_a.values()),len(other_a));bmean=Fraction(sum(other_b.values()),len(other_b))
                vectors=tuple(1+human*sgn(x,y) for x,y in zip(cases[a]['method'],cases[b]['method']))
                vectors+=(1+human*sgn(amean,bmean),)
                per[rater].append(vectors);unique_pairs.add((a,b))
        total=sum(len(v) for v in per.values())
        if not total:raise ValueError('No strict eligible rater pairs')
        methods={}
        for k,name in enumerate(METHODS):
            c=Counter(row[k] for values in per.values() for row in values)
            mean=sum((Fraction(sum(row[k] for row in values),2*len(values)) for values in per.values()),Fraction())/len(per)
            methods[name]={'agree':c[2],'tie':c[1],'oppose':c[0],
                           'pooled_credit':float(Fraction(2*c[2]+c[1],2*total)),'equal_expert_credit':float(mean)}
        rng=Random(SEED);differences={name:[] for name in ('cwr','lpi','words','peer')}
        per_mean={r:tuple(Fraction(sum(row[k] for row in values),2*len(values)) for k in range(len(METHODS)))
                  for r,values in per.items()}
        keys=sorted(per_mean)
        for _ in range(DRAWS):
            sample=rng.choices(keys,k=len(keys))
            for name in differences:
                k=METHODS.index(name)
                differences[name].append(float(sum((per_mean[r][1]-per_mean[r][k] for r in sample),Fraction())/len(sample)))
        intervals={}
        for name,vals in differences.items():
            vals.sort()
            def q(p):
                v=(len(vals)-1)*p;i=int(v);return vals[i]+(vals[min(i+1,len(vals)-1)]-vals[i])*(v-i)
            intervals[name]=[q(.025),q(.975)]
        results[mode]={'co_rated_pair_slots':possible,'individual_expert_ties':ties,'peer_unavailable':unavailable,
                       'strict_common_slots':total,'distinct_story_pairs':len(unique_pairs),'contributing_experts':len(per),
                       'minimum_peer_count_histogram':dict(sorted(peer_count.items())), 'methods':methods,
                       'bootstrap_direct_minus':intervals}
        observations[mode]=(possible,ties,unavailable,total)
        if possible != ties+unavailable+total:raise ValueError('Pair partition differs')
    out={'policy':'ludic_expert_individual_comparison_v1','selected_cases':len(cases),
         'source_hashes':{k:v[1] for k,v in PINS.items()},'source_ratings_member_sha256':member_hash,
         'analyzer_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'results':results,
         'bootstrap':{'seed':SEED,'draws':DRAWS,'unit':'held-out expert; stories and peer estimates fixed'},
         'limitations':['Post-hoc selected same-source development; pseudonymous keys do not prove independent experts.',
             'Individual judgments and peer means share stories and overlap in expert membership.',
             'Peer averages use additional expert ratings; they are not a universal human ceiling.',
             'The model and experts did not necessarily see identical contexts or instructions.']}
    encoded=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with OUTPUT.open('xb') as f:f.write(encoded)
    print(json.dumps({'sha256':sha256(encoded).hexdigest(),'selected_cases':len(cases),'results':results,'bootstrap':out['bootstrap']},sort_keys=True))


if __name__=='__main__':main()
