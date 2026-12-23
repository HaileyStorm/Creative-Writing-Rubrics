"""Measure recurrence of raw NO review flags using only published repeat data."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
STORY = "the-part-that-arrives-first-repeatability/"
PINS = {
    STORY+"results/leaf-repeatability.json": "852bce7352fab0f6d341c9d9249bf0bd4bf844f4522cbf3f6669188f584b03ae",
    STORY+"established-v4/results/hbq-leaf-repeatability.json": "91a629730f990dbfbaa30d077abd2baea4143a6202b11ee0877158ab5f40968a",
    "hbq-historical-leaf-repeatability-v1/result.json": "cfdf3819e97a5b1ed712b7ab245d7b16fd8aee202d6a065eefc0464aba6cf178",
}
STATES = ("YES","NO","NOT_APPLICABLE","CANNOT_ASSESS")


def load(path):
    raw = (ROOT/path).read_bytes()
    if sha256(raw).hexdigest()!=PINS[path]:
        raise ValueError("Changed published input: "+path)
    return json.loads(raw)


def ratio(a,b):
    return a/b if b else None


def recurrence(tab):
    # Treat both ends of an unordered comparison as possible starting points.
    shared = tab[1][1]
    changed = {s:tab[1][i]+tab[i][1] for i,s in enumerate(STATES) if i!=1}
    total = 2*shared+sum(changed.values())
    return {"both_no":shared,"one_no_by_other_state":changed,
            "recurrence":ratio(2*shared,total),
            "pooled_jaccard":ratio(shared,total-shared),
            "four_state_agreement":sum(tab[i][i] for i in range(4))/sum(map(sum,tab))}


def sequences(rows):
    bank = {r["question_id"]:r["labels"] for r in rows}
    if (len(bank)!=len(rows) or len(bank)!=178 or
            any(len(x)!=5 or set(x)-set(STATES) for x in bank.values())):
        raise ValueError("Expected 178 complete five-repeat sequences")
    return bank


def held_out(bank,k,other=None):
    selected = Counter()
    missed = 0
    splits = [(train,test) for train in combinations(range(5),k)
              for test in range(5) if other is not None or test not in train]
    for q,labels in bank.items():
        target = labels if other is None else other[q]
        for train,test in splits:
            if sum(labels[i]=="NO" for i in train)>k//2:
                selected[target[test]]+=1
            elif target[test]=="NO":
                missed+=1
    hits = selected["NO"]
    return {"selection_size":k,"splits":len(splits),"selected_by_held_out_state":dict(selected),
            "missed_held_out_no":missed,"mean_list_size":sum(selected.values())/len(splits),
            "recurrence":ratio(hits,sum(selected.values())),
            "held_out_no_retained":ratio(hits,hits+missed)}


def tabulate(pairs):
    counts = Counter(pairs)
    return [[counts[a,b] for b in STATES] for a in STATES]


def arm(bank):
    dist = Counter(seq.count("NO") for seq in bank.values())
    tab = tabulate(pair for seq in bank.values() for pair in combinations(seq,2))
    single = held_out(bank,1)
    summary = recurrence(tab)
    if single["recurrence"]!=summary["recurrence"]:
        raise ValueError("Directional count differs from symmetric count")
    return {**summary,"no_repeats_histogram":dict(sorted(dist.items())),
            "single":single,"two_of_three":held_out(bank,3)}

def main(output):
    initial,v4,historical = map(load,PINS)
    banks = {k:sequences(v) for k,v in initial.items()}
    banks["established_v4_32"] = sequences(v4["leaves"])
    if any(bank.keys()!=banks["hbq_batched_24"].keys() for bank in banks.values()):
        raise ValueError("Different question membership")
    arms = {k:arm(b) for k,b in banks.items()}
    cross = {}
    for a,b in combinations(banks,2):
        tab = tabulate(pair for q,seq in banks[a].items() for pair in product(seq,banks[b][q]))
        cross[a+" vs "+b] = recurrence(tab)
        for source,target in ((a,b),(b,a)):
            cross[a+" vs "+b][source+" to "+target] = {
                "single":held_out(banks[source],1,banks[target]),
                "two_of_three":held_out(banks[source],3,banks[target])}
    if tuple(historical["states"])!=STATES:
        raise ValueError("Unexpected state order")
    cohorts = {}
    for group in historical["rows"]:
        metrics = group["metrics"]
        parts = [r["label_cross_tab"] for r in group["per_item"]]
        table = metrics["label_cross_tab"]
        if any(sum(p[i][j] for p in parts)!=table[i][j] for i,j in product(range(4),repeat=2)):
            raise ValueError("Item totals differ")
        rates = [recurrence(p)["recurrence"] for p in parts]
        cohorts[group["cohort"]] = {**recurrence(table),"items":len(parts),
            "prompt_groups":group["prompt_groups"],"no_labels":metrics["state_counts"]["NO"],
            "raw_labels":metrics["raw_labels"],"item_recurrence_range":[min(rates),max(rates)]}
    result = {"sources":PINS,"one_story":arms,"cross_arm":cross,"historical":cohorts,
              "interpretation":"NO recurrence is not correctness or demonstrated revision benefit. All splits reuse runs."}
    raw = (json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    with output.open("xb") as f:
        f.write(raw)
    print(sha256(raw).hexdigest())


if __name__=="__main__":
    main(Path(sys.argv[1]))
