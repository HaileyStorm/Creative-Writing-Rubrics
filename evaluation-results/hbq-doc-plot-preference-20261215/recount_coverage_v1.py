"""Summarize saved coverage and independently recount the fixed Q1 comparison."""
import collections, hashlib, json
from pathlib import Path

R = Path(__file__).resolve().parent
P = '324257298df306a14e57b62326457fbaf2a58c3ec3ffd849c5d74046ab04b236'
H = 'e53ceeee4805b650d447aec3f82ae0e432dea8c2d8dc9a051bf55eaa02f71f66'
def load(name, pin):
    data = (R / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != pin: raise ValueError('Input changed')
    return json.loads(data)

pred = load('predictions-continuation-v1.private.json', P)
refs = load('references-continuation-v1.private.json', H)
if len(pred['cases']) != 15 or len(refs['cases']) != 15: raise ValueError('Scope differs')
states = collections.Counter(); q1 = collections.Counter(); outcomes = collections.Counter()
coverage = []; pair_status = collections.Counter(); domain = collections.Counter()
for a, b in zip(pred['cases'], refs['cases'], strict=True):
    if (a['ordinal'],a['source_id']) != (b['ordinal'],b['source_id']): raise ValueError('Selection differs')
    plots = a['plots']
    counts = tuple(x['score']['status'] for x in plots)
    pair_status['both_scored' if counts == ('SCORED','SCORED') else 'one_scored' if counts.count('SCORED') == 1 else 'neither_scored'] += 1
    for plot in plots:
        s = plot['score']; states[s['status']] += 1; coverage.append(s['coverage'])
        if s['status'] == 'PROVISIONAL':
            if not s['coverage'] < s['minimum_coverage']: raise ValueError('Provisional reason not explained by coverage')
            for d in s['domains']:
                for q in d['questions']:
                    if q.get('verdict') in ('CANNOT_ASSESS','NOT_APPLICABLE'):
                        domain[(d['domain_id'],q['verdict'])] += 1
    reference = {'Plot A':1,'Plot B':-1}.get(b['q1'])
    if reference is None:
        q1['tie_or_missing'] += 1
        continue
    q1['strict'] += 1
    if counts == ('SCORED','SCORED'):
        outcomes['cwr_eligible'] += 1
    p0,p1=plots
    outcomes['length_agree' if (p0['words'] > p1['words']) == (reference == 1) else 'length_other'] += 1
    direct = a['direct']
    def choice(x, reverse):
        v=x['choice']
        return ((-1 if reverse else 1) if v=='first_plot' else (1 if reverse else -1) if v=='second_plot' else 0)
    f,r=choice(direct[0],False),choice(direct[1],True)
    if f!=r: outcomes['direct_discordant'] += 1
    elif f==0: outcomes['direct_tie'] += 1
    elif f==reference: outcomes['direct_agree'] += 1
    else: outcomes['direct_opposite'] += 1
out={'policy':'doc_plot_coverage_recount_v1','prediction_sha256':P,'reference_sha256':H,
     'scored_outlines':dict(states),'pair_score_eligibility':dict(pair_status),
     'coverage_min':min(coverage),'coverage_max':max(coverage),
     'unassessed_in_provisional_by_domain_and_state':{k[0]+':'+k[1]:v for k,v in sorted(domain.items())},
     'q1':dict(q1),'q1_outcomes':dict(outcomes)}
raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
with (R/'coverage-recount-v1.json').open('xb') as f: f.write(raw)
print(json.dumps(out,sort_keys=True))
