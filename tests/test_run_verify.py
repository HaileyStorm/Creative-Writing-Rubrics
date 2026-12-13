from __future__ import annotations

import gzip
import hashlib
import json
from unittest.mock import patch
from pathlib import Path
from typing import Any

import pytest

from hbqrs import core, runner
from hbqrs.longform import resolve_local_bundle_plan, segment_longform
from hbqrs.paths import bundles_path, registry_path
from hbqrs.run_verify import verify_binary_run
from _run_verify_fixture import build_fixture as _fixture, write_json as _write
import _run_verify_fixture


def _rewrite_configuration(run: Path, mutate) -> None:
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    mutate(manifest["configuration"])
    manifest["config_sha256"] = hashlib.sha256(runner._json_bytes(manifest["configuration"])).hexdigest()
    _write(run / "run.json", manifest)


def _rewrite_checkpoint(run: Path, batch: int, mutate) -> None:
    path = run / "responses" / f"batch-{batch:04d}.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    mutate(value)
    _write(path, value)


def _rewrite_score(run: Path, name: str = "score.json") -> None:
    path = run / name
    value = json.loads(path.read_text(encoding="utf-8"))
    value["status"] = "forged"
    _write(path, value)


def _add_rejected_retry(run: Path) -> None:
    checkpoint = run / "responses" / "batch-0001.json"
    record = json.loads(checkpoint.read_text(encoding="utf-8"))
    base_prompt = gzip.decompress(checkpoint.with_suffix(".prompt.txt.gz").read_bytes()).decode("utf-8")
    base_hash = hashlib.sha256(base_prompt.encode("utf-8")).hexdigest()
    rejected_path = run / "responses" / "rejected" / "batch-0001" / "attempt-0001.json"
    rejection = {"format_version": 4, "batch": 1, "attempt": 1, "sequence": 1, "previous_rejected_sha256": None, "stage": "model_output", "retry_policy": {"batch_attempts": 3}, "prompt_sha256": base_hash, "base_prompt_sha256": base_hash, "effective_prompt_sha256": base_hash, "validation_feedback_policy": runner.VALIDATION_FEEDBACK_POLICY, "validation_feedback": None, "raw_content": {"encoding": "utf-8", "text": "{}", "bytes": 2, "sha256": hashlib.sha256(b"{}").hexdigest()}, "provider": {"reported": {"provider": "openai", "model": "gpt-5.6-sol", "reasoning_effort": "high", "session_id": "retry-session-1"}}, "error": {"class": "HBQError", "message": "fixture rejection"}}
    _write(rejected_path, rejection)
    effective, feedback = runner._feedback_for_rejection(base_prompt=base_prompt, base_prompt_sha256=base_hash, previous_rejection=(rejected_path, rejection))
    record["accepted_attempt"] = 2
    record["rejected_chain"] = {"count": 1, "head_sha256": hashlib.sha256(rejected_path.read_bytes()).hexdigest()}
    record["validation_feedback"] = feedback
    record["effective_prompt_sha256"] = hashlib.sha256(effective.encode("utf-8")).hexdigest()
    _write(checkpoint, record)
    previous = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    for batch in range(2, 7):
        path = run / "responses" / f"batch-{batch:04d}.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        value["previous_checkpoint_sha256"] = previous
        _write(path, value)
        previous = hashlib.sha256(path.read_bytes()).hexdigest()


def _rechain_from(run: Path, batch: int) -> None:
    previous = hashlib.sha256((run / "responses" / f"batch-{batch:04d}.json").read_bytes()).hexdigest()
    for number in range(batch + 1, 7):
        path = run / "responses" / f"batch-{number:04d}.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        value["previous_checkpoint_sha256"] = previous
        _write(path, value)
        previous = hashlib.sha256(path.read_bytes()).hexdigest()


def _refresh_rejected_retry_binding(run: Path, rejected: Path, rejection: dict[str, Any]) -> None:
    checkpoint = run / "responses" / "batch-0001.json"
    record = json.loads(checkpoint.read_text(encoding="utf-8"))
    record["rejected_chain"]["head_sha256"] = hashlib.sha256(rejected.read_bytes()).hexdigest()
    base_prompt = gzip.decompress(checkpoint.with_suffix(".prompt.txt.gz").read_bytes()).decode("utf-8")
    effective, feedback = runner._feedback_for_rejection(base_prompt=base_prompt, base_prompt_sha256=hashlib.sha256(base_prompt.encode("utf-8")).hexdigest(), previous_rejection=(rejected, rejection))
    record["validation_feedback"] = feedback
    record["effective_prompt_sha256"] = hashlib.sha256(effective.encode("utf-8")).hexdigest()
    _write(checkpoint, record)
    _rechain_from(run, 1)


def test_verifies_a_genuine_complete_v4_run_and_returns_raw_commitments(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    result = verify_binary_run(run, frozen)
    assert result["verdict_count"] == 179 and result["checkpoint_count"] == 6 and len(result["sessions"]) == 6
    assert result["checkpoint_chain_head_sha256"] == hashlib.sha256((run / "responses" / "batch-0006.json").read_bytes()).hexdigest()
    assert len(result["commitments"]["prompts"]) == len(result["commitments"]["accepted_response_artifacts"]) == 6
    assert result["commitments"]["rejected_attempts"] == []
    assert "batch_response_schemas" not in result["commitments"]
    with pytest.raises(core.HBQError):
        verify_binary_run(run, {**frozen, "contexts": []})


def test_verifies_artifact_only_run_without_admitting_missing_bindings(tmp_path: Path, monkeypatch) -> None:
    real_run_judge = runner.run_judge

    def artifact_only_run(**kwargs):
        # Reuse the genuine offline constructor, but ask the actual runner to
        # save a run with no contexts. Do not rewrite its saved commitments.
        assert kwargs["task_contract_path"] is None
        kwargs["context_paths"] = ()
        return real_run_judge(**kwargs)

    def unexpected_provider(*args, **kwargs):
        pytest.fail("Unexpected provider boundary in an offline fixture")

    monkeypatch.setattr(runner, "run_judge", artifact_only_run)
    for name in ("_call_openai", "_call_grok", "_call_nous"):
        monkeypatch.setattr(runner, name, unexpected_provider)
    # The fixture patches _call_codex while constructing real saved checkpoints.
    run, frozen = _fixture(
        tmp_path, task_contract_enabled=False,
        response_schema_mode="batch_question_ids_v1",
        response_json_policy=runner.RESPONSE_JSON_FINITE_POLICY,
    )
    frozen["contexts"] = []
    configuration = json.loads((run / "run.json").read_bytes())["configuration"]
    assert configuration["contexts"] == []
    assert configuration["task_contract"] is None
    assert verify_binary_run(run, frozen)["verdict_count"] > 0

    missing_contexts = dict(frozen)
    del missing_contexts["contexts"]
    with pytest.raises(core.HBQError, match="Frozen context bindings are missing"):
        verify_binary_run(run, missing_contexts)
    for invalid_contexts in (None, "not-a-list", [{}]):
        with pytest.raises(core.HBQError, match="Frozen context binding"):
            verify_binary_run(run, {**frozen, "contexts": invalid_contexts})
    with pytest.raises(core.HBQError, match="Frozen prompt bindings are missing"):
        verify_binary_run(run, {**frozen, "prompts": []})


def test_verifies_a_genuine_complete_v4_run_with_batch_response_schemas(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path, response_schema_mode="batch_question_ids_v1")
    records = json.loads((run / "run.json").read_text(encoding="utf-8"))["configuration"]["batch_response_schemas"]
    result = verify_binary_run(run, frozen)
    assert result["checkpoint_count"] == len(records) == 6
    assert result["commitments"]["batch_response_schemas"] == records


@pytest.mark.parametrize("policy", [runner.RESPONSE_JSON_UNIQUE_KEYS_POLICY, runner.RESPONSE_JSON_FINITE_POLICY])
def test_verifier_requires_frozen_response_json_policy(tmp_path: Path, policy: str) -> None:
    run, frozen = _fixture(tmp_path, response_schema_mode="batch_question_ids_v1", response_json_policy=policy)
    assert verify_binary_run(run, frozen)["checkpoint_count"] == 6
    frozen["execution"]["response_json_policy"] = (runner.RESPONSE_JSON_FINITE_POLICY if policy == runner.RESPONSE_JSON_UNIQUE_KEYS_POLICY else runner.RESPONSE_JSON_UNIQUE_KEYS_POLICY)
    with pytest.raises(core.HBQError, match="configuration"):
        verify_binary_run(run, frozen)
    del frozen["execution"]["response_json_policy"]
    with pytest.raises(core.HBQError, match="configuration"):
        verify_binary_run(run, frozen)


@pytest.mark.parametrize("strict", [False, True])
def test_verifier_replays_accepted_response_using_frozen_json_policy(tmp_path: Path, strict: bool) -> None:
    run, frozen = _fixture(tmp_path, response_schema_mode="batch_question_ids_v1" if strict else None)
    checkpoint_path = run / "responses/batch-0001.json"
    checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    message_path = run / checkpoint["response_artifact"]["path"]
    raw = message_path.read_bytes()
    marker = b'"verdict": "YES"'
    assert marker in raw
    raw = raw.replace(marker, b'"verdict": "YES", "verdict": "YES"', 1)
    message_path.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    checkpoint["response_artifact"].update(bytes=len(raw), sha256=digest)
    checkpoint["response_sha256"] = digest
    _write(checkpoint_path, checkpoint)
    _rechain_from(run, 1)
    if strict:
        with pytest.raises(core.HBQError, match="raw response cannot be replayed") as error:
            verify_binary_run(run, frozen)
        assert "duplicate object keys" in str(error.value.__cause__)
        with pytest.raises(core.HBQError, match="raw response cannot be replayed"):
            runner._load_checkpoints(run, artifact_text=Path(frozen["artifact"]["path"]).read_text(encoding="utf-8"),
                context_texts=[Path(x["path"]).read_text(encoding="utf-8") for x in frozen["contexts"]], batch_attempts=3)
        with pytest.raises(core.HBQError, match="does not match the run"):
            runner._load_checkpoints(run, artifact_text="", context_texts=[], batch_attempts=3,
                response_json_policy=runner.RESPONSE_JSON_LEGACY_POLICY)
    else:
        assert verify_binary_run(run, frozen)["checkpoint_count"] == 6


def test_rejects_batch_response_schema_tampering_and_incomplete_initialization(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path / "schema-tamper", response_schema_mode="batch_question_ids_v1")
    records = json.loads((run / "run.json").read_text(encoding="utf-8"))["configuration"]["batch_response_schemas"]
    (run / records[0]["path"]).write_bytes(runner._json_bytes({"forged": True}))
    with pytest.raises(core.HBQError, match="Batch response-schema drift"):
        verify_binary_run(run, frozen)

    run, frozen = _fixture(tmp_path / "initialization-tamper", response_schema_mode="batch_question_ids_v1")
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    manifest["response_schema_initialization"] = "pending"
    _write(run / "run.json", manifest)
    with pytest.raises(core.HBQError, match="initialization is incomplete"):
        verify_binary_run(run, frozen)


def test_rejects_unknown_frozen_response_schema_mode(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    frozen["execution"]["response_schema_mode"] = "unknown"
    with pytest.raises(core.HBQError, match="response schema mode is malformed"):
        verify_binary_run(run, frozen)


@pytest.mark.parametrize(
    "prompt_rendering_version",
    (runner.PROMPT_RENDERING_VERSION, runner.LEGACY_PROMPT_RENDERING_VERSION),
)
def test_verifies_a_complete_run_without_a_task_contract(
    tmp_path: Path, prompt_rendering_version: int
) -> None:
    run, frozen = _fixture(
        tmp_path,
        prompt_rendering_version=prompt_rendering_version,
        task_contract_enabled=False,
    )
    result = verify_binary_run(run, frozen)
    configuration = json.loads((run / "run.json").read_text(encoding="utf-8"))["configuration"]
    assert result["verdict_count"] > 0
    assert configuration["task_contract"] is None
    if prompt_rendering_version == runner.PROMPT_RENDERING_VERSION:
        assert configuration["task_contract_judge_context"] is None
        assert configuration["scope_compatibility"] is None


@pytest.mark.parametrize(
    "field",
    ["scope_compatibility_override", "longform_scope_compatibility_proof"],
)
@pytest.mark.parametrize(
    "prompt_rendering_version",
    (runner.PROMPT_RENDERING_VERSION, runner.LEGACY_PROMPT_RENDERING_VERSION),
)
def test_taskless_run_rejects_scope_compatibility_evidence(
    tmp_path: Path,
    field: str,
    prompt_rendering_version: int,
) -> None:
    run, frozen = _fixture(
        tmp_path,
        prompt_rendering_version=prompt_rendering_version,
        task_contract_enabled=False,
    )
    frozen[field] = {"format_version": 999, "forged": True}
    with pytest.raises(core.HBQError, match="requires a task contract"):
        verify_binary_run(run, frozen)


def test_verifies_a_complete_terminal_sidecar_v5_run_and_rejects_sidecar_tamper(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    frozen["execution"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    manifest["format_version"] = 5
    manifest["configuration"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest["config_sha256"] = hashlib.sha256(runner._json_bytes(manifest["configuration"])).hexdigest()
    _write(run / "run.json", manifest)
    previous = None
    checkpoint_paths = sorted((run / "responses").glob("batch-*.json"))
    for path in checkpoint_paths:
        record = json.loads(path.read_text(encoding="utf-8"))
        record["format_version"] = 5
        record["previous_checkpoint_sha256"] = previous
        _write(path, record)
        previous = hashlib.sha256(path.read_bytes()).hexdigest()
    for path in checkpoint_paths:
        record = json.loads(path.read_text(encoding="utf-8"))
        runner._write_attempt_start(
            output_dir=run,
            config_sha256=manifest["config_sha256"],
            batch_number=record["batch"],
            attempt_number=record["accepted_attempt"],
            base_prompt_sha256=record["base_prompt_sha256"],
            effective_prompt_sha256=record["effective_prompt_sha256"],
            batch_attempts=3,
        )
        runner._settle_attempt(
            output_dir=run,
            batch_number=record["batch"],
            attempt_number=record["accepted_attempt"],
            outcome="accepted",
            evidence_kind="accepted_checkpoint",
            evidence_path=path,
        )
    verified = verify_binary_run(run, frozen)
    assert verified["checkpoint_count"] == 6
    assert verified["attempt_lifecycle_count"] == 6
    assert [item["path"] for item in verified["commitments"]["attempt_lifecycle"]] == sorted(
        item["path"] for item in verified["commitments"]["attempt_lifecycle"]
    )
    unknown = run / "responses" / "attempt-lifecycle" / "batch-0001" / "attempt-0001.extra.json"
    unknown.write_text("{}", encoding="utf-8")
    with pytest.raises(core.HBQError, match="unrecognized artifact"):
        verify_binary_run(run, frozen)
    unknown.unlink()
    runner._write_attempt_start(
        output_dir=run, config_sha256=manifest["config_sha256"], batch_number=999,
        attempt_number=1, base_prompt_sha256="0" * 64, effective_prompt_sha256="0" * 64, batch_attempts=3,
    )
    extra_rejection = runner._write_rejected_attempt(
        output_dir=run, batch_number=999, base_prompt_sha256="0" * 64,
        effective_prompt_sha256="0" * 64, validation_feedback_policy=None, feedback=None,
        content=None, provider_record=None, error=core.HBQError("fixture"), stage="provider",
        batch_attempts=3, attempt_outcome="provider_retryable_failure",
    )
    runner._settle_attempt(
        output_dir=run, batch_number=999, attempt_number=1,
        outcome="provider_retryable_failure", evidence_kind="rejected_attempt", evidence_path=extra_rejection,
    )
    with pytest.raises(core.HBQError, match="outside the checkpoint plan"):
        verify_binary_run(run, frozen)
    extra_rejection.unlink()
    extra_rejection.parent.rmdir()
    extra_rejection.parent.parent.rmdir()
    for path in (run / "responses" / "attempt-lifecycle" / "batch-0999").glob("*"):
        path.unlink()
    (run / "responses" / "attempt-lifecycle" / "batch-0999").rmdir()
    sidecar = run / "responses" / "attempt-lifecycle" / "batch-0001" / "attempt-0001.settled.json"
    value = json.loads(sidecar.read_text(encoding="utf-8"))
    value["outcome"] = "schema_or_quote_failure"
    _write(sidecar, value)
    with pytest.raises(core.HBQError, match="checkpoint settlement is not bound"):
        verify_binary_run(run, frozen)


@pytest.mark.parametrize("mixed_checkpoint", [False, True])
def test_terminal_v5_verifier_rejects_sidecar_free_or_mixed_checkpoints(tmp_path: Path, mixed_checkpoint: bool) -> None:
    run, frozen = _fixture(tmp_path)
    frozen["execution"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    manifest["format_version"] = 5
    manifest["configuration"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest["config_sha256"] = hashlib.sha256(runner._json_bytes(manifest["configuration"])).hexdigest()
    _write(run / "run.json", manifest)
    previous = None
    for index, path in enumerate(sorted((run / "responses").glob("batch-*.json")), start=1):
        record = json.loads(path.read_text(encoding="utf-8"))
        record["format_version"] = 4 if mixed_checkpoint and index == 1 else 5
        record["previous_checkpoint_sha256"] = previous
        _write(path, record)
        previous = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(core.HBQError, match="mixed checkpoint formats|lacks a start sidecar"):
        verify_binary_run(run, frozen)


def test_terminal_v5_verifier_accepts_manual_reconcile_without_provider_session(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    frozen["execution"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    manifest["format_version"] = 5
    manifest["configuration"]["attempt_lifecycle_policy"] = runner.ATTEMPT_LIFECYCLE_POLICY
    manifest["config_sha256"] = hashlib.sha256(runner._json_bytes(manifest["configuration"])).hexdigest()
    _write(run / "run.json", manifest)
    checkpoints = sorted((run / "responses").glob("batch-*.json"))
    first = checkpoints[0]
    first_record = json.loads(first.read_text(encoding="utf-8"))
    prompt = gzip.decompress(first.with_suffix(".prompt.txt.gz").read_bytes()).decode("utf-8")
    prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    rejection_path = run / "responses" / "rejected" / "batch-0001" / "attempt-0001.json"
    rejection = {
        "format_version": 5, "batch": 1, "attempt": 1, "sequence": 1,
        "previous_rejected_sha256": None, "stage": "manual_reconcile",
        "retry_policy": {"batch_attempts": 3}, "prompt_sha256": prompt_sha,
        "base_prompt_sha256": prompt_sha, "effective_prompt_sha256": prompt_sha,
        "validation_feedback_policy": None, "validation_feedback": None,
        "raw_content": {"encoding": "utf-8", "text": "", "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        "provider": None,
        "error": {"class": "HBQError", "message": "Manually reconciled unresolved provider attempt; no response was recovered"},
        "attempt_outcome": "provider_retryable_failure",
    }
    _write(rejection_path, rejection)
    effective, feedback = runner._feedback_for_rejection(
        base_prompt=prompt, base_prompt_sha256=prompt_sha, previous_rejection=(rejection_path, rejection)
    )
    previous = None
    for index, path in enumerate(checkpoints, start=1):
        record = json.loads(path.read_text(encoding="utf-8"))
        record["format_version"] = 5
        record["previous_checkpoint_sha256"] = previous
        if index == 1:
            record["accepted_attempt"] = 2
            record["rejected_chain"] = {"count": 1, "head_sha256": hashlib.sha256(rejection_path.read_bytes()).hexdigest()}
            record["validation_feedback"] = feedback
            record["effective_prompt_sha256"] = hashlib.sha256(effective.encode("utf-8")).hexdigest()
        _write(path, record)
        previous = hashlib.sha256(path.read_bytes()).hexdigest()
    for path in checkpoints:
        record = json.loads(path.read_text(encoding="utf-8"))
        attempt = record["accepted_attempt"]
        runner._write_attempt_start(
            output_dir=run, config_sha256=manifest["config_sha256"], batch_number=record["batch"],
            attempt_number=attempt, base_prompt_sha256=record["base_prompt_sha256"],
            effective_prompt_sha256=record["effective_prompt_sha256"], batch_attempts=3,
        )
        if record["batch"] == 1:
            runner._write_attempt_start(
                output_dir=run, config_sha256=manifest["config_sha256"], batch_number=1,
                attempt_number=1, base_prompt_sha256=prompt_sha, effective_prompt_sha256=prompt_sha, batch_attempts=3,
            )
            runner._settle_attempt(
                output_dir=run, batch_number=1, attempt_number=1,
                outcome="provider_retryable_failure", evidence_kind="manual_reconcile",
                evidence_path=None, manual_count_as="retryable",
            )
        runner._settle_attempt(
            output_dir=run, batch_number=record["batch"], attempt_number=attempt,
            outcome="accepted", evidence_kind="accepted_checkpoint", evidence_path=path,
        )
    result = verify_binary_run(run, frozen)
    assert result["rejected_attempt_count"] == 1
    assert result["attempt_lifecycle_count"] == 7


def test_verifies_crlf_artifact_and_context_without_newline_translation(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path, artifact_text="The lantern\r\nflickered.",
                           context_text="Write a lantern story.\r\nKeep it short.",
                           response_schema_mode="batch_question_ids_v1")
    assert b"\r\n" in Path(frozen["artifact"]["path"]).read_bytes()
    assert b"\r\n" in Path(frozen["contexts"][0]["path"]).read_bytes()
    assert verify_binary_run(run, frozen)["verdict_count"] == 179


def test_verifies_multiline_exact_quote(tmp_path: Path) -> None:
    class FixtureJSON:
        def __getattr__(self, name):
            return getattr(json, name)
        def dumps(self, value, **kwargs):
            if isinstance(value, dict) and set(value) == {"verdicts"}:
                source = (tmp_path / "inputs-fixture-story/source.md").read_bytes().decode("utf-8-sig")
                for verdict in value["verdicts"]:
                    verdict["evidence"][0]["exact_quote"] = source
            return json.dumps(value, **kwargs)
    with patch.object(_run_verify_fixture, "json", FixtureJSON()):
        run, frozen = _fixture(tmp_path, artifact_text="The lantern\nshone.",
                               response_schema_mode="batch_question_ids_v1")
    assert "\n" in Path(frozen["artifact"]["path"]).read_bytes().decode("utf-8")
    assert verify_binary_run(run, frozen)["verdict_count"] == 179


def test_replays_a_genuine_v2_longform_scope_proof(tmp_path: Path) -> None:
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    artifact = inputs / "source.md"
    context = inputs / "prompt.md"
    task_path = inputs / "task.json"
    artifact.write_text("The lantern flickered at dawn.", encoding="utf-8")
    context.write_text("Write a tense short story about a lantern.", encoding="utf-8")
    task = {
        "contract_version": 1, "contract_id": "longform-proof", "artifact_id": "fixture-story",
        "context": {"artifact_kind": "prose_fiction", "declared_scope": "story", "completion_status": "complete", "background": [], "constraints": [], "audience": []},
        "preferences": [], "priorities": [],
        "weighted_goals": [{"goal_id": "prompt_response", "atomic_question": "Does the story respond to its originating prompt?", "weight": 2.0, "source": {"kind": "driving_prompt", "reference": "fixture prompt", "exact_excerpt": context.read_text(encoding="utf-8")}, "applies_to": ["work"], "rationale": "Fixture task relevance."}],
        "binding_requirements": [],
    }
    _write(task_path, task)
    plan_root = tmp_path / "longform"
    persisted_source = plan_root / ".private" / "inputs" / "artifact.txt"
    persisted_source.parent.mkdir(parents=True)
    persisted_source.write_bytes(artifact.read_bytes())
    persisted_context = persisted_source.with_name("prompt.md")
    persisted_context.write_bytes(context.read_bytes())
    segmentation = segment_longform(artifact.read_text(encoding="utf-8"), artifact_id="fixture-story")
    redacted = runner._redacted_segmentation(segmentation)
    modules, bundles = core.load_modules(registry_path()), core.load_bundles(bundles_path())
    bundle = core.resolve_bundle(bundles, "prose.short_story")
    route = {
        "route_version": 1,
        "artifact_profile": {"artifact_kind": "prose_fiction", "declared_scope": "story", "completion_status": "complete", "unit_count": segmentation["unit_count"], "source_sha256": segmentation["source_sha256"]},
        "selected_bundle_id": "prose.short_story", "selected_module_ids": bundle["module_ids"],
        "selection_reasons": [{"catalog_id": "prose.short_story", "reason": "Fixture route."}],
        "sampling_plan": {"coverage_mode": "complete", "unit_ids": [unit["unit_id"] for unit in segmentation["units"]], "strata": [{"name": "complete", "unit_ids": [unit["unit_id"] for unit in segmentation["units"]]}], "global_map_required": True, "rationale": "Fixture coverage."},
        "task_contract": task,
    }
    plan = {
        "format_version": 2, "status": "PLANNED", "execution_mode": "route_only", "artifact_id": "fixture-story", "route": route,
        "local_bundle_plan": resolve_local_bundle_plan(bundles=bundles, global_bundle_id="prose.short_story", artifact_kind="prose_fiction", segmentation=segmentation),
        "segmentation": redacted,
        "source_artifact": {"path": ".private/inputs/artifact.txt", "bytes": persisted_source.stat().st_size, "sha256": hashlib.sha256(persisted_source.read_bytes()).hexdigest()},
        "context_artifacts": [{"path": ".private/inputs/prompt.md", "bytes": persisted_context.stat().st_size, "sha256": hashlib.sha256(persisted_context.read_bytes()).hexdigest()}],
        "route_validation": {"local_sample_limit": None, "binding_contract_approved": False, "explicit_local_bundle_id": None},
        "transform_policy": {"format_version": 1, "policy_id": runner.LONGFORM_RUNTIME_CONTRACT_POLICY},
        "next_step": "Fixture plan.",
    }
    plan_path = plan_root / "plan.json"
    _write(plan_path, plan)
    run, frozen = _fixture(tmp_path, input_paths=(persisted_source, persisted_context, task_path))
    task_record = runner._manifest_inputs([runner._read_text_record(task_path)])[0]
    task_record["contract_id"] = task["contract_id"]
    proof = runner._longform_scope_compatibility_proof(
        artifact_path=persisted_source,
        artifact_id="fixture-story", bundle_id="prose.short_story", task_contract=task,
        task_contract_record=task_record, route_plan_path=plan_path,
        registry_path=registry_path(), bundles_path=bundles_path(), context_paths=(persisted_context,),
    )
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    manifest["configuration"]["scope_compatibility"] = proof
    manifest["config_sha256"] = hashlib.sha256(runner._json_bytes(manifest["configuration"])).hexdigest()
    _write(run / "run.json", manifest)
    frozen.pop("scope_compatibility_override")
    frozen["longform_scope_compatibility_proof"] = proof
    assert verify_binary_run(run, frozen)["verdict_count"] == 179
    forged_proof = dict(proof)
    forged_proof["generated_contexts"] = [{"role": "longform_map", "sha256": "0" * 64}]
    frozen["longform_scope_compatibility_proof"] = forged_proof
    _rewrite_configuration(run, lambda value: value.update({"scope_compatibility": forged_proof}))
    with pytest.raises(core.HBQError, match="does not bind"):
        verify_binary_run(run, frozen)
    with pytest.raises(core.HBQError, match="exact planned binary contexts"):
        runner._longform_scope_compatibility_proof(
            artifact_path=persisted_source,
            artifact_id="fixture-story", bundle_id="prose.short_story", task_contract=task,
            task_contract_record=task_record, route_plan_path=plan_path,
            registry_path=registry_path(), bundles_path=bundles_path(), context_paths=(),
        )
    extra = inputs / "extra.md"
    extra.write_text("extra", encoding="utf-8")
    with pytest.raises(core.HBQError, match="exact generated binary contexts"):
        runner._longform_scope_compatibility_proof(
            artifact_path=persisted_source,
            artifact_id="fixture-story", bundle_id="prose.short_story", task_contract=task,
            task_contract_record=task_record, route_plan_path=plan_path,
            registry_path=registry_path(), bundles_path=bundles_path(), context_paths=(persisted_context, extra),
        )
    persisted_context.write_text("drifted", encoding="utf-8")
    with pytest.raises(core.HBQError, match="persisted context commitment drifted"):
        runner._longform_scope_compatibility_proof(
            artifact_path=persisted_source,
            artifact_id="fixture-story", bundle_id="prose.short_story", task_contract=task,
            task_contract_record=task_record, route_plan_path=plan_path,
            registry_path=registry_path(), bundles_path=bundles_path(), context_paths=(persisted_context,),
        )


def test_verifies_historical_v3_prompt_bytes_without_reinterpreting_them(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path, prompt_rendering_version=runner.LEGACY_PROMPT_RENDERING_VERSION)
    result = verify_binary_run(run, frozen)
    assert result["verdict_count"] == 179


def test_rejects_a_schema_invalid_frozen_task_contract_before_replay(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    task_path = Path(frozen["task_contract"]["path"])
    task = json.loads(task_path.read_text(encoding="utf-8"))
    task["context"]["unexpected"] = True
    _write(task_path, task)
    frozen["task_contract"]["bytes"] = task_path.stat().st_size
    frozen["task_contract"]["sha256"] = hashlib.sha256(task_path.read_bytes()).hexdigest()
    with pytest.raises(core.HBQError, match="strict schema"):
        verify_binary_run(run, frozen)


def test_replays_and_commits_a_genuine_rejected_retry_chain(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    _add_rejected_retry(run)
    result = verify_binary_run(run, frozen)
    assert result["rejected_attempt_count"] == len(result["commitments"]["rejected_attempts"]) == 1
    assert result["commitments"]["rejected_attempts"][0]["path"] == "responses/rejected/batch-0001/attempt-0001.json"
    assert len(result["sessions"]) == 7


@pytest.mark.parametrize("mutate", [
    lambda run, frozen: _rewrite_configuration(run, lambda value: value.update({"model": "forged"})),
    lambda run, frozen: _rewrite_configuration(run, lambda value: value.update({"reasoning": "low"})),
    lambda run, frozen: _rewrite_configuration(run, lambda value: value["task_contract_judge_context"].update({"sha256": "0" * 64})),
    lambda run, frozen: _rewrite_configuration(run, lambda value: value["scope_compatibility"].update({"decision_id": "forged"})),
    lambda run, frozen: _rewrite_configuration(run, lambda value: value["weight_profile"].update({"identity": False})),
    lambda run, frozen: (run / "responses" / "batch-0001.prompt.txt.gz").write_bytes(gzip.compress(b"forged", mtime=0)),
    lambda run, frozen: (run / "responses" / "batch-0006.json").unlink(),
    lambda run, frozen: _rewrite_checkpoint(run, 1, lambda value: value.update({"format_version": 3})),
    lambda run, frozen: _rewrite_checkpoint(run, 2, lambda value: value.update({"previous_checkpoint_sha256": None})),
    lambda run, frozen: _rewrite_checkpoint(run, 1, lambda value: value.update({"accepted_attempt": 2})),
    lambda run, frozen: _rewrite_checkpoint(run, 1, lambda value: value["provider"]["reported"].update({"reasoning_effort": "low"})),
    lambda run, frozen: _rewrite_score(run),
    lambda run, frozen: _rewrite_score(run, "score.v2.json"),
    lambda run, frozen: (run / "responses" / "batch-0001.provider.txt").write_text("forged", encoding="utf-8"),
])
def test_rejects_manifest_prompt_checkpoint_provider_weight_and_score_tampering(tmp_path: Path, mutate) -> None:
    run, frozen = _fixture(tmp_path)
    mutate(run, frozen)
    with pytest.raises(core.HBQError):
        verify_binary_run(run, frozen)


def test_rejects_same_byte_wrong_bound_path_and_source_schema_drift(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    duplicate = tmp_path / "same-bytes.md"
    duplicate.write_bytes(Path(frozen["artifact"]["path"]).read_bytes())
    _rewrite_configuration(run, lambda value: value["artifact"].update({"path": str(duplicate.resolve()), "name": duplicate.name}))
    with pytest.raises(core.HBQError, match="independently"):
        verify_binary_run(run, frozen)
    run, frozen = _fixture(tmp_path / "source")
    Path(frozen["artifact"]["path"]).write_text("tampered", encoding="utf-8")
    with pytest.raises(core.HBQError, match="artifact bytes drifted"):
        verify_binary_run(run, frozen)
    run, frozen = _fixture(tmp_path / "schema")
    frozen["response_schema"]["sha256"] = "0" * 64
    with pytest.raises(core.HBQError, match="response schema bytes drifted"):
        verify_binary_run(run, frozen)
    run, frozen = _fixture(tmp_path / "context")
    Path(frozen["contexts"][0]["path"]).write_text("tampered", encoding="utf-8")
    with pytest.raises(core.HBQError, match="context bytes drifted"):
        verify_binary_run(run, frozen)


def test_rejects_reused_provider_sessions_after_a_valid_checkpoint_rechain(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    _rewrite_checkpoint(run, 2, lambda value: value["provider"]["reported"].update({"session_id": "session-1"}))
    _rechain_from(run, 2)
    with pytest.raises(core.HBQError, match="reuses provider sessions"):
        verify_binary_run(run, frozen)


def test_rejects_whitespace_only_accepted_provider_session_after_rechain(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    _rewrite_checkpoint(run, 2, lambda value: value["provider"]["reported"].update({"session_id": " \t "}))
    _rechain_from(run, 2)
    with pytest.raises(core.HBQError, match="lacks a provider session"):
        verify_binary_run(run, frozen)


def test_rejects_frozen_provider_divergence_before_checkpoint_replay(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    frozen["provider"] = {"provider": "openai", "model": "forged", "reasoning_effort": "high"}
    with pytest.raises(core.HBQError, match="diverges from the Codex execution contract"):
        verify_binary_run(run, frozen)


def test_rejects_model_output_rejection_without_an_attested_provider_session(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    _add_rejected_retry(run)
    rejected = run / "responses" / "rejected" / "batch-0001" / "attempt-0001.json"
    value = json.loads(rejected.read_text(encoding="utf-8"))
    value["provider"] = None
    _write(rejected, value)
    _refresh_rejected_retry_binding(run, rejected, value)
    with pytest.raises(core.HBQError, match="Rejected provider identity drifted"):
        verify_binary_run(run, frozen)


def test_rejects_whitespace_only_rejected_provider_session_after_rebinding(tmp_path: Path) -> None:
    run, frozen = _fixture(tmp_path)
    _add_rejected_retry(run)
    rejected = run / "responses" / "rejected" / "batch-0001" / "attempt-0001.json"
    value = json.loads(rejected.read_text(encoding="utf-8"))
    value["provider"]["reported"]["session_id"] = " \n "
    _write(rejected, value)
    _refresh_rejected_retry_binding(run, rejected, value)
    with pytest.raises(core.HBQError, match="Rejected provider session is malformed"):
        verify_binary_run(run, frozen)


@pytest.mark.parametrize("profile", [False, True])
def test_verifier_requires_explicit_binding_for_guided_prompt(tmp_path: Path, monkeypatch, profile: bool) -> None:
    if profile:
        monkeypatch.setattr(runner, "_bundle_profile_judge_context", lambda *_args: {"fixture": "profile"})
    real_run_judge = runner.run_judge

    def guided_run(**kwargs):
        kwargs["quote_source_guidance"] = True
        return real_run_judge(**kwargs)

    monkeypatch.setattr(runner, "run_judge", guided_run)
    run, frozen = _fixture(tmp_path, response_schema_mode="batch_question_ids_v1")
    configuration = json.loads((run / "run.json").read_text(encoding="utf-8"))["configuration"]
    version = configuration["prompt_rendering_version"]
    frozen["execution"]["selector_policy"] = configuration["selector_policy"]
    assert version in runner.QUOTE_GUIDANCE_PROMPT_RENDERING_VERSIONS
    with pytest.raises(core.HBQError, match="does not bind"):
        verify_binary_run(run, frozen)
    frozen["execution"]["prompt_rendering_version"] = version
    assert verify_binary_run(run, frozen)["verdict_count"] > 0
    frozen["execution"]["prompt_rendering_version"] = runner.PROMPT_RENDERING_VERSION
    with pytest.raises(core.HBQError, match="does not bind"):
        verify_binary_run(run, frozen)


def test_verifies_frozen_exact_coverage_and_rejects_binding_drift(tmp_path: Path) -> None:
    # Real runner + scorer, with a local synthetic provider, exercises saved-run replay.
    from copy import deepcopy
    from hbqrs import coverage_boundary

    run, frozen = _fixture(tmp_path, response_schema_mode="batch_question_ids_v1",
                           coverage_threshold_policy=coverage_boundary.EXACT)
    binding = coverage_boundary.binding()
    assert frozen["execution"]["coverage_threshold"] == binding
    assert verify_binary_run(run, frozen)["verdict_count"] > 0
    for filename in ("score.json", "score.v2.json"):
        report = json.loads((run / filename).read_bytes())
        assert report["coverage_decision"]["policy"] == coverage_boundary.EXACT

    missing = deepcopy(frozen)
    del missing["execution"]["coverage_threshold"]
    with pytest.raises(core.HBQError):
        verify_binary_run(run, missing)
    for bad in (None, {**binding, "implementation_sha256": "0" * 64},
                {**binding, "extra": True}):
        altered = deepcopy(frozen)
        altered["execution"]["coverage_threshold"] = bad
        with pytest.raises(core.HBQError):
            verify_binary_run(run, altered)
    _rewrite_configuration(run, lambda config: config.pop("coverage_threshold"))
    with pytest.raises(core.HBQError):
        verify_binary_run(run, frozen)
