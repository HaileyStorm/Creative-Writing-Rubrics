"""Aggregate recorded native usage for the two already verified poetry passes."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

from combine import REPEAT
from evidence_repeat import checked
from repeat_metrics import FIRST, SEED, DRAWS, load, matched_inputs, interval

ARMS = ("cwr","graded","direct")


def turn(folder, arm, admission, sessions):
    seal = load(folder/(arm+".admitted.json"),admission)["seal"]
    root = folder/arm/"responses"
    if arm == "cwr":
        provider = load(root/"batch-0001.json",seal["checkpoint_sha256"])["provider"]
    else:
        provider = load(folder/arm/"provider.json",seal["provider_sha256"])
    artifacts = provider["provider_artifacts"]

    def artifact(key, suffix):
        pin = artifacts["codex_"+key]["sha256"]
        path = root/("batch-0001.attempt-0001."+suffix)
        return pin,checked(path,pin)

    _,raw = artifact("receipt","receipt.json")
    receipt = json.loads(raw)
    thread = receipt["thread_id"]
    if not receipt["one_turn_observed"] or not receipt["zero_tool_activity_observed"] or thread in sessions:
        raise ValueError("Unmatched or repeated session")
    sessions.add(thread)
    events,ev = artifact("events","events.jsonl")
    rollout,log = artifact("rollout","rollout.jsonl")
    if events!=receipt["events_sha256"] or rollout!=receipt["rollout_sha256"]:
        raise ValueError("Receipt mismatch")
    stream = [json.loads(line) for line in ev.splitlines()]
    if stream[0]["thread_id"]!=thread:
        raise ValueError("Thread mismatch")
    usage, = [x["usage"] for x in stream if x["type"]=="turn.completed"]
    if set(usage) != {"input_tokens", "cached_input_tokens", "cache_write_input_tokens",
                      "output_tokens", "reasoning_output_tokens"}:
        raise ValueError("Unexpected native usage fields")
    messages = [x["payload"] for x in map(json.loads,log.splitlines()) if x["type"]=="event_msg"]
    start, = [x for x in messages if x["type"]=="task_started"]
    end, = [x for x in messages if x["type"]=="task_complete"]
    total, = [x["info"]["total_token_usage"] for x in messages if x["type"]=="token_count" and x["info"]]
    if (start["turn_id"]!=receipt["turn_id"] or end["turn_id"]!=receipt["turn_id"]
            or any(total[k]!=v for k,v in usage.items())
            or total["total_tokens"]!=usage["input_tokens"]+usage["output_tokens"]):
        raise ValueError("Different event and rollout accounting")
    values = dict(usage,total_tokens=total["total_tokens"],duration_ms=end["duration_ms"],
                  first_token_ms=end["time_to_first_token_ms"])
    if any(type(x)!=int or x<0 for x in values.values()):
        raise ValueError("Invalid usage or timing")
    return values


def summarize(rows):
    result = {}
    for key in rows[0]:
        col = [r[key] for r in rows]
        result[key] = dict(total=sum(col), mean=float(np.mean(col)),
                           median=float(np.median(col)), p90=float(np.percentile(col, 90)))
    return result


def analyze(study, first, second):
    a,b = study/"predictions-v1.private.json",study/"repeat-v1.private.json"
    _,_,votes,_ = matched_inputs(a,b,study/"reader-means-v1.private.json",REPEAT)
    rated = np.flatnonzero(votes.any(axis=1))
    sessions, arms = set(), defaultdict(list)
    for path,pin,live in ((a,FIRST,first),(b,REPEAT,second)):
        rows = load(path,pin)["rows"]
        for key in ARMS:
            arms[key].append([turn(live/r["case_id"],key,r[key]["admission_sha256"],sessions) for r in rows])
    if len(sessions)!=246 or len(rated)!=40:
        raise ValueError("Different workload")
    out = {}
    rng = np.random.default_rng(SEED)
    weights = np.vstack([np.ones(40),rng.multinomial(40,np.full(40,1/40),DRAWS)])/40
    for key,(x,y) in arms.items():
        kept = [panel[i] for panel in (x,y) for i in rated]
        deltas = {}
        for field in ("total_tokens","output_tokens","duration_ms","first_token_ms"):
            delta = [sum(arms[key][t][i][field]-arms["direct"][t][i][field] for t in range(2))/2
                     for i in rated]
            deltas[field] = interval(weights @ delta)
        out[key] = dict(first=summarize(x),second=summarize(y),all=summarize(x+y),
                        rated=summarize(kept),rated_minus_direct=deltas)
    return dict(turns=len(sessions), rated=len(rated), methods=out, draws=DRAWS, seed=SEED)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))
