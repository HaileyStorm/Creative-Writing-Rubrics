"""Replay only the accepted IDEST CWR score surface; emit aggregate verdict states."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
VIS = HERE.parent
MODULE = "core.coherence_and_comprehensibility"
STATES = ("YES", "NO", "CANNOT_ASSESS", "NOT_APPLICABLE")
PINS = {
    "core": ("literarytaste-source-20261210/frozen-runtime-v1/src/hbqrs/core.py",
             "47b7c589f83969d3112bf9db0ba842eac5a63fe5efa8a19249ab44afc8901b3e"),
    "registry": ("literarytaste-source-20261210/frozen-runtime-v1/registry/all_modules.json",
                 "81d28c0a84d208fbb67b6af798df22f2eae02d4617b4c95723d8002d39481850"),
    "bundle": ("idest-source-20261213/diagnostic-dry-v2/bundle.json",
               "67aa08ee4e7637b98ee29d786983928f377c824ddc247952a25ed3dd0fa9baa6"),
    "plan": ("idest-source-20261213/prepared-24-v1/plan.json",
             "d72eade5f0fba2878c1b81998b3bbd2e1c583121775a2fc4d4e59e69e7cb2f33"),
    "continuation_plan": ("idest-continuation-20261213/continuation-plan.json",
                          "0f09e25c5f536a2a5c53fe8c90ec260a031b326349ad192a5f782abd28b4b00b"),
    "join": ("idest-continuation-20261213/original-join-62726.json",
             "1289f71d812eee660719c8b5dd906645bd30164e048888cb656fdbfd28606c6c"),
    "freeze": ("idest-continuation-20261213/idest-continuation-predictions-freeze-v1.private.json",
               "d5816ada4830e5771a24a110ccc6780c1f4829a7d3ab8cbfb81511cfc2f20413"),
}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def take(path, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        need(digest(raw) == expected, f"Bound bytes changed: {path.name}")
    return raw


def decode(raw):
    def unique(items):
        obj = dict(items)
        need(len(items) == len(obj), "Duplicate JSON key")
        return obj

    def nonfinite(_):
        raise ValueError("Nonfinite number")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def read(path, expected=None):
    return decode(take(path, expected))


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def score_surface(report):
    domain, = report["domains"]
    return {
        "score": report["final_score"],
        "base": report["base_score"],
        "coverage": report["coverage"],
        "status": report["status"],
        "hard_gate_status": report["hard_gate_status"],
        "penalty_deduction": report["penalty_deduction"],
        "task_contract": report["task_contract"],
        "domain": {k: domain[k] for k in ("domain_id", "nominal_points", "coverage", "weights", "score")},
        "leaf_scores": [(q["question_id"], q["weight"], q["verdict"]) for q in domain["questions"]],
    }


def replay():
    core_path = VIS / PINS["core"][0]
    core = types.ModuleType("frozen_idest_core")
    core.__file__ = str(core_path)
    sys.modules[core.__name__] = core
    exec(compile(take(core_path, PINS["core"][1]), str(core_path), "exec"), core.__dict__)

    reg, bundle, plan, cont, join, freeze = (
        read(VIS / PINS[k][0], PINS[k][1])
        for k in ("registry", "bundle", "plan", "continuation_plan", "join", "freeze")
    )
    root = VIS / "idest-continuation-20261213/live-continuation-v1"
    terminal = read(root / "terminal.json", join["terminal_sha256"])
    started = read(root / "started.json", join["started_sha256"])
    planned = {p["ordinal"]: p for p in plan["cases"]}
    continued = {p["ordinal"]: p for p in cont["cases"]}
    retained = {p["ordinal"]: p for p in freeze["cases"]}
    cases = list(range(2, 25))
    need(join["joined"] is True and join["session_id"] == "62726" and join["exit_code"] == 0
         and join["continuation_plan_sha256"] == PINS["continuation_plan"][1]
         and freeze["saved_join_sha256"] == PINS["join"][1]
         and freeze["terminal_sha256"] == join["terminal_sha256"]
         and freeze["saved_start_sha256"] == join["started_sha256"]
         and freeze["continuation_plan_sha256"] == PINS["continuation_plan"][1]
         and started["continuation"]["continuation_plan_sha256"] == PINS["continuation_plan"][1]
         and started["plan_sha256"] == freeze["plan_sha256"] == cont["original_plan_sha256"] == PINS["plan"][1]
         and (terminal["status"], terminal["completed"], freeze["completed"], freeze["planned"]) == ("completed", 23, 23, 24)
         and terminal["old_positions_released"] is terminal["automatic_resend"] is False
         and len(terminal["completion_sha256"]) == 23
         and len(plan["cases"]) == len(planned) == len(freeze["cases"]) == len(retained) == 24
         and list(planned) == list(retained) == list(range(1, 25))
         and len(cont["cases"]) == 23 and list(continued) == cases
         and freeze["case_1_excluded"] is True and retained[1]["state"] != "completed"
         and plan["bundle_sha256"] == PINS["bundle"][1] and plan["registry_sha256"] == PINS["registry"][1],
         "Saved continuation or original plan pins differ")

    compiled = core.compile_bundle(reg, bundle)
    weights = {
        item["question"]["id"]: F(str(item["effective_weight"])) for item in compiled["domain_questions"]
    }
    qids = list(weights)
    need(len(weights) == 7 and all(weights[q] > 0 for q in qids)
         and all(item["module_id"] == MODULE and item["question"]["question_type"] == "scored"
                 for item in compiled["domain_questions"])
         and not compiled["hard_gates"] and not compiled["penalty_groups"]
         and not compiled["supplemental_questions"], "Not the exact seven-leaf weighted domain")
    statistics = {qid: Counter() for qid in qids}
    raw_patterns = Counter()
    scored_patterns = Counter()
    exact_scores = Counter()
    rounded_scores = Counter()
    pairs_in = []
    inventory = []
    for ordinal, d in zip(cases, terminal["completion_sha256"], strict=True):
        p, r, c = planned[ordinal], retained[ordinal], continued[ordinal]
        case_root = root / f"case-{ordinal:03d}"
        cwr = case_root / "cwr"
        completed = read(case_root / "completed.json", d)
        need(completed["case"] == ordinal and r["state"] == "completed" and r["completion_sha256"] == d
             and p["story_sha256"] == c["story_sha256"] == r["story_sha256"]
             and p["artifact_id"] == c["artifact_id"]
             and p["question_ids"] == qids
             and p["cwr_prompt_sha256"] == c["cwr_prompt_sha256"]
             and p["cwr_schema_sha256"] == c["cwr_schema_sha256"]
             and completed["cwr"]["score_sha256"] == r["score_sha256"]
             and completed["cwr"]["verdicts_sha256"] == r["verdicts_sha256"], "Case bindings differ")
        start_file = cwr / "responses/attempt-lifecycle/batch-0001/attempt-0001.start.json"
        settled_file = start_file.with_name("attempt-0001.settled.json")
        start_raw, settle_raw = take(start_file), take(settled_file)
        start, settle = decode(start_raw), decode(settle_raw)
        need(settle["policy"] == start["policy"] == "terminal_sidecar_v1"
             and settle["state"] == "settled" and start["state"] == "started"
             and settle["outcome"] == "accepted" and settle["start_sha256"] == digest(start_raw)
             and settle["evidence"]["kind"] == "accepted_checkpoint"
             and settle["evidence"]["path"] == "responses/batch-0001.json"
             and start["batch"] == start["attempt"] == settle["batch"] == settle["attempt"] == 1
             and start["base_prompt_sha256"] == start["effective_prompt_sha256"] == p["cwr_prompt_sha256"]
             and start["retry_policy"] == {"batch_attempts": 1}, "First-attempt settlement differs")
        run_raw = take(cwr / "run.json")
        run = decode(run_raw)
        cfg = run["configuration"]
        need(run["config_sha256"] == start["config_sha256"] == digest(encode(cfg))
             and run["response_schema_initialization"] == "complete"
             and cfg["artifact_id"] == p["artifact_id"] and cfg["artifact"]["sha256"] == p["story_sha256"]
             and cfg["bundle_id"] == bundle["bundle_id"] and cfg["question_ids"] == qids
             and cfg["task_contract"]["sha256"] == p["contract_sha256"]
             and cfg["weight_profile"]["identity"] is True, "Saved CWR configuration differs")
        checkpoint = read(cwr / "responses/batch-0001.json", settle["evidence"]["sha256"])
        verdict_raw = take(cwr / "verdicts.jsonl", r["verdicts_sha256"])
        verdicts = [decode(line) for line in verdict_raw.splitlines()]
        need(checkpoint["batch"] == checkpoint["accepted_attempt"] == 1
             and checkpoint["previous_checkpoint_sha256"] is None
             and checkpoint["base_prompt_sha256"] == checkpoint["effective_prompt_sha256"] == p["cwr_prompt_sha256"]
             and checkpoint["question_ids"] == qids
             and checkpoint["verdicts_sha256"] == r["verdicts_sha256"]
             and checkpoint["normalized_verdicts"] == verdicts
             and [row["question_id"] for row in verdicts] == qids
             and all(row["artifact_id"] == cfg["artifact_id"] and row["bundle_id"] == cfg["bundle_id"]
                     and row["run_id"] == run["run_id"] and row["judge_id"] == cfg["judge_id"]
                     and row["verdict"] in STATES for row in verdicts), "Normalized verdict bank differs")
        saved = read(cwr / "score.json", r["score_sha256"])
        expected = score_surface(saved)
        contract = saved["task_contract"]
        need(contract["binding_requirement_ids"] == contract["weighted_goal_ids"] == []
             and contract["contract_id"] == cfg["task_contract"]["contract_id"]
             and saved["weight_profile"] == cfg["weight_profile"], "Unexpected task scoring or weight override")
        # Replay the scorer without forwarding any evidence or note text. Only
        # membership, state, evidence count, note presence and confidence are used.
        rows = [{"question_id": q["question_id"], "verdict": q["verdict"], "confidence": q["confidence"],
                 "evidence": [{}] * len(q.get("evidence") or []),
                 "note": "omitted" if str(q.get("note", "")).strip() else ""} for q in verdicts]
        replayed = core.score_bundle(reg, bundle, rows, artifact_id=cfg["artifact_id"],
                                    task_contract={"contract_id": contract["contract_id"]})
        need(score_surface(replayed) == expected
             and saved["artifact_id"] == p["artifact_id"] and saved["bundle_id"] == bundle["bundle_id"]
             and saved["status"] == completed["cwr"]["status"] == r["scorer_status"] == "SCORED"
             and saved["coverage"] == r["coverage"] == 1
             and saved["hard_gate_status"] == r["hard_gate_status"] == "VALID"
             and saved["final_score"]["observed"] == r["cwr"], "Score surface did not reproduce")
        pattern = tuple(row["verdict"] for row in verdicts)
        need("CANNOT_ASSESS" not in pattern, "Exact no-unknown arithmetic not applicable")
        applicable = sum((weights[q] for q, state in zip(qids, pattern) if state != "NOT_APPLICABLE"), F())
        passed = sum((weights[q] for q, state in zip(qids, pattern) if state == "YES"), F())
        exact = 100 * passed / applicable
        rounded = saved["final_score"]["observed"]
        need(round(float(exact), 4) == rounded, "Independent rational arithmetic differs")
        for q, state in zip(qids, pattern):
            statistics[q][state] += 1
        exact_scores[exact] += 1
        rounded_scores[rounded] += 1
        raw_patterns[pattern] += 1
        scored_patterns[(pattern, str(exact), rounded, str(applicable), str(passed))] += 1
        pairs_in.append((pattern, exact, rounded))
        inventory.append((ordinal, d, digest(run_raw), digest(start_raw), digest(settle_raw),
                          settle["evidence"]["sha256"], r["score_sha256"], r["verdicts_sha256"]))

    pairs = Counter()
    for (pattern_a, a, ra), (pattern_b, b, rb) in combinations(pairs_in, 2):
        pairs["all_completed_pairs"] += 1
        pairs["identical_raw_pattern"] += pattern_a == pattern_b
        pairs["exact_score_ties"] += a == b
        pairs["exact_ties_different_raw_patterns"] += a == b and pattern_a != pattern_b
        pairs["rounded_score_ties"] += ra == rb
        pairs["rounding_only_ties"] += ra == rb and a != b
    return {
        "policy": "idest_saved_coherence_ceiling_v1",
        "inputs_sha256": {k: v[1] for k, v in PINS.items()} | {
            "start": join["started_sha256"], "terminal": join["terminal_sha256"],
            "ordered_23_case_cwr_evidence_commitment": digest(encode(inventory)),
        },
        "planned": 24,
        "completed": len(cases),
        "missing_case_1_not_read": True,
        "score_replay_count": len(cases),
        "criterion_counts": {q.removeprefix(MODULE + "."): {"weight": str(weights[q]),
                               **{s: statistics[q][s] for s in STATES}} for q in qids},
        "leaf_totals": {s: sum(statistics[q][s] for q in qids) for s in STATES},
        "pattern_criterion_order": [q.removeprefix(MODULE + ".") for q in qids],
        "distinct_raw_patterns": len(raw_patterns),
        "pattern_counts": [
            {"states": k[0], "exact_score": k[1], "reported_score": k[2],
             "applicable_weight": k[3], "passed_weight": k[4], "count": n}
            for k, n in sorted(scored_patterns.items())
        ],
        "exact_score_counts": {str(k): n for k, n in sorted(exact_scores.items())},
        "reported_score_counts": {str(k): n for k, n in sorted(rounded_scores.items())},
        "pair_ties_prediction_only": dict(pairs),
        "limits": ["Completed cases only; all 253 prediction pairs before reference filtering.",
                   "Local settled checkpoint and score bindings; provider receipts not replayed.",
                   "No source stories, individual reference means, direct responses or held request bodies opened.",
                   "Saved evidence text was not inspected or exposed. Replay redacts text and compares score-bearing fields only.",
                   "No causal claim about rubric, judge, reader construct or source range restriction."],
    }


if __name__ == "__main__":
    result = replay()
    result["analyzer_sha256"] = digest(Path(__file__).read_bytes())
    raw = encode(result)
    with (HERE / "aggregate.json").open("xb") as stream:
        stream.write(raw)
    print(digest(raw))
