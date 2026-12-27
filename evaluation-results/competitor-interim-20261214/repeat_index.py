"""Stream matched repeatability rows from public aggregates. No private inputs."""
from collections import Counter
import csv
from hashlib import sha256
import json
from math import comb, isclose
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "literary-metaphor-context-v1/comparison.json": "dcf52d477b84a9e4350954445102c94bdc811913175049fd8ca79644c6290a03",
    "hbq-cohesentia-repeatability-20261215/joint-repeat.json": "ba4ebe563462dd182ccdf1d9fff12a7d75e8f4afd315fd85a1f5f3ac5b1dbd93",
    "hbq-multisample-human-direction-v1/rank-stability.json": "85a909e82e8c2feec68305adca294d8133fc7844e890876b12e4bd0419f49f1e",
    "hbq-multisample-human-direction-v1/two-pass.json": "306a9608c8f387ed1f4bad013bb8b8939c8885d004e82b1d9bb5e23a564bbbaf",
    "hbq-poetry-native-descriptive-20261101/matched-ranks.json": "e7236cda0d7dd18f8cb414cf4093da76d9ac71295a94fed7d1b614b4634f97b4",
    "hbq-p2-repeatability-pooled-20261115/facet-repeat.json": "e3f0835d840e09d699dce4c1b4d38555fcdd3fee2d87ebe15f258c7e26d82606",
    "hbq-evidence-census-pass-c-v1/profile-comparison.json": "571b8a9e27c1f6a530554e619eb30bf9fc965713bae0239cc5bc2f03ed850462",
    "hbq-graded-imagery-41-20261223/repeat.json": "94349771b2ac1a993b5c8d91eb06025a77fbee4f8af0ca6019f3649d0657e003",
    "hbq-multisample-human-direction-v1/depth-transfer.json": "c78716d44d2c97f1799d5b8e1a4679e7c929473fa8af172838b7222ccbb9afa8",
    "hbq-imagery-context-cross-v1/result.json": "135aeab181078d6c1c74cdf318f3180a7287029fce8d9c716b561705ddc53c5e",
    "hbq-imagery-detail-cross-v1/result.json": "f09ca7cb2577853336b5733a270186095e9139e3126745566481fed07dc59cd6",
    "hbq-imagery-bridge-v1/results.json": "0bacbf7a21042538da5e2a7391eb16eecdea0c0fdfa0d9edf591a1439083762e",
    "hbq-imagery-feature-v1/results.json": "7d8d06c38d7976d5c40aa801fcbf4de34b54df6a5ae70d479daa2445bdedfcb0",
    "hbq-graded-imagery-41-20261223/span-coverage.json": "a0aadc661d893b97b3b06f0175b0522f82c57ea17805f8be976b95b055eafbd3",
    "hbq-cohesentia-repeatability-20261215/cap.json": "b161a6ebf2d14d7a890f6c85cc145a69ea4e9eb5863d43d2c04bc14832ac1ea3",
    "hbq-graded-imagery-41-20261223/anchor-strength.json": "afb6718f153f8b8061ae237cbf524aada6bdafe9f1c49b5916ad9cc853e87cc8",
    "hbq-control-imagery-transfer-v1/results.json": "93952daa93056729973a83f4474295d27c7587e6369a800e835b40d1ddf70fc6",
    "hbq-imagery-increment-v1/results.json": "0a11749c859dce022a201283286a4d10ff2553dfea6303897916d1d30b15c3fb",
    "hbq-script-nonfiction-v1/aggregate.json": "c64c3257479e1ab246a9b5096a86cd45094c9667c327a11927b2e7a2f3aa36c3",
    "hbq-imagery-two-links-v1/aggregate.json": "0ca1213b2ae6b6d4828dbabf4f59cfa293f72965603ae51c5528130a73aa0ff9",
    "hbq-nonfiction-repair-v1/aggregate.json": "5a9c4651500ac929d0e7c81a9502dfd3fe9cf9175c65e62a58388072b3e810a2",
    "hbq-knowledge-order-v1/aggregate.json": "30e9c6f484271931419a134446f4c6f11246af144234dd3b0f1e896ee4d61879",
    "hbq-knowledge-transfer-v1/aggregate.json": "68f56db4697123767d2edc5687e8ad41b7c17b34dc9def25d8b69284cd716a22",
    "hbq-knowledge-distance-v1/aggregate.json": "af6cf0c8658e329fa41e0c10e0c249981d1fe66c8edb733ccfba350689a9f7a9",
    "hbq-voice-preservation-v1/aggregate.json": "c14089e5f92e948f157bb45c9ae404657912a0617f00208e7def8dfd467d96fd",
    "hbq-voice-crossover-v1/aggregate.json": "9a07d221de00b0884257b5e29e7baf2baa22a3d5bff48171e3031ed0b61931d5",
}
FIELDS = """study cohort method design planned_items matched_items score_count floor ceiling
rank_trials stable_strict reversed always_tied sometimes_tied drift_pct_points
reader_trials credit_first_or_mean credit_repeat strict_reader_rank_trials correct_both wrong_both
drift_pairs range_type drift_low drift_high stable_rate_low stable_rate_high
correct_both_rate_low correct_both_rate_high source stable_strict_rate net_stable
net_low net_high net_undefined_draws net_gain fixed_tie_gain remaining_gain
remaining_low remaining_high""".split()


def load(name):
    raw = (ROOT/name).read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!=PINS[name]:
        raise ValueError("Aggregate differs: "+name)
    return json.loads(raw)


def row(source,study,cohort,method,design,planned,n,count,floor,ceiling,trials,
        stable,reversed_count,tied,partial,drift,*,drift_pairs,bounds=None,net=None,**human):
    if (stable+reversed_count+tied+partial!=trials or n>planned or
            (floor is not None and floor+ceiling>count)):
        raise ValueError("Invalid partition: "+method)
    if human and human["correct_both"]+human["wrong_both"]>min(stable,human["strict_reader_rank_trials"]):
        raise ValueError("Stable human subset exceeds all stable ranks")
    result = dict(zip(FIELDS, (study,cohort,method,design,planned,n,count,floor,ceiling,
                              trials,stable,reversed_count,tied,partial,drift)))
    result["stable_strict_rate"] = stable/trials
    if human:
        margin = (human["correct_both"]-human["wrong_both"])/human["strict_reader_rank_trials"]
        result["net_stable"] = margin
        if net is not None:
            if not isclose(margin, net["point"] if "point" in net else net["mean"], abs_tol=1e-12):
                raise ValueError("Stable reader margin differs: "+method)
            result.update(net_low=net["ci95"][0], net_high=net["ci95"][1],
                          net_undefined_draws=net["undefined"])
    if bounds:
        result.update(range_type=bounds[0],drift_low=bounds[1][0],drift_high=bounds[1][1],
                      stable_rate_low=bounds[2][0],stable_rate_high=bounds[2][1],
                      correct_both_rate_low=bounds[3][0],correct_both_rate_high=bounds[3][1])
    return dict(result,source=source,drift_pairs=drift_pairs,**human)


def image_swaps(source, cohort, arm, axes, n):
    # Each comparison keeps one image fixed and changes its surrounding text.
    cells = {}
    for r in load(source)["rows"]:
        if arm:
            t,b,c,i,method = r["slot"]
            if method != arm or b < 2:  # earlier examples lack a second reading
                continue
            group = (b,i)
            scores = r["result"]
        else:
            b,i,c,*detail,t = r["slot"]
            group = (b,i,*detail)
            scores = r
        key = (group, i == c, t)
        if key in cells:
            raise ValueError("Duplicate image swap")
        cells[key] = (r["prompt_sha256"], scores)
    groups = sorted({g for g,_,_ in cells})
    if len(groups)*2 != n or len(cells) != n*2:
        raise ValueError("Image swap panel differs")
    for axis in axes:
        orders, changes, values = [], [], []
        for g in groups:
            sides = []
            for linked in (True, False):
                a,b = [cells[g,linked,t] for t in (0,1)]
                if a[0] != b[0]:
                    raise ValueError("Repeat prompt differs")
                x,y = a[1][axis], b[1][axis]
                sides.append((x,y))
                values.extend((x,y))
                changes.append(abs(x-y))
            orders.append(tuple(x-y for x,y in zip(*sides)))
        yield image_row(source, cohort, (arm+" " if arm else "")+axis, "fixed image", values, orders, changes)


def image_row(source, cohort, method, design, values, orders, changes):
    n = len(changes)
    return row(source,"Synthetic imagery",cohort,method,
               "two readings; "+design,n,n,len(values),values.count(0),values.count(3),
               len(orders),sum(a*b>0 for a,b in orders),sum(a*b<0 for a,b in orders),
               orders.count((0,0)),sum((a==0)!=(b==0) for a,b in orders),
               100*sum(changes)/(3*n),drift_pairs=n)


def fixed_object(source):
    records = load(source)["rows"]
    if len(records) != 48:
        raise ValueError("Incomplete sensory feature experiment")
    for arm in ("remove", "bridge"):
        cells = {}
        for r in records:
            t,b,c,i,method = r["slot"]
            if method == arm:
                cells[b,c,i,t] = r
        for axis in ("role", "vivid"):
            orders, changes, values = [], [], []
            for b in range(2):
                for c in range(2):
                    scores = []
                    for i in (c,1-c,2):
                        x,y = [cells[b,c,i,t] for t in (0,1)]
                        if x["prompt_sha256"] != y["prompt_sha256"]:
                            raise ValueError("Feature prompt changed")
                        pair = x["result"][axis], y["result"][axis]
                        values.extend(pair)
                        changes.append(abs(pair[0]-pair[1]))
                        scores.append(pair)
                    # Role contrasts two details; vividness compares each with plain.
                    for left,right in ([(0,1)] if axis=="role" else [(0,2),(1,2)]):
                        orders.append(tuple(x-y for x,y in zip(scores[left],scores[right])))
            yield image_row(source, "fixed object", arm+" "+axis, "fixed context", values, orders, changes)


def sensory_increment(source):
    cells = {tuple(r["slot"]):r for r in load(source)["rows"]}
    for arm in ("bridge", "increment"):
        for axis in ("vivid", "role"):
            pairs = {}
            for b in range(2):
                for i in range(4):
                    x,y = [cells[t,b,i,arm] for t in (0,1)]
                    if x["prompt_sha256"] != y["prompt_sha256"]:
                        raise ValueError("Sensory increment prompt changed")
                    pairs[b,i] = x["result"][axis], y["result"][axis]
            # Both clues vs each control for role; both detailed lines vs restatement for vivid.
            contrasts = ((0,1),(0,2),(3,1),(3,2)) if axis=="role" else ((0,1),(2,1))
            orders = [tuple(x-y for x,y in zip(pairs[b,i],pairs[b,j]))
                      for b in range(2) for i,j in contrasts]
            yield image_row(source, "sensory increment", arm+" "+axis, "line substitutions",
                            [v for pair in pairs.values() for v in pair], orders,
                            [abs(x-y) for x,y in pairs.values()])


def script_nonfiction(source):
    for form, panel in load(source).items():
        for arm, report in panel["methods"].items():
            for mode, profile in report["profiles"].items():
                endpoints = profile["endpoints"]
                n = profile["repeat_pairs"]
                name = arm if mode == "direct" else arm+" "+mode
                drift = profile["mean_abs_drift"]
                for kind in ("loss", "preserve"):
                    counts = Counter(profile[kind]["transitions"])
                    if sum(counts.values()) != 4:
                        raise ValueError("Expected four edit pairs per intent")
                    yield row(source, "Synthetic edits", form, name,
                              "two readings; "+kind+" ranks; all texts for drift and endpoints",
                              16, n, sum(x["assessed"] for x in endpoints),
                              sum(x["floor"] for x in endpoints), sum(x["ceiling"] for x in endpoints),
                              4-counts["missing"], counts["base_twice"]+counts["edit_twice"],
                              counts["flip"], counts["tied_twice"],
                              counts["tie_broken"]+counts["became_tied"],
                              100*drift/(6 if mode=="direct" else 1) if n else None, drift_pairs=n)


def rows():
    (metaphor,cohe,single,double,poetry,p2,lamp,imagery,depth,context,detail,bridge,feature,
     spans,caps,anchors,controls,increment,forms,links,repair,knowledge,transfer,distance,voice,crossover) = PINS
    d = load(cohe)
    n,h = d["stories"],d["strict_reader_pairs"]
    for k,x in d["methods"].items():
        o = x["pair_orders"]
        passes = list(x["passes"].values())
        yield row(cohe,"CoheSentia","selected",k,"two readings",n,n,2*n,
                  sum(v["exact_floor"] for v in passes),sum(v["exact_ceiling"] for v in passes),
                  comb(n,2),o["same_direction"],o.get("reversed",0),o.get("both_tied",0),
                  o.get("direction_to_tie",0)+o.get("tie_to_direction",0),x["absolute_drift"]["mean"],
                  drift_pairs=n,bounds=("stratified story bootstrap 95%",x["absolute_drift"]["ci95"],
                                        x["same_strict_order"]["ci95"],x["correct_both"]["ci95"]),
                  reader_trials=h,credit_first_or_mean=x["first_credit"]["mean"],
                  credit_repeat=x["second_credit"]["mean"],strict_reader_rank_trials=h,
                  correct_both=round(h*x["correct_both"]["mean"]),wrong_both=round(h*x["wrong_both"]["mean"]),
                  net=x["net_stable"])
    cohorts = load(single)["cohorts"]
    means = load(double)["cohorts"]
    focused = load(depth)["cohorts"]
    for name,c in cohorts.items():
        n = c["stories"]
        if focused[name]["stories"] != n:
            raise ValueError("HANNA transfer coverage mismatch")
        for src,arms,averaged in ((single,c["arms"],False),(double,means[name],True),
                                  (depth,focused[name]["arms"],False)):
            trials = comb(n,2)*(15 if averaged else 10)
            for k,x in arms.items():
                if averaged:
                    o = x["outcomes"]
                    correct,wrong = o["correct_both"],o["wrong_both"]
                    stable,rev,partial = correct+wrong,o["reversal"],o["one_tied"]
                    count,lo,hi = x["mean_scores"],x["floor"],x["ceiling"]
                    votes = x["directions"]
                    bounds = None
                else:
                    o = x["orders"]
                    stable,rev = o["same_strict"],o["reversed"]
                    partial = o["strict_to_tied"]+o["tied_to_strict"]
                    correct,wrong = x["correct_both"],stable-x["correct_both"]
                    count,lo,hi = x["scores"],x["exact_floor"],x["exact_ceiling"]
                    votes = x["reader_directions"]
                    bounds = ("omit one prompt",x["omit_prompt_range"]["drift"],
                              x["omit_prompt_range"]["strict_stability"],x["omit_prompt_range"]["correct_both"])
                credit = (votes["agree"]+.5*(sum(votes.values())-votes["agree"]-votes["reverse"]))/sum(votes.values())
                if not isclose(credit,x["metrics"]["reader_credit"]) or not isclose(stable/trials,x["metrics"]["strict_stability"]):
                    raise ValueError("HANNA rate mismatch")
                yield row(src,"HANNA",name,k,"disjoint two-grade means" if averaged else "five grades",
                          n,n,count,lo,hi,trials,stable,rev,o["both_tied"],partial,x["metrics"]["drift"],
                          bounds=bounds,drift_pairs=x["drift_pairs"],reader_trials=sum(votes.values()),credit_first_or_mean=credit,
                          strict_reader_rank_trials=trials,correct_both=correct,wrong_both=wrong)
    d = load(poetry)
    for name in ("overall","free_verse_imagery"):
        panel = d[name]
        c = panel["matched"]
        n = c["poems"]
        for k,x in c["methods"].items():
            low,high = x["scale"]
            yield row(poetry,"Synthetic poetry",name,k,"three cycles; settings vary",panel["planned"],
                      n,3*n,x["floor"],x["ceiling"],c["pairs"],x["stable_strict"],x["reversed"],
                      x["always_tied"],x["intermittent_tie"],100*x["mean_absolute_change"]/(high-low),
                      drift_pairs=c["cycle_contrasts"])
    d = load(p2)
    n = d["stories"]
    for k,x in d["methods"].items():
        o = x["ranks"]
        yield row(p2,"P2","short stories",k,"cycles 1 and 2",n,n,2*n,x["floor"],x["ceiling"],
                  comb(n,2),o.get("stable",0),o.get("reversed",0),o.get("both_tied",0),
                  o.get("one_tie",0),x["mean_absolute_points"],drift_pairs=n)
    d = load(lamp)
    n = d["common_passages"]
    for judge,methods in d["methods"].items():
        for rule,panels in methods.items():
            x = panels["common"]
            o,r,h = x["outcomes"],x["omit_group_range"],x["pairs"]
            correct,wrong = o["correct_both"],o["wrong_both"]
            yield row(lamp,"LAMP","Batch-3/5", "scene" if rule=="candidate" else rule,
                      judge+" two readings",12,n,x["scores"],x["floor"],x["ceiling"],
                      h,correct+wrong,o.get("reversed",0),o.get("both_tied",0),
                      o.get("one_tied",0),x["mean_absolute_drift"],drift_pairs=n,
                      bounds=("omit one group",r["drift"],r["stable_strict"],r["correct_both"]),
                      reader_trials=h,credit_first_or_mean=x["credit"]["main"],
                      credit_repeat=x["credit"]["repeat"],strict_reader_rank_trials=h,
                      correct_both=correct,wrong_both=wrong)


    d = load(imagery)
    n,h = d["poems"],d["strict"]
    for k,x in d["methods"].items():
        if k=="words":  # Fixed baseline, not repeated grading.
            continue
        o,e,s = x["ranks"],x["estimates"],x["endpoints"]
        yield row(imagery,"Poetry","reader imagery",k,"two readings",n,n,2*n,
                  sum(v["floor"] for v in s),sum(v["ceiling"] for v in s),
                  d["pairs"],o["stable_strict"],o["reversed"],o["tied_twice"],
                  o["became_tied"]+o["tie_broken"],e["drift_pct"]["point"],
                  drift_pairs=n,bounds=("poem and reader bootstrap 95%",e["drift_pct"]["ci95"],
                                        e["stable_fraction"]["ci95"],("","")),
                  reader_trials=h,credit_first_or_mean=e["first"]["point"],
                  credit_repeat=e["second"]["point"],strict_reader_rank_trials=h,
                  correct_both=x["correct_twice"],wrong_both=x["wrong_twice"],net=e["net_stable"])

    yield from image_swaps(context, "ending swaps", "", ("clarity","use"), 12)
    yield from image_swaps(detail, "ending swaps by detail", "", ("clarity","use"), 24)
    for arm in ("remove","bridge"):
        yield from image_swaps(bridge, "fresh line swaps", arm, ("vivid","role"), 8)
    yield from fixed_object(feature)

    data = load(metaphor)
    n = data["items"]
    for key, cohort in (("out", "alone"), ("inside", "in context"), ("gain", "change")):
        scale = 8 if key == "gain" else 4
        for method in ("direct", "link"):
            panel = data[key][method]
            e, r, p = panel["estimates"], panel["ranks"], panel["passes"]
            yield row(metaphor, "Italian literary metaphors", cohort, method, "two readings",
                      22, n, 2*n, sum(x["floor"] for x in p), sum(x["ceiling"] for x in p),
                      comb(n,2), r["stable_strict"], r["reversed"], r["tied_twice"], r["tied_once"],
                      100*e["drift"]["point"]/scale, drift_pairs=n,
                      bounds=("author bootstrap 95%", [100*v/scale for v in e["drift"]["ci95"]],
                              e["stable_rate"]["ci95"], e["correct_both_rate"]["ci95"]),
                      reader_trials=panel["strict"], credit_first_or_mean=e["credit0"]["point"],
                      credit_repeat=e["credit1"]["point"], strict_reader_rank_trials=panel["strict"],
                      correct_both=r["right_twice"], wrong_both=r["wrong_twice"],net=e["net"])

    for group, panel in load(spans)["groups"].items():
        n, h = panel["rated"], panel["strict"]
        cohort = "both questions cited" if group == "distinct" else "any imagery citation"
        for method, x in panel["methods"].items():
            floor = ceiling = drift = None
            limits = ("", "")
            if "scale_range" in x:
                floor, ceiling = sum(x["floor"]), sum(x["ceiling"])
                factor = 100/x["scale_range"]
                drift = factor*x["drift_raw"]["point"]
                limits = [factor*v for v in x["drift_raw"]["ci95"]]
            yield row(spans,"Poetry",cohort,method,"two readings; strict reader pairs",41,n,2*n,
                      floor,ceiling,h,x["right"]+x["wrong"],x["flips"],x["tied_twice"],
                      x["tied_once"],drift,drift_pairs=n,net=x["net"],
                      bounds=("poem and reader bootstrap 95%",limits,("",""),("","")),
                      reader_trials=h,credit_first_or_mean=x["credit"][0]["point"],
                      credit_repeat=x["credit"][1]["point"],strict_reader_rank_trials=h,
                      correct_both=x["right"],wrong_both=x["wrong"])


    data = load(caps)
    for key in ("negative","both"):
        x = data["methods"][key]
        r, o = x["ranks"], x["outcomes"]
        n,h = x["matched_items"],x["strict_reference_pairs"]
        point,low,high = x["estimates"]["net_stable"]
        yield row(caps,"CoheSentia","selected","cap_"+key,"two readings; citation cap",
                  x["planned_items"],n,2*n,sum(x["floor"]),sum(x["ceiling"]),x["rank_trials"],
                  r["stable_strict"],r["reversed"],r["tied_twice"],r["tie_broken"]+r["became_tied"],
                  x["mean_absolute_drift_pct_points"],drift_pairs=n,
                  bounds=("stratified story bootstrap 95%",("",""),("",""),("","")),
                  reader_trials=h,credit_first_or_mean=x["first_credit"],credit_repeat=x["repeat_credit"],
                  strict_reader_rank_trials=h,correct_both=o["right_twice"],wrong_both=o["wrong_twice"],
                  net=dict(point=point,ci95=[low,high],undefined=data["undefined"]))

    data = load(anchors)
    n,h = data["rated"],data["all"]["strict"]
    methods = data["all"]["methods"]
    for name,x in methods.items():
        if "net" not in x:
            continue  # A fixed lookup has no repeat grades.
        base = methods[name.split("_")[0]]
        d = base["drift_pct"]
        result = row(anchors,"Poetry","rated imagery",name,"two readings; strict reader pairs",
                     41,n,2*n,base["floor"],base["ceiling"],h,x["right"]+x["wrong"],x["flips"],
                     x["tied_twice"],x["tied_once"],d["point"],drift_pairs=n,net=x["net"],
                     bounds=("poem and reader bootstrap 95%",d["ci95"],("",""),("","")),
                     reader_trials=h,credit_first_or_mean=x["credit"][0]["point"],
                     credit_repeat=x["credit"][1]["point"],strict_reader_rank_trials=h,
                     correct_both=x["right"],wrong_both=x["wrong"])
        if "fixed" in x:
            gain = result["net_stable"]-base["net"]["point"]
            if not isclose(gain,x["fixed"]["point"]+x["remaining"]["point"],abs_tol=1e-12):
                raise ValueError("Tie-break gain differs: "+name)
            result.update(net_gain=gain,fixed_tie_gain=x["fixed"]["point"],
                          remaining_gain=x["remaining"]["point"],remaining_low=x["remaining"]["ci95"][0],
                          remaining_high=x["remaining"]["ci95"][1])
        yield result


    data = load(controls)
    shared = data["comparison"]["panels"]["shared"]
    for name, report in data["repeats"].items():
        ranks, outcomes = report["ranks"], report["outcomes"]
        method = shared["methods"][name]
        n = report["matched_items"]
        h = report["strict_reference_pairs"]
        if n != 27 or h != shared["strict"] or report["rank_trials"] != comb(n, 2):
            raise ValueError("Control panel differs")
        yield row(controls, "Non-poetic controls", "seven words", name,
                  "two readings; shared readers per pair", report["planned_items"], n, 2*n,
                  sum(report["floor"]), sum(report["ceiling"]), report["rank_trials"],
                  ranks["stable_strict"], ranks["reversed"], ranks["tied_twice"],
                  ranks["became_tied"] + ranks["tie_broken"], report["mean_absolute_drift_pct_points"],
                  drift_pairs=n, net=method["net_stable"],
                  bounds=("text and reader bootstrap 95%", ("", ""), ("", ""), ("", "")),
                  reader_trials=h, credit_first_or_mean=report["first_credit"],
                  credit_repeat=report["repeat_credit"], strict_reader_rank_trials=h,
                  correct_both=outcomes["right_twice"], wrong_both=outcomes["wrong_twice"])


    yield from sensory_increment(increment)
    yield from script_nonfiction(forms)
    data = load(links)
    for arm in ("bridge", "two"):
        r = data[arm]
        for name, counts in {"role":r["contrasts"], **r.get("separate",{})}.items():
            score = r["scores"][name]
            c = Counter(counts)
            design = "single link vs neither" if name=="role" else "other end fixed"
            yield row(links, "Synthetic imagery", "two links", arm+" "+name,
                      "two readings; "+design, 16, 16, 32, sum(score["floor"]), sum(score["ceiling"]),
                      8, c["win"]+c["loss"], c["flip"], c["tied_twice"], c["tied_once"],
                      100*score["mean_absolute_drift"]/3, drift_pairs=16)

    data = load(repair)
    for kind in ("partial","final"):
        for name, method in data[kind]["methods"].items():
            score = data["summary"]["individual" if name=="target" else name]
            c = Counter(method["transitions"])
            n = score["planned"]
            yield row(repair, "Synthetic repairs", "nonfiction", name,
                      "two readings; "+kind+" repairs; all scores for drift and endpoints",
                      n, score["matched"], sum(n-x["missing"] for x in score["passes"]),
                      sum(x["floor"] for x in score["passes"]), sum(x["ceiling"] for x in score["passes"]),
                      8-c["missing"], c["improved"]+c["worse"], c["reversed"], c["tied_twice"],
                      c["tied_once"], 100*score["drift"]/(6 if name=="direct" else 1),
                      drift_pairs=score["matched"])

    yield from timing_rows(knowledge, "Synthetic knowledge")
    yield from timing_rows(transfer, "Synthetic knowledge transfer")
    yield from timing_rows(distance, "Synthetic distant knowledge")
    data = load(voice)
    for arm in ("general","contrast"):
        score = data[arm]
        ends = score["endpoints"]
        yield binary_row(voice, "Synthetic voice", "fixed anchor status", arm,
                         "two readings; retained vs changed voice", score, 24,
                         sum(x.get("lost",0) for x in ends), sum(x.get("kept",0) for x in ends),
                         score["drift"])


    data = load(crossover)
    for arm in ("voice","overall"):
        score = data[arm]
        r = Counter(score["repeat"])
        stable = r["match->match"] + r["other->other"]
        reverse = r["match->other"] + r["other->match"]
        tied = r["TIE->TIE"]
        partial = sum(r[k] for k in ("TIE->match","TIE->other","match->TIE","other->TIE"))
        ends = Counter(score["ends"][0]) + Counter(score["ends"][1])
        n = score["matched"]
        yield row(crossover,"Synthetic voice crossover","fixed original and order",arm,
                  "two readings; source match 1, other 0, tie 0.5",24,n,
                  48-ends["CANNOT_ASSESS"],ends["other"],ends["match"],n,
                  stable,reverse,tied,partial,100*score["drift"] if n else None,drift_pairs=n)


def timing_rows(study, label):
    data = load(study)
    for arm in ("general","linked"):
        score = data[arm]
        ends = score["endpoints"]
        yield binary_row(study, label, "known timing", arm,
                         "two readings; consistent vs contradictory within display order",
                         score, 16, sum(x["floor"] for x in ends), sum(x["ceiling"] for x in ends),
                         score["mean_drift"])


def binary_row(study, label, cohort, arm, design, score, planned, floor, ceiling, drift):
    c = Counter()
    for transition,n in score["rank_transitions"].items():
        a,b = transition.split("->")
        if "missing" in (a,b):
            c["missing"] += n
        elif a==b:
            c["tied" if a=="tie" else "stable"] += n
        else:
            c["partial" if "tie" in (a,b) else "reversed"] += n
    return row(study,label,cohort,arm,design,planned,score["matched"],floor+ceiling,
               floor,ceiling,planned//2-c["missing"],c["stable"],c["reversed"],c["tied"],
               c["partial"],100*drift if score["matched"] else None,drift_pairs=score["matched"])


if __name__=="__main__":
    records = list(rows())
    writer = csv.DictWriter(sys.stdout,fieldnames=FIELDS,lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
