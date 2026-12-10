"""Independent Decimal recount of the reported source-centered correlations and pair credits."""
from collections import defaultdict
import csv
from decimal import Decimal, localcontext
import itertools
import json
from pathlib import Path
import sys

rows = list(csv.DictReader(Path(sys.argv[1]).open(encoding='utf-8', newline=''), delimiter='\t'))
reported = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
with localcontext() as ctx:
    ctx.prec = 40
    groups = defaultdict(list)
    for row in rows:
        groups[row['system']].append((Decimal(row['Human-Overall-Imp']), Decimal(row['ChatGPT-Semantics']), Decimal(1)-Decimal(row['Rules-Unknown-words'])))
    methods = [('ChatGPT-Semantics',1), ('Known-word proxy (1 - Rules-Unknown-words)',2)]
    for name, col in methods:
        pairs = [(r[col],r[0]) for group in groups.values() for r in group]
        def corr(values):
            n=Decimal(len(values)); mx=sum(x for x,y in values)/n; my=sum(y for x,y in values)/n
            dx=[x-mx for x,y in values];dy=[y-my for x,y in values]
            return sum(x*y for x,y in zip(dx,dy))/(sum(x*x for x in dx)*sum(y*y for y in dy)).sqrt()
        centered=[]
        for group in groups.values():
            mx=sum(r[col] for r in group)/Decimal(len(group));my=sum(r[0] for r in group)/Decimal(len(group))
            centered.extend((r[col]-mx,r[0]-my) for r in group)
        assert abs(float(corr(pairs))-reported['pooled_pearson'][name]) < 1e-12
        assert abs(float(corr(centered))-reported['source_centered_pearson'][name]) < 1e-12
        agree=reverse=ties=strict=human_ties=0
        for group in groups.values():
            for a,b in itertools.combinations(group,2):
                dh=a[0]-b[0];dm=a[col]-b[col]
                if dh == 0: human_ties+=1;continue
                strict+=1
                if dm == 0: ties+=1
                elif dh*dm > 0: agree+=1
                else: reverse+=1
        actual=reported['pooled_within_source_pair_credit'][name]
        assert (strict,human_ties,agree,reverse,ties)==tuple(actual[k] for k in ('strict_reference_pairs','reference_ties','agree','reverse','model_ties'))
print('Independent exact-decimal recount matched pooled and source-centered correlations and all pair counts.')
