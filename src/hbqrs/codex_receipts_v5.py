"""Opt-in named-provider receipts for new practical ChatGPT grading runs.

This separately versioned projection adds a qualified tools-off catalog and
strictly bounded reasoning configuration updates to the v4 semantics. It
validates original bytes and preserves v1-v4 implementations. Configured retry
budgets and observed tool activity do not attest physical-send cardinality.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from . import codex_receipts as v1, codex_receipts_v2 as v2, codex_receipts_v4 as v4

POLICY = 'codex_native_rollout_catalog_tools_off_v5'
CATALOG_SHA256 = 'd376ce60d4b652bc716126ff4e260205474c63b81dc4822bda4dacb2186c8df6'
CATALOG_FILE = 'codex-model-catalog.json'
PROFILE = 'sol_no_tools_20261130'
PROVIDER_ID = 'cwr_no_retry'
LAUNCH_POLICY = {**v4.LAUNCH_POLICY, 'catalog_profile': PROFILE,
                 'catalog_sha256': CATALOG_SHA256, 'sleep_tool': False,
                 'current_time_reminder': False, 'request_user_input': False,
                 'multi_agent_v2': {'enabled': False, 'disable_native_tools': True}}
LAUNCH_ARGUMENTS = (*v4.LAUNCH_ARGUMENTS,
    '--disable', 'sleep_tool', '--disable', 'current_time_reminder',
    '-c', 'tools.experimental_request_user_input.enabled=false',
    '-c', 'features.multi_agent_v2={enabled=false,disable_native_tools=true}',
)


def catalog_bytes(path: Path) -> bytes:
    raw = v1.read_bounded(path)
    if v1.sha(raw) != CATALOG_SHA256:
        raise ValueError('Tools-off model catalog bytes differ from the qualified profile')
    value = v2._parse_object(raw)
    models = value.get('models')
    if not isinstance(models, list) or len(models) != 1 or models[0].get('slug') != 'gpt-6.1-sol':
        raise ValueError('Tools-off model catalog profile differs')
    return raw


def frozen_catalog(output_dir: Path) -> Path:
    path = output_dir / CATALOG_FILE
    if not path.is_file() or path.resolve().parent != output_dir.resolve():
        raise ValueError('Frozen tools-off model catalog is missing or escapes the run')
    catalog_bytes(path)
    return path.resolve()


def launch_arguments(output_dir: Path) -> tuple[str, ...]:
    # JSON string quoting is also valid TOML basic-string quoting for this path.
    path = frozen_catalog(output_dir)
    return (*LAUNCH_ARGUMENTS, '-c', 'model_catalog_json=' + json.dumps(str(path)))


def binding() -> dict[str, Any]:
    return {'policy': POLICY, 'reader_sha256': v1.sha(Path(__file__).read_bytes()),
            'v1_reader_sha256': v1.binding()['reader_sha256'],
            'v2_reader_sha256': v2.binding()['reader_sha256'],
            'v4_reader_sha256': v4.binding()['reader_sha256'], 'launch_policy': LAUNCH_POLICY}


def _validate_items(raw: bytes) -> None:
    v2._validate_json_lines(raw)
    for line in raw.splitlines():
        row = v2._parse_object(line)
        pending = [row]
        while pending:
            current = pending.pop()
            if isinstance(current, dict):
                if 'additional_tools' in current:
                    raise ValueError('Native rollout contains additional_tools')
                pending.extend(current.values())
            elif isinstance(current, list):
                pending.extend(current)
        payload = row.get('payload')
        if row.get('type') != 'event_msg' or not isinstance(payload, dict):
            continue
        kind = payload.get('type')
        if not isinstance(kind, str):
            raise ValueError('Native rollout event type is unclassifiable')
        if kind == 'item_updated':
            raise ValueError('Unsupported native rollout item update')
        if kind in {'item_started', 'item_completed'}:
            item = payload.get('item')
            if (not isinstance(item, dict) or not isinstance(item.get('type'), str)
                    or item['type'] not in {'UserMessage', 'AgentMessage', 'Reasoning', 'AgentReasoning'}):
                raise ValueError('Native rollout item event is unclassifiable or unsupported')


def project(rollout_raw: bytes, events_raw: bytes, final_raw: bytes, *, prompt: str,
            model: str, reasoning: str, cwd: Path) -> dict[str, Any]:
    _validate_items(rollout_raw)
    v2._validate_json_lines(events_raw)
    thread_id, diagnostics = v1.event_identity(events_raw, final_raw)
    rows = v1._rows(rollout_raw)
    if any(not isinstance(record.get("payload"), dict) for _, record in rows):
        raise ValueError("Native rollout payload is not an object")
    metas = [(line, r["payload"]) for line, r in rows if r.get("type") == "session_meta"]
    if len(metas) != 1:
        raise ValueError("Native rollout requires exactly one session metadata record")
    meta = metas[0][1]
    if (meta.get("id") != thread_id or meta.get("source") != "exec"
            or meta.get("model_provider") != PROVIDER_ID or meta.get("forked_from_id") is not None
            or not isinstance(meta.get("cwd"), str) or not meta["cwd"]
            or Path(meta.get("cwd", "")).resolve() != cwd.resolve()):
        raise ValueError("Native rollout session identity, provider or workspace differs")
    starts = [(line, r["payload"]) for line, r in rows
              if r.get("type") == "event_msg" and r.get("payload", {}).get("type") == "task_started"]
    completes = [(line, r["payload"]) for line, r in rows
                 if r.get("type") == "event_msg" and r.get("payload", {}).get("type") == "task_complete"]
    contexts = [(line, r["payload"]) for line, r in rows if r.get("type") == "turn_context"]
    if len(starts) != 1 or len(completes) != 1 or len(contexts) != 1:
        raise ValueError("Native rollout requires one own started, contextualized and completed turn")
    if sum(r.get("type") == "event_msg" and r["payload"].get("type") == "thread_settings_applied"
           for _, r in rows) > 1:
        raise ValueError("Native rollout contains repeated applied settings")
    turn_id = v1._uuid(starts[0][1].get("turn_id"))
    context = contexts[0][1]
    if (context.get("turn_id") != turn_id or completes[0][1].get("turn_id") != turn_id
            or context.get("model") != model or context.get("effort") != reasoning
            or context.get("model_provider", PROVIDER_ID) != PROVIDER_ID
            or not isinstance(context.get("cwd"), str) or not context["cwd"]
            or Path(context.get("cwd", "")).resolve() != cwd.resolve()):
        raise ValueError("Native turn identity, model, effort or workspace differs")
    prompts, finals = [], []
    configuration_updates = 0
    allowed = {"session_meta", "turn_context", "event_msg", "response_item", "world_state", "token_usage_record"}
    for line, record in rows:
        kind, payload = record.get("type"), record.get("payload", {})
        if kind not in allowed or not isinstance(payload, dict):
            raise ValueError("Native rollout contains an unsupported record")
        metadata = payload.get("internal_chat_message_metadata_passthrough", {})
        if not isinstance(metadata, dict):
            raise ValueError("Native message metadata is unsupported")
        if payload.get("turn_id", turn_id) != turn_id or metadata.get("turn_id", turn_id) != turn_id:
            raise ValueError("Native rollout contains a foreign turn")
        if payload.get("thread_id", thread_id) != thread_id:
            raise ValueError("Native rollout contains a foreign thread")
        if kind == "event_msg":
            if payload.get("type") == "thread_settings_applied":
                settings = payload.get("thread_settings")
                if (not isinstance(settings, dict) or payload.get("thread_id") != thread_id
                        or settings.get("model") != model or settings.get("model_provider_id") != PROVIDER_ID
                        or settings.get("reasoning_effort") != reasoning
                        or not isinstance(settings.get("cwd"), str) or not settings["cwd"]
                        or Path(settings["cwd"]).resolve() != cwd.resolve()):
                    raise ValueError("Native applied settings differ from the execution contract")
            elif payload.get("type") not in {"task_started", "task_complete", "token_count",
                                           "item_started", "item_updated", "item_completed"}:
                raise ValueError("Native rollout contains an error or unsupported event")
            if "item" in payload and (not isinstance(payload["item"], dict) or
                    payload["item"].get("type") not in {"UserMessage", "AgentMessage", "Reasoning", "AgentReasoning"}):
                raise ValueError("Native rollout contains tool activity")
        if kind == "response_item":
            if payload.get("type") == "configuration_update":
                expected_update = {"type": "configuration_update", "reasoning": {"effort": reasoning}}
                if v2._canonical(payload) != v2._canonical(expected_update) or configuration_updates:
                    raise ValueError("Unsupported or conflicting native configuration update")
                configuration_updates += 1
                continue
            if payload.get("type") == "reasoning":
                continue
            if payload.get("type") != "message" or metadata.get("turn_id") != turn_id:
                raise ValueError("Native rollout contains tool activity or unbound message")
            if payload.get("role") == "user":
                kinds = metadata.get("content_item_kinds")
                if kinds == ["user.text"]:
                    prompts.append((line, v1._text(payload, "input_text")))
                elif kinds != ["environments.environment_context"]:
                    raise ValueError("Native rollout contains an unexpected user message")
            elif payload.get("role") == "assistant":
                if payload.get("phase") != "final_answer":
                    raise ValueError("Native rollout assistant message is not a final answer")
                finals.append((line, v1._text(payload, "output_text")))
            elif payload.get("role") not in {"developer", "system"}:
                raise ValueError("Native rollout message role is unsupported")
    final = final_raw.decode("utf-8")
    if (len(prompts) != 1 or prompts[0][1] != prompt or len(finals) != 1
            or finals[0][1] != final or completes[0][1].get("last_agent_message") != final):
        raise ValueError("Native rollout prompt or final answer differs")
    selected = [metas[0][0], starts[0][0], contexts[0][0], prompts[0][0], finals[0][0], completes[0][0]]
    positions = [[line for line, _ in rows].index(line) for line in selected]
    if positions[0] != 0 or positions != sorted(set(positions)):
        raise ValueError("Native rollout lifecycle order differs")
    return {"schema_version": 1, "policy": POLICY, "evidence_class": "native_own_turn_execution_settings",
            "thread_id": thread_id, "turn_id": turn_id,
            "reported": {"model": model, "provider": PROVIDER_ID, "reasoning_effort": reasoning,
                         "session_id": thread_id},
            "cwd": str(cwd.resolve()), "prompt_sha256": v1.sha(prompt.encode("utf-8")),
            "rollout_sha256": v1.sha(rollout_raw), "events_sha256": v1.sha(events_raw),
            "final_sha256": v1.sha(final_raw), "turn_context_sha256": v1.sha(contexts[0][0]),
            "selected_line_sha256": [v1.sha(line) for line in selected], "startup_diagnostics": diagnostics,
            "one_turn_observed": True, "zero_tool_activity_observed": True,
            "provider_backend_model_attested": False, "physical_contact_cardinality_proven": False,
            "launch_policy": LAUNCH_POLICY, "reader_binding": binding(),
            "native_source_authenticated": False, "effective_tool_inventory_attested": False,
            "pre_dispatch_tool_disable_attested": False}



def capture(output_dir: Path, stem: str, *, events_path: Path, message_path: Path,
            prompt: str, model: str, reasoning: str, codex_home: Path,
            started_at: datetime, rollout_path: Path | None = None) -> tuple[dict, dict]:
    events_raw, final_raw = v1.read_bounded(events_path), v1.read_bounded(message_path)
    v2._validate_json_lines(events_raw)
    thread_id, _ = v1.event_identity(events_raw, final_raw)
    original = rollout_path if rollout_path is not None else v1.locate(codex_home, thread_id, started_at=started_at)
    raw = v1.read_bounded(original)
    raw_path = output_dir / 'responses' / f'{stem}.rollout.jsonl'
    with raw_path.open('xb') as out:
        out.write(raw)
    frozen_catalog(output_dir)
    receipt = project(raw, events_raw, final_raw, prompt=prompt, model=model,
                      reasoning=reasoning, cwd=output_dir)
    receipt_path = output_dir / 'responses' / f'{stem}.receipt.json'
    with receipt_path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(receipt, out, sort_keys=True, indent=2, allow_nan=False)
        out.write('\n')
    artifacts = {}
    for name, path in (('codex_events', events_path), ('codex_message', message_path),
                       ('codex_rollout', raw_path), ('codex_receipt', receipt_path)):
        data = v1.read_bounded(path)
        artifacts[name] = {'path': path.relative_to(output_dir).as_posix(), 'bytes': len(data), 'sha256': v1.sha(data)}
    return receipt, artifacts


def verify(output_dir: Path, provider: dict, *, prompt: str, model: str, reasoning: str,
           final_raw: bytes | None = None) -> None:
    frozen_catalog(output_dir)
    if provider.get('receipt_policy') != POLICY:
        raise ValueError('Named-provider native receipt policy is missing')
    artifacts = provider.get('provider_artifacts', {})
    if set(artifacts) != {'codex_events', 'codex_message', 'codex_rollout', 'codex_receipt'}:
        raise ValueError('Native receipt artifact inventory differs')
    raw = {}
    for name, item in artifacts.items():
        path = (output_dir / item['path']).resolve()
        if not path.is_relative_to(output_dir.resolve()):
            raise ValueError('Native receipt path escapes the run')
        raw[name] = v1.read_bounded(path)
        if len(raw[name]) != item['bytes'] or v1.sha(raw[name]) != item['sha256']:
            raise ValueError('Native receipt artifact is not bound')
    if final_raw is not None and final_raw != raw['codex_message']:
        raise ValueError('Native final message differs from the accepted response')
    expected = project(raw['codex_rollout'], raw['codex_events'], raw['codex_message'],
                       prompt=prompt, model=model, reasoning=reasoning, cwd=output_dir)
    retained = v2._parse_object(raw['codex_receipt'])
    if (v2._canonical(retained) != v2._canonical(expected)
            or v2._canonical(provider.get('reported')) != v2._canonical(expected['reported'])):
        raise ValueError('Named-provider native execution receipt is not replayable')
