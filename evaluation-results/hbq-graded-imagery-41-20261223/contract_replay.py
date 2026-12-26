"""Offline contract replay. No provider calls, resume or score-file writes."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from combine import REPEAT
from repeat_metrics import FIRST, PLAN, load

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"src"))
from hbqrs import runner
from hbqrs.core import HBQError
from hbqrs.decision_readiness import decision_readiness
from hbqrs.selector_integrity import admit_bundle_selectors, resolve_selector_policy


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, pin):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == pin, "Changed "+path.name)
    return raw.decode("utf8")


def replay(study, first, repeat):
    prep = study/"prepared-v1"
    plan = load(prep/"plan.json", PLAN)
    pins = plan["pins"]
    registry = ROOT/"registry/all_modules.json"
    read(registry, pins["registry"])
    bundle = load(prep/"bundle.json", pins["bundle"])
    selector, _ = resolve_selector_policy(None)
    coverage = runner.coverage_boundary.resolve_policy(None,None)
    modules = runner.load_modules(registry)
    admit_bundle_selectors(modules,bundle,selector)
    modules, bundle, weights = runner.materialize_weight_profile(modules,bundle)
    qs = runner.compiled_questions(runner.compile_bundle(modules,bundle))
    ids = [q["question"]["id"] for q in qs]
    require(len(set(ids)) == len(ids) == 6 and all(q["role"]=="domain" for q in qs), "Bundle changed")
    profile = runner._bundle_profile_judge_context(bundle,modules)
    require(profile is None and weights["identity"], "Profile changed")
    context = read(prep/"context.presented.txt", pins["context"])
    binary = runner._read_text_record(ROOT/"prompts/judge/BINARY_EVALUATION_PROMPT.md")["text"]
    _, schemas = runner._batch_schema_plan(ids,12)
    projections = [load(study/name, pin)["rows"] for name,pin in
                   (("predictions-v1.private.json",FIRST),("repeat-v1.private.json",REPEAT))]
    sessions = set()
    counts = Counter()
    for case,a,b in zip(plan["cases"],*projections,strict=True):
        cid, aid = case["case_id"],case["artifact_id"]
        poem = read(prep/cid/"story.txt",case["story_sha256"])
        prompt = runner._render_prompt(binary_prompt=binary,artifact={"name":"story.txt","text":poem},
            contexts=[{"name":"context.presented.txt","text":context}],bundle_id=bundle["bundle_id"],
            artifact_id=aid,questions=qs,provider="codex",model="gpt-6.1-sol").encode()
        require(sha256(prompt).hexdigest()==case["cwr_prompt_sha256"], "Rendered prompt changed")
        require(sha256(schemas[1]).hexdigest()==case["cwr_schema_sha256"], "Response schema changed")
        admit = runner.scoring_v2.prepare_import_admission(modules,bundle, artifact_id=aid,
                    task_contract=None,admission_policy=runner.VERDICT_ADMISSION_POLICY)
        for live,row in ((first,a),(repeat,b)):
            require(row["case_id"]==cid and row["story_sha256"]==case["story_sha256"], "Different poem")
            seal = load(live/cid/"cwr.admitted.json",row["cwr"]["admission_sha256"])["seal"]
            dest = live/cid/"cwr"
            config = json.loads((dest/"run.json").read_bytes())["configuration"]
            require(config["selector_policy"]==selector and
                    runner.coverage_boundary.resolve_policy(None,config)==coverage and
                    config["prompt_rendering_version"]==runner.PROMPT_RENDERING_VERSION and
                    config["response_json_policy"]==runner.RESPONSE_JSON_FINITE_POLICY and
                    config["evidence_normalization_policy"]==runner.EVIDENCE_NORMALIZATION_POLICY and
                    config["batch_size"]==12 and config["temperature"] is None, "Run policy differs")
            checkpoint = load(dest/"responses/batch-0001.json",seal["checkpoint_sha256"])
            require(checkpoint["accepted_attempt"]==1 and checkpoint["question_ids"]==ids and
                    checkpoint["effective_prompt_sha256"]==case["cwr_prompt_sha256"] and
                    gzip.decompress((dest/"responses/batch-0001.prompt.txt.gz").read_bytes())==prompt and
                    (dest/"responses/schemas/batch-0001.json").read_bytes()==schemas[1], "Changed batch")
            meta = checkpoint["provider"]["reported"]
            sid = meta["session_id"]
            require(sid and sid not in sessions and meta["model"]=="gpt-6.1-sol"
                    and meta["reasoning_effort"]=="high", "Session mismatch")
            sessions.add(sid)
            raw = read(dest/"responses/batch-0001.attempt-0001.message.json",checkpoint["response_sha256"])
            saved = [json.loads(line) for line in
                     read(dest/"verdicts.jsonl",seal["verdicts_sha256"]).splitlines()]
            audit = []
            actual = runner._normalize_batch(
                runner._parse_model_json(raw,policy=runner.RESPONSE_JSON_FINITE_POLICY),
                expected_ids=ids,artifact_id=aid,bundle_id=bundle["bundle_id"],
                judge_id="codex:gpt-6.1-sol",run_id=saved[0]["run_id"],artifact_text=poem,
                context_texts=[context],normalization_policy=runner.EVIDENCE_NORMALIZATION_POLICY,
                repair_audit=audit)
            require(actual==saved==checkpoint["normalized_verdicts"] and
                    audit==checkpoint["normalization_audit"], "Normalization differs")
            counts["verdicts"] += len(actual)
            counts["repairs"] += len(audit)
            try:
                admitted = admit(actual)
            except HBQError:
                counts["rejected"] += 1
            else:
                require(admitted["omitted_questions"]==0, "Incomplete strict admission")
                counts["strict_import"] += 1
            score = runner.score_bundle(modules,bundle,actual,artifact_id=aid)
            runner.coverage_boundary.apply_policy(score,modules,bundle,task_contract=None,policy=coverage)
            score["weight_profile"] = weights
            require(score==load(dest/"score.json",seal["score_sha256"]), "Score replay differs")
            require(row["cwr"]["score_sha256"]==seal["score_sha256"] and
                    score["final_score"]["observed"]==row["cwr"]["score"] and
                    {v["question_id"]:v["verdict"] for v in actual}==row["cwr"]["states"] and
                    {v["question_id"]:v["confidence"] for v in actual}==row["cwr"]["confidence_by_leaf"],
                    "Analysis projection differs")
            counts["score_matches"] += 1
            counts["fully_assessed"] += int(decision_readiness(score)["fully_assessed"])
    require(len(sessions)==82, "Incomplete readings")
    return dict(sessions=len(sessions), counts=counts, rejected=counts["rejected"],
                selector=selector, coverage=coverage,
                prompt_version=runner.PROMPT_RENDERING_VERSION, admission=runner.VERDICT_ADMISSION_POLICY,
                json_policy=runner.RESPONSE_JSON_FINITE_POLICY, normalization=runner.EVIDENCE_NORMALIZATION_POLICY)


if __name__ == "__main__":
    print(json.dumps(replay(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
