"""Compare feedback quotes to separately collected original-draft YES citations."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from statistics import mean
import json
from pathlib import Path
import sys

from analyze import decode, contrast
from design import packets

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"hbq-revision-utility-later-cycles-v1"))
import cycle_zero as history


def span(text, quote):
    if not quote:
        return None
    key = quote.encode()
    i = text.find(key)
    return (i, i+len(key)) if i >= 0 and text.find(key, i+1) < 0 else None


def analyze(owner, dispositions):
    # Recheck the original manifest, source hashes, admissions and dispositions.
    history.analyze(owner, dispositions)
    data = history.read(HERE/"result.json", "265f2ad944011170c43a03cf06fa59b0f06201d62d90cc200c3d42834763ddc9")
    groups = decode(data)
    originals = history.read(history.DEVELOPMENT/"originals-development.json", history.PINS["originals"])
    texts = {r["root_id"]: r["text"].encode() for r in originals["drafts"] if r["form"] != "excerpt"}
    counts, evidence = defaultdict(Counter), defaultdict(set)
    for folder, pin in history.REPORTS.items():
        report = history.read(owner/folder/"report.json", pin)
        for item in history.read(owner/folder/"private-admitted-records.json", report["private_admitted_records_sha256"]):
            q = item["request"]
            if (q["arm"],q["repeat"],q["intervention"]) != ("hbq",0,"unchanged_original"):
                continue
            root = q["group_id"]
            if root not in texts:
                continue
            for mode in ("all_admitted","tools_off"):
                if mode == "tools_off" and not item["tools_off"]:
                    continue
                c = counts[mode]
                c["leaves"] += len(q["question_ids"])
                for v in item["response"]["verdicts"]:
                    if v["verdict"] != "YES":
                        continue
                    c["yes"] += 1
                    for e in v["evidence"]:
                        hit = span(texts[root], e.get("exact_quote")) if e["kind"] == "exact_quote" else None
                        if hit:
                            evidence[mode,root].add(hit)
                            c["located"] += 1
                        else:
                            c["unresolved"] += 1
    out = {}
    for mode, coverage in counts.items():
        bins = defaultdict(Counter)
        by_root = defaultdict(list)
        for spec, _, payload in packets():
            root, form, first, cycle = spec["slot"]
            if cycle or root not in texts:
                continue
            for arm, question in zip(spec["target_arms"], payload["questions"], strict=True):
                i = question["number"]
                a,b = span(texts[root], question["quote"])
                shared = any(2*(min(b,y)-max(a,x)) >= max(b,y)-min(a,x) for x,y in evidence[mode,root])
                readings = groups[root,form][arm,i]
                outcome = contrast(readings["cwr"][1], readings["generic"][1])
                c = bins[form+("_linked" if shared else "_no_link")]
                by_root[root,form].append((int(shared), int(outcome=="better")-int(outcome=="worse")))
                c[outcome] += 1
                c["issues"] += 1
        policies = {}
        for group in ("clean", "story", "poem"):
            scores = []
            for (_,form), proposals in by_root.items():
                if group not in ("clean",form):
                    continue
                n = len(proposals)
                blocked = sum(flag for flag,_ in proposals)
                take = F(sum(v for _,v in proposals),n)
                veto = F(sum(v for flag,v in proposals if not flag),n)
                random = take*(n-blocked)/n
                scores.append((take, veto, random, veto-random))
            def describe(col):
                vals = list(col)
                leave = [(sum(vals)-x)/(len(vals)-1) for x in vals]
                return dict(net=float(mean(vals)), omit=[float(min(leave)),float(max(leave))])
            policies[group] = dict(zip(("take_all","veto","random","veto_minus_random"),
                                       map(describe,zip(*scores)),strict=True))
        out[mode] = dict(coverage=coverage, policies=policies, roots_with_spans=sum(bool(evidence[mode,r]) for r in texts), bins=bins)
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])), indent=2, sort_keys=True))
