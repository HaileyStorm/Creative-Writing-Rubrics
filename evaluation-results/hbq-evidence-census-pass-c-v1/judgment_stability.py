"""Compare four saved judgments of each shared LAMP passage/question."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from census import digest, VERDICTS
JOIN = "081268b5804c4039e9ccc34b128a1a39b97e448c0394f13e1944585b55edda64"

LABELS = ("grok_main", "grok_repeat", "sol_main", "sol_repeat")
CONTRASTS = ((0,1),(2,3),(0,2),(1,3))


def join(slots):
    if digest(slots)!=JOIN:
        raise ValueError("Unexpected census join")
    main = {(x["endpoint"],x["ordinal"]):x for x in slots if x["scope"]=="main"}
    banks = defaultdict(dict)
    bindings = {}
    for r in slots:
        if r["scope"]!="repeat":
            continue
        original = main[r["endpoint"],r["original_ordinal"]]
        for x in (original,r):
            key = x["sample_sha256"],r["original_ordinal"]
            binding = tuple(x[k] for k in ("source_sha256","group_sha256","prompt_sha256",
                                          "schema_sha256","planned_question_ids_sha256"))
            if bindings.setdefault(key,binding)!=binding:
                raise ValueError("Unmatched question packet")
            if not x["accepted"]:
                continue
            label = x["endpoint"]+"_"+x["scope"]
            for leaf in x["leaves"]:
                bank = banks[x["group_sha256"],x["sample_sha256"],leaf["question_id"]]
                if label in bank:
                    raise ValueError("Duplicate reading")
                bank[label]=leaf["verdict"]
    if len(bindings)!=72 or len(banks)!=564:
        raise ValueError("Repeat inventory differs")
    return [(g,q,tuple(bank[k] for k in LABELS))
            for (g,_,q),bank in banks.items() if set(bank)==set(LABELS)]


def describe(rows,i,j):
    matrix=Counter((v[i],v[j]) for _,_,v in rows)
    n=len(rows)
    left=Counter(v[i] for _,_,v in rows)
    right=Counter(v[j] for _,_,v in rows)
    same=sum(matrix[s,s] for s in VERDICTS)
    chance=sum(left[s]*right[s] for s in VERDICTS)
    binary=sum(matrix[x,y] for x in ("YES","NO") for y in ("YES","NO"))
    return dict(n=n,exact=same,kappa=(same*n-chance)/(n*n-chance) if chance!=n*n else None,
                both_binary=binary,opposed=matrix["YES","NO"]+matrix["NO","YES"],
                left_no=left["NO"],right_no=right["NO"],both_no=matrix["NO","NO"],
                transitions={x+"->"+y:c for (x,y),c in matrix.items()})


def summarize(rows):
    return {LABELS[i]+"_vs_"+LABELS[j]:describe(rows,i,j) for i,j in CONTRASTS}


def recurrence(rows):
    result={}
    for i,j in ((0,2),(2,0)):
        counts={}
        for state in sorted(VERDICTS):
            values=[v for _,_,v in rows if v[i]=="NO" and v[j]==state]
            counts[state]=dict(first_no=len(values),same_judge_no=sum(v[i+1]=="NO" for v in values),
                               both_repeat_no=sum(v[1]==v[3]=="NO" for v in values))
        result[LABELS[i]]=counts
    return result


def main(path):
    rows=join(json.loads(path.read_bytes())["slots"])
    groups={g for g,_,_ in rows}
    if len(rows)!=556 or len(groups)!=4:
        raise ValueError("Shared coverage differs")
    omissions=[summarize([r for r in rows if r[0]!=g]) for g in groups]
    totals=summarize(rows)
    for contrast,stats in totals.items():
        estimates=[d[contrast]["exact"]/d[contrast]["n"] for d in omissions]
        stats["omit_group_agreement_range"]=[min(estimates),max(estimates)]
    persist=Counter()
    for _,_,(a,b,c,d) in rows:
        if a==b and c==d:
            persist["stable_same" if a==c else "stable_opposite_binary" if {a,c}=={"YES","NO"}
                    else "stable_other_disagreement"]+=1
        else:
            persist["one_or_both_changed"]+=1
    by_module=defaultdict(list)
    by_question=defaultdict(list)
    for group,q,values in rows:
        by_module[q.rsplit(".",1)[0]].append((group,q,values))
        by_question[q].append((group,values))
    modules={m:summarize(items) for m,items in by_module.items()}
    disagreements={}
    for q,items in by_question.items():
        opposite=[g for g,(a,b,c,d) in items if a==b and c==d and {a,c}=={"YES","NO"}]
        disagreements[q]=dict(matched=len(items),opposite=len(opposite),groups=len(set(opposite)))
    print(json.dumps(dict(census_join=JOIN,planned=564,matched=len(rows),contrasts=totals,
                          four_readings=persist,no_by_other_first_state=recurrence(rows),modules=modules,
                          persistent_binary_disagreement=disagreements),
                     indent=2,sort_keys=True,allow_nan=False))


if __name__=="__main__":
    main(Path(sys.argv[1]))
