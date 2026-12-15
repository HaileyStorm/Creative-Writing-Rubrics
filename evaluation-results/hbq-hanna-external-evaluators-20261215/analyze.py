"""Matched post-hoc aggregate for three previously exposed HANNA pairs."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys

parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--visualization-root',type=Path,required=True); parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
R=args.visualization_root.resolve()/'hanna-thirdparty-20261215'
MID=R.parent/"hanna-sol61-serial-20261130/hanna-matched10-fixed-midpoint-20261202"
sys.path.insert(0,str(MID))
import midpoint as m
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def read(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError("Changed input")
    return raw

metadata=json.loads(read(R/"matched-ten-pair-metadata.private.json","9842fddf40c66bc1a1edfe77a19ca73c3539596b29b063ff334d12b7e8aea0dc"))
read(R/"calibration-source-identity-v2.json","efc643f71d3f21ee1f250d3209578b3ca6d41a38e5c5bfa2a0713b6938cfc07d")
sourcepins=["94a4b938348a076db2d389ffc1420b62412020f34790ff76fbad6424e2d70716",
            "65c826784c6eddc390acc2ad8c755b8313e85a5112facbee619e152aefb38687",
            "8dba697c24d3e07056822c246ec1401d3008dab09a797dd07035fa4b08339603"]
workers={"w_gemini-pro-analyze-rate","w_gemini-pro-rate-explain","w_gemini-pro-score-only",
         "w_gpt-3.5-turbo-0125","w_gpt-3.5-turbo-0125-analyze-rate","w_gpt3.5_rate_explain"}
captured,report,items,sources,reference_pin=m.preflight(SimpleNamespace(source_sha256="028bcb0ecb1d5cf61b41f8a14cab17e728e20442caa11d1d22f8f58328d03de0",references=m.REFERENCE))
models={case:m.model_scalars(captured.read(*src["score"]),captured.read(*src["terminal"]),items[case]) for case,src in sources.items()}
refs=m.project_references(captured.read(m.REFERENCE,reference_pin),items)
captured.stable()
by_id={item["item_id"]:case for case,item in items.items()}
counts={name:Counter() for name in ["cwr","compact",*sorted(workers)]}
human_ties=0; label_disagreements=0; scalar={"cwr":[],"compact":[]}
def sign(a,b):return (a>b)-(a<b)
for index,pair in enumerate(metadata["pairs"],1):
    a,b=pair
    case_a,case_b=by_id[a["item_id"]],by_id[b["item_id"]]
    if items[case_a]["prompt_group_id"]!=items[case_b]["prompt_group_id"]:raise ValueError("Group differs")
    data=json.loads(read(R/f"calibration-search-{index:02}.private.json",sourcepins[index-1]))
    rows=data["matched"]
    if data["other_pair_labels_decoded"] is not False or len(rows)!=6 or {r["worker"] for r in rows}!=workers or len({r["task"] for r in rows})!=1:
        raise ValueError("Evaluator inventory differs")
    if len({r["human_label"] for r in rows})!=1:raise ValueError("Human labels disagree")
    reference=sign(sum(refs[case_a].values(),Fraction()),sum(refs[case_b].values(),Fraction()))
    if not reference:
        human_ties+=1
        continue
    r0=rows[0]
    if {r0["generator_1"],r0["generator_2"]}!={a["model"],b["model"]}:raise ValueError("Model identity differs")
    def orient(row,key):
        if {row["generator_1"],row["generator_2"]}!={a["model"],b["model"]} or type(row[key]) is not int or row[key] not in (0,1):raise ValueError("Evaluator row differs")
        winner=row["generator_1"] if row[key]==0 else row["generator_2"]
        return 1 if winner==a["model"] else -1
    if orient(r0,"human_label")!=reference:label_disagreements+=1
    for name in ("cwr","compact"):
        scalar[name].extend((models[case_a][name],models[case_b][name]))
        predicted=sign(models[case_a][name],models[case_b][name])
        counts[name]["tie" if predicted==0 else "agree" if predicted==reference else "opposite"]+=1
    for row in rows:
        predicted=orient(row,"llm_label")
        counts[row["worker"]]["agree" if predicted==reference else "opposite"]+=1
if label_disagreements:raise ValueError("Third-party human direction differs from original six-dimensional mean")
result={"policy":"hanna_three_pair_external_evaluator_development_v1","planned_matched_pairs":3,
        "strict_composite_pairs":3-human_ties,"human_composite_ties_excluded":human_ties,
        "third_party_human_direction_disagreements":label_disagreements,
        "matched_scalar_endpoints":{
            "cwr":{"n":len(scalar["cwr"]),"floor":sum(x==0 for x in scalar["cwr"]),"near_floor":sum(x<=10 for x in scalar["cwr"]),"ceiling":sum(x==100 for x in scalar["cwr"]),"near_ceiling":sum(x>=90 for x in scalar["cwr"])},
            "compact":{"n":len(scalar["compact"]),"floor":sum(x==1 for x in scalar["compact"]),"near_floor":sum(x<=Fraction(7,5) for x in scalar["compact"]),"ceiling":sum(x==5 for x in scalar["compact"]),"near_ceiling":sum(x>=Fraction(23,5) for x in scalar["compact"])}},
        "counts":{k:{"agree":c["agree"],"tie":c["tie"],"opposite":c["opposite"],
                      "n":sum(c.values()),"credit":float(Fraction(2*c["agree"]+c["tie"],2*sum(c.values()))) if sum(c.values()) else None} for k,c in counts.items()},
        "limitations":["Only three previously exposed, availability-selected pairs; shared readers, prompts and dimensions.",
                       "Reference is equal-weighted average of six reader-rating dimensions, not six independent human votes or expert quality.",
                       "Third-party task identified by exact prompt/generator labels and the original source has one story per selected prompt/generator; third-party prompt construction/text identity is not independently attested.",
                       "Third-party evaluates two stories twice and randomly breaks equal sums; reported binary labels hide model ties.",
                       "Historical GPT/Gemini pairwise prompts and models differ from CWR/compact scalar judgments; no native third-party receipts.",
                       "Not unused confirmation, a population estimate, or a promotion."],
        "source_pins":sourcepins,"provider_contact":False}
payload=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with args.output.open("xb") as f:f.write(payload)
print(json.dumps({"sha256":sha(payload),"strict_pairs":result["strict_composite_pairs"],"human_ties":human_ties,"counts":result["counts"]}))
