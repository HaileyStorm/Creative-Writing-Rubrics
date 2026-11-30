"""Opt-in goals-disabled launch with unchanged V5 record admission.

V6 nests the original-byte V5 projection under its actual policy identity. It
adds a launch flag; it does not promote observed activity into backend attestation.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any
from . import codex_receipts as v1, codex_receipts_v2 as v2, codex_receipts_v5 as v5

POLICY = 'codex_native_rollout_catalog_goals_off_v6'
LAUNCH_POLICY = {**v5.LAUNCH_POLICY, 'goals': False}
LAUNCH_ARGUMENTS = (*v5.LAUNCH_ARGUMENTS, '--disable', 'goals')


def binding() -> dict[str, Any]:
    return {'policy': POLICY, 'reader_sha256': v1.sha(Path(__file__).read_bytes()),
            'v5_binding': v5.binding(), 'launch_policy': LAUNCH_POLICY}


def frozen_catalog(output_dir: Path) -> Path:
    return v5.frozen_catalog(output_dir)


def launch_arguments(output_dir: Path) -> tuple[str, ...]:
    path = frozen_catalog(output_dir)
    return (*LAUNCH_ARGUMENTS, '-c', 'model_catalog_json=' + json.dumps(str(path)))


def project(rollout_raw: bytes, events_raw: bytes, final_raw: bytes, *, prompt: str,
            model: str, reasoning: str, cwd: Path) -> dict[str, Any]:
    prior = v5.project(rollout_raw, events_raw, final_raw, prompt=prompt,
                       model=model, reasoning=reasoning, cwd=cwd)
    return {'policy': POLICY, 'reader_binding': binding(), 'launch_policy': LAUNCH_POLICY,
            'reported': prior['reported'], 'v5_projection': prior,
            'native_source_authenticated': False, 'effective_tool_inventory_attested': False,
            'pre_dispatch_tool_disable_attested': False}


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
