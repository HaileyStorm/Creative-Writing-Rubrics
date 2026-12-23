"""Offline Fresh96 file links. No launcher imports or historical source execution."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "competitor-interim-20261214"))
from fresh96_rank import check, decode, read

BATCH = "responses/batch-0001.attempt-0001."


def linked(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest)
    return raw


def terminal(root, intent):
    result = json.loads((root / "result.json").read_bytes())
    check(result["kind"] == "reconcile_required_after_process_launch"
          and result["cell_id"] == intent["cell_id"] and result["process_launches"] == 1
          and result["provider_calls_made"] is None)
    return result


def verify_sol(root, cell, prepared, intent):
    ordinary = cell["admission"] == "normal_execution_receipt"
    check((root / "execution-receipt.json").exists() == ordinary
          and (root / "result.json").exists() != ordinary)
    final = decode(cell, "final_response")
    check((root / (BATCH + "message.json")).read_bytes() == final)
    if ordinary:
        proof = json.loads(linked(root / "execution-receipt.json", cell["receipt_sha256"]))
        linked(root / "launch-intent.json", proof["launch_intent_sha256"])
        settings = linked(root / "effective-settings.json", proof["effective_settings_sha256"])
        check(json.loads(settings) == cell["effective_settings"]
              and cell["effective_settings_sha256"] == proof["effective_settings_sha256"]
              and proof["cell"] == prepared["cell"] and proof["identity"] == cell["identity"]
              and proof["request_sha256"] == cell["payload_sha256"]
              and proof["human_score_projection"] == cell["human_score_projection"]
              and proof["final_response_sha256"] == cell["final_response_sha256"]
              and proof["process_launches"] == 1)
        check((root / "raw-codex-final-response.bin").read_bytes() == final)
        linked(root / "raw-codex-events.bin", proof["raw_events_sha256"])
    else:
        check(cell["admission"] == "reconciled_terminal_final_message")
        terminal(root, intent)
        proof = cell
    linked(root / "raw-codex-stderr.bin", proof["raw_stderr_sha256"])
    raw = linked(root / (BATCH + "events.jsonl"), proof["raw_events_sha256"])
    events = [json.loads(line) for line in raw.splitlines() if line.strip()]
    check([e["type"] for e in events] == ["thread.started", "turn.started"] +
          ["item.completed"] * (1 if ordinary else 2) + ["turn.completed"])
    check(events[0]["thread_id"] == cell["identity"]["thread_id"]
          and all(e["item"]["type"] == "agent_message" for e in events[2:-1])
          and json.loads(events[-2]["item"]["text"]) == json.loads(final)
          == cell["human_score_projection"])
    return events[0]["thread_id"]


def verify_grok(root, cell, payload, intent):
    result = terminal(root, intent)
    linked(root / "launch-intent.json", result["intent_sha256"])
    prompt = (root / (BATCH + "prompt.txt")).read_bytes()
    check(prompt == payload == (root / "prompt-request.bin").read_bytes())
    check(json.loads(decode(cell, "native_request")) == {"prompt": prompt.decode()})
    raw = (root / (BATCH + "grok.envelope.json")).read_bytes()
    check(raw == decode(cell, "native_response"))
    envelope = json.loads(raw)
    check(envelope["requestId"] == cell["identity"]["request_id"]
          and envelope["sessionId"] == cell["identity"]["session_id"])
    return envelope["requestId"]


def verify(plan, root, judge, suffix):
    collector = root.with_name(root.name + suffix)
    cells = read(collector, judge)
    dirs = {c["cell_id"] for c in cells}
    check(len(dirs) == len(cells) == 64)
    extras = {"schedule.json", ".claims"} if judge == "grok" else set()
    check({p.name for p in root.iterdir()} == dirs | extras)
    if judge == "grok":
        check({p.name for p in (root / ".claims").iterdir()} == dirs)
        schedule = json.loads(linked(root / "schedule.json",
            "2c54404df34456798ab0f736dfb1570144b6b9e1e3c08c64590635b8c1046f6f"))
        check(schedule["cells"] == list(plan.values()))
    seen, identities, counts = set(), set(), Counter()
    for cell in cells:
        folder = root / cell["cell_id"]
        source = cell["source_cell_id"] if judge == "sol" else cell["cell_id"]
        row = plan[source]
        seen.add(source)
        intent = json.loads((folder / "launch-intent.json").read_bytes())
        prepared = json.loads(linked(folder / "prepared.json", intent["prepared_sha256"]))
        check(intent["cell_id"] == cell["cell_id"] == prepared["cell"]["cell_id"]
              and prepared["tools_enabled"] is False)
        linked(folder / "response-schema.json", prepared["response_schema_sha256"])
        payload = (folder / "outbound-payload.json").read_bytes()
        check(payload == decode(cell, "payload") == decode(row, "payload"))
        if judge == "sol":
            check(prepared["cell"]["source_cell_id"] == source)
            identity = verify_sol(folder, cell, prepared, intent)
            counts[cell["admission"]] += 1
        else:
            check(prepared["cell"] == row)
            identity = verify_grok(folder, cell, payload, intent)
            counts["reconciled_envelope"] += 1
        check(bool(identity))
        identities.add(identity)
    check(seen == set(plan) and len(identities) == 64)
    return dict(linked=len(seen), distinct_ids=len(identities), records=dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("schedule", "sol_root", "grok_root"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    plan = {r["cell_id"]: r for r in read(args.schedule, "schedule")}
    summary = {"sol": verify(plan, args.sol_root, "sol", ".collector.json"),
               "grok": verify(plan, args.grok_root, "grok", ".reconciled-v1.collector.json")}
    print(json.dumps(summary, sort_keys=True))
