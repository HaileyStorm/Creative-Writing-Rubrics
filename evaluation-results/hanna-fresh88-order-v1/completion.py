"""Inspect historical completion declarations, accepted prompts and verdicts offline."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from floor import load
from judges import historical, JUDGES
from hbqrs.runner import _task_contract_judge_context, _render_prompt

MODULE = "penalty.unflagged_incomplete"
LEAVES = ("status", "unit", "truncation")


def check(ok):
    if not ok:
        raise ValueError("Historical run binding differs")


def analyze(development, paired, grok, sol, contracts):
    load(development, paired, grok, sol)
    _, index = historical(development, paired)
    modules = json.loads((Path(__file__).resolve().parents[2]/"registry/all_modules.json").read_bytes())
    module, = [m for m in modules if m["module_id"]==MODULE]
    questions = [dict(question=q, module_id=MODULE, role="penalty") for q in module["tree"][0]["children"]]
    records = {k:Counter() for k in JUDGES}
    shared = {k:Counter() for k in LEAVES}
    binding = sha256()
    for key in sorted(index):
        raw = (contracts/key/"task-contract.json").read_bytes()
        contract = json.loads(raw)
        check(contract["artifact_id"]==key)
        context = contract["context"]
        check(context["completion_status"]=="complete" and context["declared_scope"]=="complete short story")
        binding.update(sha256(raw).digest())
        current = _render_prompt(binary_prompt="", artifact={"name":"sample","text":""}, contexts=[],
            bundle_id="prose.short_story", artifact_id=key, questions=questions,
            task_contract_context=_task_contract_judge_context(contract))
        check('"completion_status": "complete"' in current and '"declared_scope": "complete short story"' in current)
        check(all(q["question"]["id"] in current for q in questions))
        states = []
        for judge, folder in zip(JUDGES, (grok/key/"run-01", sol/key)):
            counts = records[judge]
            config = json.loads((folder/"run.json").read_bytes())["configuration"]
            check(config["artifact_id"]==key and config["bundle_id"]=="prose.short_story"
                  and config["task_contract"]["sha256"]==sha256(raw).hexdigest())
            score = json.loads((folder/"score.json").read_bytes())
            penalty, = [r for r in score["penalties"] if r["module_id"]==MODULE]
            answers = {}
            for n in (5,6):
                stem = folder/"responses"/f"batch-{n:04d}"
                result = json.loads(stem.with_suffix(".json").read_bytes())
                base = gzip.decompress(stem.with_suffix(".prompt.txt.gz").read_bytes())
                check(sha256(base).hexdigest()==result["base_prompt_sha256"])
                prompt = base
                if result["accepted_attempt"]!=1:
                    counts["retry"] += 1
                    prompt = stem.with_suffix(f'.attempt-{result["accepted_attempt"]:04d}.prompt.txt').read_bytes()
                    check(prompt.startswith(base))
                check(sha256(prompt).hexdigest()==result["effective_prompt_sha256"])
                binding.update(sha256(prompt).digest())
                counts["batches"] += 1
                counts["field"] += b"completion_status" in prompt
                counts["scope"] += b"complete short story" in prompt.lower()
                for v in result["normalized_verdicts"]:
                    q = v["question_id"]
                    if q.startswith(MODULE+"."):
                        check(q in result["question_ids"] and q.encode() in base and q not in answers)
                        answers[q] = v["verdict"]
            check(answers=={q["question_id"]:q["verdict"] for q in penalty["questions"]})
            state = tuple(answers[MODULE+"."+k] for k in LEAVES)
            check(penalty["cap_points"]==8 and all(q["weight"]==3 for q in penalty["questions"]))
            def points(values):
                return 8*values.count("NO")/max(1,values.count("YES")+values.count("NO"))
            before, after = points(state), points(state[1:])
            check(abs(before-penalty["deduction"]["observed"])<.000051)
            counts["lower_without_status"] += after<before
            counts["higher_without_status"] += after>before
            counts["removed_without_status"] += before>0 and after==0
            states.append(state)
            counts["/".join(state)] += 1
            counts["all_no"] += state==("NO",)*3
            counts["only_status_no"] += state[0]=="NO" and state.count("NO")==1
            counts["floor_all_no"] += score["final_score"]["observed"]==0 and state==("NO",)*3
        for k,a,b in zip(LEAVES,*states):
            shared[k][a+"/"+b] += 1
    check(binding.hexdigest()=="599347a44c01f2d11a822936d86b5638d225e0459a975f407d4926e44647668f")
    return dict(stories=len(index), historical=records, cross=shared, current_context_checks=len(index),
                contract_prompt_sha256=binding.hexdigest())


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
