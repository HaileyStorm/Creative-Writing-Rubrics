"""Compare saved HBQ and fixed TTR control within existing TTCW plot groups."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
import hashlib
import json
from pathlib import Path

import argparse
import sys
parser=argparse.ArgumentParser(description='Reproduce within-plot TTCW comparison')
parser.add_argument('--features',type=Path,required=True)
FEATURES=parser.parse_args().features
PIN='4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8'
def sha(x):return hashlib.sha256(x).hexdigest()
def direction(a,b):return (a>b)-(a<b)
def main():
    raw=FEATURES.read_bytes()
    if sha(raw)!=PIN:raise ValueError('Source differs')
    obj=json.loads(raw); rows={x['story_id']:x for x in obj['features_and_existing_targets']}
    if len(rows)!=29:raise ValueError('Duplicate or missing source records')
    output={}
    for cohort,ids in obj['cohort_membership'].items():
        if len(set(ids))!=len(ids) or not set(ids)<=rows.keys():raise ValueError('Unexpected cohort')
        groups=defaultdict(list)
        for i in ids:groups[rows[i]['plot']].append(rows[i])
        totals={'hbq':Fraction(),'ttr':Fraction()}; tiecounts={'hbq':0,'ttr':0}; plot_means={'hbq':[],'ttr':[]}
        same=opposite=pred_tie=ref_tie=pairs=0
        for group in groups.values():
            plotcredits={'hbq':Fraction(),'ttr':Fraction()}; count=0
            for a,b in combinations(group,2):
                count+=1;pairs+=1
                human=direction(a['expert_mean'],b['expert_mean']);ref_tie+=human==0
                ttra=Fraction(a['TTR_rational']['numerator'],a['TTR_rational']['denominator'])
                ttrb=Fraction(b['TTR_rational']['numerator'],b['TTR_rational']['denominator'])
                ds={'hbq':direction(a['saved_scores']['hbq'],b['saved_scores']['hbq']),'ttr':direction(ttra,ttrb)}
                if not ds['hbq'] or not ds['ttr']:pred_tie+=1
                elif ds['hbq']==ds['ttr']:same+=1
                else:opposite+=1
                for k,d in ds.items():
                    credit=Fraction(1,2) if not d or not human else Fraction(int(d==human))
                    totals[k]+=credit;plotcredits[k]+=credit;tiecounts[k]+=d==0
            if count:
                for k in totals:plot_means[k].append(plotcredits[k]/count)
        output[cohort]={'stories':len(ids),'plots_total':len(groups),'pair_bearing_plots':len(plot_means['hbq']),
                        'within_plot_pairs':pairs,'reference_ties':ref_tie,
                        'prediction_direction_counts':{'same':same,'opposite':opposite,'either_tied':pred_tie},
                        'methods':{k:{'pair_pooled_credit':float(totals[k]/pairs),
                                      'equal_plot_credit':float(sum(plot_means[k],Fraction())/len(plot_means[k])),
                                      'prediction_ties':tiecounts[k]} for k in totals}}
    if output['all_five_28']['within_plot_pairs']!=22 or output['HBQ_numeric_29']['within_plot_pairs']!=23:raise ValueError('Unexpected pair counts')
    out={'policy':'ttcw_within_plot_controls_v1','cohorts':output,'source_sha256':PIN,
         'credit':'1 for matching reference direction, 0 for opposite, 0.5 for either tie; higher TTR treated as higher score, consistent with prior control.',
         'limitations':'Retrospective selected development cohorts; plot and assessor dependence and missing works remain. Expert means derive from binary criteria, not direct pairwise preference. No causal, population, precision or superiority claim.'}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(data)
if __name__=='__main__':main()
