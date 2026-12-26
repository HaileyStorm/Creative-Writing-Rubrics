"""Do three figurative-language judgments separate on the same passages?"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from census import Inputs, digest, require
from judgment_stability import JOIN, LABELS, join, summarize
from quote_stability import INDEX
from matched_preference import inputs, summary, PINS

QUESTIONS = {
    "compatibility": "penalty.purple_prose.metaphor",
    "originality": "core.freshness_and_non_genericness.no_default_metaphors",
    "proportion": "penalty.purple_prose.proportion",
}
CSV = "3a1c71e49d36dcadbbc8bbf87e30b0a2175c5f5c15a85e07e6787d5e5e4fd167"


def collect(ledger, root):
    slots = ledger["slots"]
    expected = join(slots)
    require(digest(ledger["artifacts"]) == INDEX, "Different inventory")
    paths = {a["source_sha256"]:a["source_locator"] for a in ledger["artifacts"]}
    inputs = Inputs(root)
    path = Path(__file__).resolve().parents[1]/"hbq-lamp-applicability-development-20261020"/"criteria.csv"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == CSV, "Criterion catalog differs")
    wording = {r["criterion_id"]:r["question"] for r in csv.DictReader(raw.decode().splitlines())}
    parents = {r["original_ordinal"] for r in slots if r["scope"] == "repeat"}
    cells = defaultdict(dict)
    for s in slots:
        if not s["accepted"] or (s["scope"] == "main" and s["ordinal"] not in parents):
            continue
        for leaf in s["leaves"]:
            q = leaf["question_id"]
            if q not in QUESTIONS.values():
                continue
            h = s["prompt_sha256"]
            require(wording[q] in inputs.raw(paths[h], h).decode(), "Wording differs")
            bank = cells[s["group_sha256"],s["sample_sha256"],q]
            label = s["endpoint"]+"_"+s["scope"]
            require(label not in bank, "Duplicate judgment")
            bank[label] = leaf["verdict"]
    matched = defaultdict(dict)
    for (g,i,q),bank in cells.items():
        if set(bank) == set(LABELS):
            matched[g,i][q] = tuple(bank[k] for k in LABELS)
    require(Counter((g,q,v) for (g,_),bank in matched.items() for q,v in bank.items())
            == Counter(x for x in expected if x[1] in QUESTIONS.values()), "Join differs")
    return matched


def preference(matched, root):
    plan, _, _, alignment, pred = inputs(root)
    samples = {}
    for r in plan["passes"]:
        require(r in pred["passes"], "Historical sample differs")
        samples[r["group_id_local_only"],r["variant_id_local_only"]] = digest(r["sample_id"])
    full = {i:b for (_,i),b in matched.items() if len(b)==3}
    pairs = []
    for group in alignment["groups"]:
        g = group["id"]
        for pair in group["pairs"]:
            a,b = [samples.get((g,pair[k])) for k in ("a_local","b_local")]
            if a in full and b in full:
                sign = 1 if pair["assessor_votes_for_a"] >= 2 else -1
                require(sign == pair["majority_relation"], "Preference direction differs")
                pairs.append((g,a,b) if sign==1 else (g,b,a))
    require(len(pairs)==10 and len({frozenset((a,b)) for _,a,b in pairs})==10,
            "Different professional comparisons")
    binary = {"YES":1, "NO":0}
    out = {}
    for name,q in QUESTIONS.items():
        out[name] = {}
        for endpoint in ("grok","sol"):
            cols = [LABELS.index(endpoint+"_"+k) for k in ("main","repeat")]
            out[name][endpoint] = summary([
                (g,*(binary[full[a][q][k]]-binary[full[b][q][k]] for k in cols))
                for g,a,b in pairs])
    return out


def analyze(ledger, root):
    matched = collect(ledger,root)
    shared = [(g,bank) for (g,_),bank in matched.items() if len(bank)==3]
    require(len(matched)==12 and len(shared)==11, "Unexpected shared coverage")
    groups = {g for g,_ in shared}
    result = dict(join=JOIN, catalog=CSV, shared=len(shared), groups=len(groups),
                  questions={}, contrasts={})
    for name,q in QUESTIONS.items():
        rows = [(g,q,b[q]) for g,b in shared]
        result["questions"][name] = dict(available=sum(q in b for b in matched.values()),
            readings={k:Counter(v[j] for _,_,v in rows) for j,k in enumerate(LABELS)},
            comparisons=summarize(rows))
    for left,right in combinations(QUESTIONS,2):
        pairs = [(g,b[QUESTIONS[left]],b[QUESTIONS[right]]) for g,b in shared]
        def persistent(omit):
            return Counter(a[0]+"/"+b[0] for g,a,b in pairs if g!=omit and len(set(a))==len(set(b))==1)
        counts = persistent(None)
        rates = [sum(v for k,v in persistent(g).items() if k in ("YES/NO","NO/YES")) /
                 sum(group!=g for group,_,_ in pairs) for g in groups]
        result["contrasts"][left+"_vs_"+right] = dict(
            fixed_both=counts, omit_group_opposed_range=[min(rates),max(rates)],
            by_reading={k:Counter(a[j]+"/"+b[j] for _,a,b in pairs) for j,k in enumerate(LABELS)})
    result.update(preference=preference(matched,root), preference_inputs=PINS)
    return result


if __name__=="__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes()),Path(sys.argv[2])),
                     indent=2,sort_keys=True,allow_nan=False))
