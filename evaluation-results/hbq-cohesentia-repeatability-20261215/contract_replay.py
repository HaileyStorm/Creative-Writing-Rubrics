"""Recheck both saved story readings against source checkout, without dispatch."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

from joint_repeat import analyze, source
from passages import index, read, PIN

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from hbqrs import runner as r
from hbqrs.decision_readiness import decision_readiness
from hbqrs.selector_integrity import admit_bundle_selectors, resolve_selector_policy

SECOND = "e4dea26be18857189c8f9d44a1bca4c3884ab6a29625a6238073974852611901"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def checked(path, pin):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest()==pin, "Different "+path.name)
    return raw


def session(record, sessions):
    meta = record["reported"]
    key = meta["session_id"]
    check(key and key not in sessions and meta["model"]=="gpt-6.1-sol"
          and meta["reasoning_effort"]=="high", "Session mismatch")
    sessions.add(key)


def replay(first, second, bundle):
    load = source["load"]
    repeat = load(second/"predictions.private.json","repeat")
    plan = load(second/"prepared-v1/plan.json","plan")
    original = load(first/"predictions-v1.private.json","first")
    refs = load(first/"references-v1.private.json","reference")
    banks = index(first,"live-cohesentia-v1"), index(second,"live-repeatability-v1")
    commitment = sha256()
    seals = sha256()
    for key in sorted(banks[1]):
        for bank in banks:
            read(bank[key],commitment,Counter())
        seals.update(sha256((banks[1][key][2].parent.parent/"completed.json").read_bytes()).digest())
    check(commitment.hexdigest()==PIN and seals.hexdigest()==SECOND, "Different retained inputs")
    pins = plan["pins"]
    registry = ROOT/"registry/all_modules.json"
    checked(registry,pins["registry"])
    modules = r.load_modules(registry)
    spec = json.loads(checked(bundle,pins["bundle"]))
    selector,_ = resolve_selector_policy(None)
    admit_bundle_selectors(modules,spec,selector)
    modules,spec,weights = r.materialize_weight_profile(modules,spec)
    check(r._bundle_profile_judge_context(spec,modules) is None and weights["identity"], "Profile changed")
    binary = r._read_text_record(ROOT/"prompts/judge/BINARY_EVALUATION_PROMPT.md")["text"]
    sessions, counts = set(), Counter()
    for case,row in zip(plan["cases"],repeat["rows"],strict=True):
        aid = case["artifact_id"]
        old = original["rows"][case["source_ordinal"]-1]
        check(old["story_sha256"]==case["story_sha256"], "Story join")
        for prefix,bank in zip(("first_","second_"),banks):
            prepared,raw,verdicts = bank[case["story_sha256"]]
            run = json.loads(raw)
            cfg = run["configuration"]
            base = verdicts.parent
            marker = (base.parent/"completed.json").read_bytes()
            if prefix=="first_":
                check(sha256(marker).hexdigest()==old["completion_sha256"],"Original seal")
            seal = json.loads(marker)
            task = json.loads(checked(prepared/"contract.json",case["contract_sha256"]))
            batch = r.compiled_questions(r.compile_bundle(modules,spec,task_contract=task))
            ids = [q["question"]["id"] for q in batch]
            check(ids==case["question_ids"] and len(ids)==7 and all(q["role"]=="domain" for q in batch),
                  "Question order")
            check(cfg["selector_policy"]==selector and cfg["batch_size"]==12 and cfg["temperature"] is None
                  and cfg["prompt_rendering_version"]==r.PROMPT_RENDERING_VERSION
                  and cfg["response_json_policy"]==r.RESPONSE_JSON_FINITE_POLICY
                  and cfg["evidence_normalization_policy"]==r.EVIDENCE_NORMALIZATION_POLICY,
                  "Runner settings")
            story,title = [r._read_text_record(prepared/name) for name in ("story.txt","title.txt")]
            check(title["sha256"]==case["title_sha256"],"Title")
            prompt = r._render_prompt(binary_prompt=binary,artifact=story,contexts=[title],
                bundle_id=spec["bundle_id"],artifact_id=aid,questions=batch,
                task_contract_context=r._task_contract_judge_context(task),provider="codex",model="gpt-6.1-sol")
            cp = json.loads(checked(base/"responses/batch-0001.json",seal["cwr"]["checkpoint_sha256"]))
            check(sha256(prompt.encode()).hexdigest()==case["cwr_prompt_sha256"]==cp["effective_prompt_sha256"]
                  and cp["accepted_attempt"]==1, "Prompt or attempt")
            check(r._batch_schema_plan(ids,12)[1][1]==checked(base/"responses/schemas/batch-0001.json",
                  case["cwr_schema_sha256"]), "Schema")
            session(cp["provider"],sessions)
            response = checked(base/"responses/batch-0001.attempt-0001.message.json",cp["response_sha256"])
            audit = []
            actual = r._normalize_batch(r._parse_model_json(response.decode(),policy=r.RESPONSE_JSON_FINITE_POLICY),
                expected_ids=ids,artifact_id=aid,bundle_id=spec["bundle_id"],judge_id="codex:gpt-6.1-sol",
                run_id=run["run_id"],artifact_text=story["text"],context_texts=[title["text"]],
                normalization_policy=r.EVIDENCE_NORMALIZATION_POLICY,repair_audit=audit)
            saved = [json.loads(v) for v in checked(verdicts,seal["cwr"]["verdicts_sha256"]).splitlines()]
            check(actual==saved==cp["normalized_verdicts"] and audit==cp["normalization_audit"]
                  and {v["question_id"]:v["verdict"] for v in actual}==row[prefix+"states"],"Verdicts")
            admit = r.scoring_v2.prepare_import_admission(modules,spec,artifact_id=aid,task_contract=task,
                                                         admission_policy=r.VERDICT_ADMISSION_POLICY)
            check(admit(actual)["omitted_questions"]==0, "Incomplete admission")
            score = r.score_bundle(modules,spec,actual,artifact_id=aid,task_contract=task)
            score["weight_profile"] = weights
            check(score==json.loads(checked(base/"score.json",seal["cwr"]["score_sha256"])) and
                  score["final_score"]["observed"]==row[prefix+"canonical"],"Score mismatch")
            numerator = denominator = F()
            for q in score["domains"][0]["questions"]:
                if q["verdict"] not in ("YES","NO"):
                    continue
                w,p = F(str(q["weight"])), F(str(q["confidence"]))
                numerator += w*(p if q["verdict"]=="YES" else 1-p)
                denominator += w
            check(numerator/denominator==F(row[prefix+"projection"]), "Projection differs")
            direct = base.parent/"direct"
            checked(prepared/"direct-prompt.txt",case["direct_prompt_sha256"])
            checked(direct/"schema.json",plan["direct_schema_sha256"])
            provider = json.loads(checked(direct/"provider.json",seal["direct"]["provider_sha256"]))
            session(provider,sessions)
            check(json.loads((direct/"started.json").read_bytes())["prompt_sha256"]==case["direct_prompt_sha256"],
                  "Direct prompt mismatch")
            msg = checked(direct/"responses/batch-0001.attempt-0001.message.json",seal["direct"]["response_sha256"])
            check(json.loads(msg)=={"coherence":row[prefix+"direct"]},"Direct rating mismatch")
            counts["readings"] += 1
            counts["fully_assessed"] += int(decision_readiness(score)["fully_assessed"])
            counts["verdicts"] += len(actual)
            counts["normalization_repairs"] += len(audit)
    result = analyze(repeat,plan,original,refs)
    published = json.loads(Path(__file__).with_name("joint-repeat.json").read_bytes())
    for item in (result,published):
        item.pop("numpy")
    check(json.loads(json.dumps(result))==published,"Reader analysis changed")
    return dict(counts=counts, sessions=len(sessions), strict_pairs=result["strict_reader_pairs"],
                admission=r.VERDICT_ADMISSION_POLICY, selector=selector, prompt_version=r.PROMPT_RENDERING_VERSION)


if __name__ == "__main__":
    print(json.dumps(replay(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
