"""Post-hoc comparison with already-opened individual expert ratings."""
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
root, output = map(Path, sys.argv[1:])
first, second, third = (root/'ludic-source-20261216', root/'ludic-table-entry-suffix-20261216', root/'ludic-reserve-study-20261217')
pins = {
    'first_prediction': (first/'predictions-freeze-v1.json', '365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f'),
    'first_reference': (first/'reference-projection-v1.json', 'b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82'),
    'second_prediction': (second/'combined-predictions-v1.private.json', 'f4c5026fb0bbafe1aaf42c2bf439290fca371772778acf41c887357b0b13b542'),
    'second_reference': (second/'reference-q4-v1.private.json', '86add619397fcd45b490afa0e46305d3ba0335bfdb746f4e1cf0afc271c5c709'),
    'third_prediction': (third/'predictions-freeze-v1.json', '4f304c9f1bb8dc409a355639d178de5bf53c62482efb03274a7fe8e01fe2f434'),
    'third_reference': (third/'reference-projection-v1.json', '71f6fa69fde4a66cefe0a28608afd1901285226518b9f590de1139ac0e60d330'),
    'third_lpi': (third/'lpi-freeze-v1.json', '4641421e4e9956c0e0491808b8eb0bc33b0212b395e129325736c599cc11c838'),
    'previous_individual': (root/'ludic-expert-reliability-20261217'/'aggregate.json', 'afbdcf0b484ad62dc34060f6d441faeb4f3814784ec92a1b247d0cfda4860853'),
    'source': (first/'ludicmetrics_dataset_v1.1.0.zip', '8a6eb34c0b27d892257e9fb3003c770d342c44deeefa6b1f16faac92fe8829e0'),
}
methods = ('cwr', 'direct', 'lpi', 'words', 'peer')

def read(name):
    path, expected = pins[name]
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Input hash changed: ' + name)
    return raw

def index(rows):
    result = {x['item_id']: x for x in rows}
    if len(result) != len(rows): raise ValueError('Duplicate item')
    return result

def sign(a, b): return (a > b) - (a < b)

def main():
    p1,r1,p2,r2,p3,r3,l3 = (json.loads(read(k)) for k in
        ('first_prediction','first_reference','second_prediction','second_reference','third_prediction','third_reference','third_lpi'))
    if (r1['freeze_sha256'] != pins['first_prediction'][1] or r2['combined_sha256'] != pins['second_prediction'][1]
        or r3['freeze_sha256'] != pins['third_prediction'][1] or l3['freeze_sha256'] != pins['third_prediction'][1]
        or r3['lpi_sha256'] != pins['third_lpi'][1]): raise ValueError('Study binding changed')
    a,ar,b,br,bl,c,cr,cl=(index(x) for x in (p1['cases'],r1['cases'],p2['rows'],r2['rows'],p2['source_lpi'],p3['cases'],r3['cases'],l3['cases']))
    if (len(a),len(b),len(c)) != (36,36,48) or set(a)&set(b) or set(a)&set(c) or set(b)&set(c):
        raise ValueError('Selection differs')
    if set(a)!=set(ar) or set(b)!=set(bl) or not set(br)<=set(b) or set(c)!=set(cr) or set(c)!=set(cl):
        raise ValueError('Study membership differs')
    with ZipFile(BytesIO(read('source'))) as z:
        meta_names=[n for n in z.namelist() if n.endswith('/data/backstories_human_rated.jsonl')]
        rating_names=[n for n in z.namelist() if n.endswith('/data/human_ratings.csv')]
        if len(meta_names)!=1 or len(rating_names)!=1:raise ValueError('Source members differ')
        meta=index([{k:x[k] for k in ('item_id','generator')} for line in z.read(meta_names[0]).splitlines()
                    if line.strip() for x in [json.loads(line,parse_int=lambda _:None,parse_float=lambda _:None)]])
        rating_raw=z.read(rating_names[0])
    rating_sha=sha256(rating_raw).hexdigest()
    if rating_sha not in (r1['rating_file_sha256'],) or rating_sha!=r2['expert_member_sha256'] or rating_sha!=r3['rating_member_sha256']:
        raise ValueError('Selected expert source differs')
    cases={}
    def add(item, cohort, fields, mean, count):
        if item in cases or item not in meta or not isinstance(meta[item]['generator'],str): raise ValueError('Invalid case')
        if any(v is None for v in fields) or count<3: raise ValueError('Incomplete eligible case')
        cases[item]={'method':tuple(Fraction(str(v)) for v in fields), 'mean':Fraction(str(mean)),
                     'count':count, 'cohort':cohort, 'generator':meta[item]['generator']}
    for item,p in a.items():
        r=ar[item]
        if r['reference_state']=='eligible' and all(v is not None for v in (p['canonical'],p['direct'],r['author_lpi'],p['word_count'])):
            add(item,'first',(p['canonical'],p['direct'],r['author_lpi'],p['word_count']),r['overall_mean_fraction'],r['rater_count'])
    for item,p in b.items():
        r=br.get(item)
        if r is not None and r['reference_state']=='eligible':
            fields=(p['cwr']['score'],p['direct']['score'],bl[item]['author_lpi'],p['words'])
            if all(v is not None for v in fields):add(item,'second',fields,r['overall_mean_fraction'],r['rater_count'])
    for item,p in c.items():
        r=cr[item]
        if r['state']=='eligible':
            if cl[item]['generator']!=meta[item]['generator']:raise ValueError('Generator differs')
            add(item,'third',(p['canonical'],p['direct'],cl[item]['author_lpi'],p['word_count']),r['mean'],r['rater_count'])
    if Counter(v['cohort'] for v in cases.values()) != {'first':33,'second':29,'third':43}:
        raise ValueError('Matched cases differ')
    if rating_raw.startswith(b'\xef\xbb\xbf'):rating_raw=rating_raw[3:]
    reader=csv.reader(StringIO(rating_raw.decode('latin1'),newline=''),strict=True)
    header=next(reader)
    if len(set(header))!=len(header) or not {'item_id','rater_id','overall'}<=set(header):raise ValueError('Columns differ')
    ix,ir,iv=(header.index(x) for x in ('item_id','rater_id','overall'))
    wanted={k.encode('utf8').decode('latin1'):k for k in cases}
    ratings={k:{} for k in cases}
    for row in reader:
        if len(row)<=ix or row[ix] not in wanted:continue
        if len(row)!=len(header):raise ValueError('Malformed selected row')
        item=wanted[row[ix]];rater=row[ir].encode('latin1').decode('utf8');value=row[iv].encode('latin1').decode('utf8')
        if not rater.strip() or rater in ratings[item] or value not in ('1','2','3','4','5','6','7'):
            raise ValueError('Invalid selected rating')
        ratings[item][rater]=int(value)
    by_rater=defaultdict(list)
    for item,values in ratings.items():
        if len(values)!=cases[item]['count'] or Fraction(sum(values.values()),len(values))!=cases[item]['mean']:
            raise ValueError('Previously opened expert projection does not match')
        for rater in values:by_rater[rater].append(item)
    views=('pooled','same_generator','different_generator','first_two','first_two_same_generator','first','second','third','first_same_generator','second_same_generator','third_same_generator')
    results={}
    for peer_mode in ('all_other_experts','same_pair_other_experts'):
        per={v:defaultdict(list) for v in views};counts={v:Counter() for v in views};pairs={v:set() for v in views}
        for rater,items in sorted(by_rater.items()):
            for a,b in combinations(sorted(items),2):
                ca,cb=cases[a],cases[b];same_gen=ca['generator']==cb['generator']
                keys=['pooled','same_generator' if same_gen else 'different_generator']
                if ca['cohort']!='third' and cb['cohort']!='third':
                    keys.append('first_two')
                    if same_gen:keys.append('first_two_same_generator')
                if ca['cohort']==cb['cohort']:
                    keys.append(ca['cohort'])
                    if same_gen:keys.append(ca['cohort']+'_same_generator')
                human=sign(ratings[a][rater],ratings[b][rater])
                for key in keys:counts[key]['possible']+=1
                if not human:
                    for key in keys:counts[key]['human_ties']+=1
                    continue
                oa={k:v for k,v in ratings[a].items() if k!=rater};ob={k:v for k,v in ratings[b].items() if k!=rater}
                if peer_mode=='same_pair_other_experts':
                    common=oa.keys() & ob.keys();oa={k:oa[k] for k in common};ob={k:ob[k] for k in common}
                if not oa or not ob:
                    for key in keys:counts[key]['peer_unavailable']+=1
                    continue
                va=tuple(1+human*sign(x,y) for x,y in zip(ca['method'],cb['method']))
                va+=(1+human*sign(Fraction(sum(oa.values()),len(oa)),Fraction(sum(ob.values()),len(ob))),)
                for key in keys:
                    per[key][rater].append(va);pairs[key].add((a,b));counts[key]['peer_min_'+str(min(len(oa),len(ob)))]+=1
        result={}
        for view in views:
            data=per[view];total=sum(map(len,data.values()));stat=counts[view]
            if not total or stat['possible']!=stat['human_ties']+stat['peer_unavailable']+total:raise ValueError('Slot accounting differs')
            table={}
            for i,name in enumerate(methods):
                c=Counter(v[i] for values in data.values() for v in values)
                average=sum((Fraction(sum(v[i] for v in values),2*len(values)) for values in data.values()),Fraction())/len(data)
                table[name]={'agree':c[2],'tie':c[1],'oppose':c[0], 'pooled_credit':float(Fraction(2*c[2]+c[1],2*total)), 'equal_expert_credit':float(average)}
            result[view]={'co_rated_slots':stat['possible'],'human_ties':stat['human_ties'], 'peer_unavailable':stat['peer_unavailable'],
                          'strict_common_slots':total,'distinct_story_pairs':len(pairs[view]),'contributing_experts':len(data),
                          'peer_minimum_counts':{k[9:]:v for k,v in sorted(stat.items()) if k.startswith('peer_min_')},'methods':table}
            if view in ('pooled','same_generator'):
                means={r:tuple(Fraction(sum(row[i] for row in values),2*len(values)) for i in range(len(methods))) for r,values in data.items()}
                keys=sorted(means);rng=Random(20261217);draws={'cwr':[],'peer':[]}
                for _ in range(4000):
                    sample=rng.choices(keys,k=len(keys))
                    for name in draws:
                        i=methods.index(name)
                        draws[name].append(float(sum((means[k][1]-means[k][i] for k in sample),Fraction())/len(sample)))
                intervals={}
                for name,values in draws.items():
                    values.sort()
                    def q(p):
                        pos=(len(values)-1)*p;i=int(pos);return values[i]+(values[min(i+1,len(values)-1)]-values[i])*(pos-i)
                    intervals[name]=[q(.025),q(.975)]
                result[view]['bootstrap_direct_minus_95']=intervals
        results[peer_mode]=result
    previous=json.loads(read('previous_individual'))['results']
    for mode in results:
        actual,expected=results[mode]['first_two'],previous[mode]
        if (actual['co_rated_slots'],actual['human_ties'],actual['peer_unavailable'],actual['strict_common_slots'],actual['distinct_story_pairs'],actual['contributing_experts']) != (
            expected['co_rated_pair_slots'],expected['individual_expert_ties'],expected['peer_unavailable'],expected['strict_common_slots'],expected['distinct_story_pairs'],expected['contributing_experts']):
            raise ValueError('Earlier individual-expert denominators differ')
        for name in methods:
            if any(actual['methods'][name][field]!=expected['methods'][name][field] for field in ('agree','tie','oppose','pooled_credit','equal_expert_credit')):
                raise ValueError('Earlier individual-expert results differ')
    out={'policy':'ludic_three_cohort_individual_expert_posthoc_v1','matched_cases':len(cases),'planned_cases':120,
         'source_sha256':{k:v[1] for k,v in pins.items()},'source_ratings_member_sha256':rating_sha,
         'analyzer_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'results':results,
         'bootstrap':{'draws':4000,'seed':20261217,'unit':'held-out rater keys, conditional on fixed stories and peer estimates'},
         'limitations':['Selected same-source development; pseudonymous rater keys and stories are not independent.',
                        'Peer averages share stories and raters, use multiple judgments, and are not a human ceiling.',
                        'Cohort and generator partitions overlap and differ in case composition; prompts and constructs differ.']}
    raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with output.open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':sha256(raw).hexdigest(),'matched_cases':len(cases),'pooled':results['all_other_experts']['pooled'],
                      'same_generator':results['all_other_experts']['same_generator']},sort_keys=True))

if __name__=='__main__':main()
