"""Offline comparison of confirmed artifact locations for repeated YESs."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from contract_replay import FIRST, REPEAT, PLAN, ROOT, load, read, runner
from hbqrs.editorial_findings import compare_readings


def analyze(study,first,repeat):
    prep = study/"prepared-v1"
    plan = load(prep/"plan.json",PLAN)
    pins = plan["pins"]
    registry = ROOT/"registry/all_modules.json"
    read(registry,pins["registry"])
    modules,bundle,_ = runner.materialize_weight_profile(
        runner.load_modules(registry),load(prep/"bundle.json",pins["bundle"]))
    compiled = runner.compile_bundle(modules,bundle)
    context = read(prep/"context.presented.txt",pins["context"]).encode()
    panels = [load(study/name,pin)["rows"] for name,pin in
              (("predictions-v1.private.json",FIRST),("repeat-v1.private.json",REPEAT))]
    counts = defaultdict(Counter)
    for case,a,b in zip(plan["cases"],*panels,strict=True):
        cid = case["case_id"]
        poem = read(prep/cid/"story.txt",case["story_sha256"]).encode()
        runs = []
        for live,row in ((first,a),(repeat,b)):
            if row["case_id"]!=cid:
                raise ValueError("Different case")
            seal = load(live/cid/"cwr.admitted.json",row["cwr"]["admission_sha256"])["seal"]
            dest = live/cid/"cwr"
            raw = read(dest/"verdicts.jsonl",seal["verdicts_sha256"])
            runs.append((json.loads((dest/"run.json").read_bytes()),
                         [json.loads(line) for line in raw.splitlines()]))
        result = compare_readings(compiled,runs,strength_passages=True,
                                  source_bytes={"artifact":poem,"context:1":context})
        for item in result["findings"]:
            key = item["question_id"].split(".")[-1]
            if item["reading_states"]==["YES","YES"]:
                pair, = item["yes_passage_comparisons"]
                counts[key][pair["relation"]] += 1
            else:
                counts[key]["not_both_yes"] += 1
    return dict(questions=counts,all=sum(counts.values(),Counter()))


if __name__=="__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
