"""Opt-in compiled-ID admission, with old import policies left intact."""
from copy import deepcopy
import json

import pytest

from hbqrs import cli, core, ladder_uncertainty, scoring_v2
from hbqrs import completion_readiness, scoring_completion_envelope, scoring_grouped_completion
from test_longform_runner import _catalog


@pytest.fixture
def invented(tmp_path):
    registry, bundles = _catalog(tmp_path)
    modules = json.loads(registry.read_bytes()); bundle = json.loads(bundles.read_bytes())[0]
    leaf = modules[0]["tree"][0]
    modules[0]["tree"] = [dict(deepcopy(leaf), id=f"craft.synthetic.q{i}", criterion_key=f"craft.synthetic.q{i}") for i in range(7)]
    records = [{"artifact_id": "synthetic", "bundle_id": bundle["bundle_id"], "question_id": q["id"],
                "verdict": "YES", "confidence": 1.0,
                "evidence": [{"reference": "invented", "summary": "Invented evidence, not source-grounded."}]}
               for q in modules[0]["tree"]]
    contract = {"contract_version": 1, "contract_id": "synthetic", "artifact_id": "synthetic",
                "context": {"artifact_kind": "prose_fiction", "declared_scope": "work", "completion_status": "complete",
                            "background": [], "constraints": [], "audience": []},
                "preferences": [], "priorities": [], "weighted_goals": [], "binding_requirements": []}
    return modules, bundle, records, contract, registry, bundles


def overlapping(bundle):
    duplicate = deepcopy(bundle)
    duplicate["penalty_modules"] = [{"module_id": "craft.synthetic", "cap_points": 5}]
    return duplicate


def test_fourteen_compiled_slots_seven_ids_reject_only_under_new_policy(invented):
    modules, bundle, records, _contract, _registry, _bundles = invented
    duplicate = overlapping(bundle); before = deepcopy((modules, duplicate, records))
    slots = core.compiled_questions(core.compile_bundle(modules, duplicate))
    assert len(slots) == 14 and len({q["question"]["id"] for q in slots}) == 7
    for policy in ("strict_import_v1", "strict_import_v2", "strict_import_v3"):
        result = scoring_v2.score_bundle(modules, duplicate, records, artifact_id="synthetic", admission_policy=policy)
        assert result["import_admission"]["policy"] == policy
        assert result["import_admission"]["supplied_questions"] == 7
        assert "compiled_questions" not in result["import_admission"]
    assert scoring_v2.validate_import_admission(modules, duplicate, records, admission_policy="historical_permissive_v1") is None
    for function in (scoring_v2.validate_import_admission, scoring_v2.score_bundle):
        with pytest.raises(core.HBQError, match="strict_import_v4: duplicate compiled criterion IDs: craft.synthetic.q0"):
            function(modules, duplicate, records, artifact_id="synthetic", admission_policy="strict_import_v4")
    assert (modules, duplicate, records) == before


def test_valid_v4_retains_v3_score_identity_and_contract_checks(invented):
    modules, bundle, records, contract, _registry, _bundles = invented
    old = scoring_v2.score_bundle(modules, bundle, records, task_contract=contract, admission_policy="strict_import_v3")
    new = scoring_v2.score_bundle(modules, bundle, records, task_contract=contract, admission_policy="strict_import_v4")
    old_admission = old.pop("import_admission"); new_admission = new.pop("import_admission")
    assert json.dumps(new, sort_keys=True, allow_nan=False) == json.dumps(old, sort_keys=True, allow_nan=False)
    assert new["artifact_id"] == "synthetic"
    assert new_admission["policy"] == "strict_import_v4" and new_admission["compiled_questions"] == 7
    assert new_admission["task_contract_schema_sha256"] == old_admission["task_contract_schema_sha256"]
    assert new_admission["supplied_questions"] == 7 and new_admission["omitted_questions"] == 0
    for malformed in (dict(contract, extra=True), dict(contract, artifact_id="different")):
        with pytest.raises(core.HBQError):
            scoring_v2.score_bundle(modules, bundle, records, task_contract=malformed, admission_policy="strict_import_v4")
    ladder = ladder_uncertainty.score_bundle(modules, bundle, records, task_contract=contract, admission_policy="strict_import_v4")
    assert ladder["historical_report"]["artifact_id"] == ladder["candidate_report"]["artifact_id"] == "synthetic"
    assert ladder["historical_report"]["import_admission"]["policy"] == ladder["candidate_report"]["import_admission"]["policy"] == "strict_import_v4"


@pytest.mark.parametrize("report_version", [1, 2])
def test_real_score_cli_v4_rejects_duplicate_and_accepts_unique(invented, tmp_path, capsys, report_version):
    modules, bundle, records, contract, registry, bundles = invented
    registry.write_text(json.dumps(modules), encoding="utf-8")
    bundles.write_text(json.dumps([overlapping(bundle)]), encoding="utf-8")
    verdicts = tmp_path / "verdicts.json"; verdicts.write_text(json.dumps(records), encoding="utf-8")
    task_contract = tmp_path / "task-contract.json"; task_contract.write_text(json.dumps(contract), encoding="utf-8")
    output = tmp_path / "score.json"
    args = ["--registry", str(registry), "--bundles", str(bundles), "score", bundle["bundle_id"], str(verdicts),
            "--task-contract", str(task_contract), "--admission-policy", "strict_import_v4", "--report-version", str(report_version), "-o", str(output)]
    with pytest.raises(SystemExit) as failure: cli.main(args)
    assert failure.value.code == 2 and not output.exists()
    assert "duplicate compiled criterion IDs" in capsys.readouterr().err
    bundles.write_text(json.dumps([bundle]), encoding="utf-8")
    # No verdict identity is available: only the task contract can supply it.
    verdicts.write_text("[]", encoding="utf-8")
    assert cli.main(args) == 0
    report = json.loads(output.read_bytes())
    assert report["import_admission"]["policy"] == "strict_import_v4"
    assert report["artifact_id"] == "synthetic"
    # V4 also retains the compact-input identity conflict guard from v2/v3.
    compact = {records[0]["question_id"]: dict(records[0], question_id=records[1]["question_id"])}
    verdicts.write_text(json.dumps(compact), encoding="utf-8")
    with pytest.raises(SystemExit) as conflict: cli.main(args)
    assert conflict.value.code == 2


def test_v4_completion_rejects_duplicate_and_matches_v3_on_unique_bank(invented):
    modules, bundle, records, contract, _registry, _bundles = invented
    records[0]["verdict"] = "CANNOT_ASSESS"
    before = deepcopy((modules, bundle, records, contract))
    def finite(policy, selected=bundle):
        return scoring_completion_envelope.completion_envelope(
            modules, selected, records, artifact_id="synthetic", task_contract=contract, admission_policy=policy)
    def grouped(policy, selected=bundle):
        return scoring_grouped_completion.grouped_completion_envelope(
            modules, selected, records, "synthetic", contract, admission_policy=policy)
    old, new = finite("strict_import_v3"), finite("strict_import_v4")
    old_admission, new_admission = old.pop("admission"), new.pop("admission")
    assert old == new and old_admission["policy"] == "strict_import_v3"
    assert new_admission["policy"] == "strict_import_v4" and new_admission["compiled_questions"] == 7
    old_group, new_group = grouped("strict_import_v3"), grouped("strict_import_v4")
    old_group.pop("admission")
    assert new_group.pop("admission")["policy"] == "strict_import_v4"
    assert old_group == new_group
    assert (new_group["lower"], new_group["upper"]) == tuple(new["numeric_completion_bounds"][k] for k in ("lower", "upper"))
    ready = completion_readiness.readiness(modules, bundle, records, artifact_id="synthetic", task_contract=contract,
                                            admission_policy="strict_import_v4", threshold=50)
    assert ready["completion_envelope"]["admission"]["policy"] == "strict_import_v4"
    assert ready["completion_readiness"]["bounds"] == new["numeric_completion_bounds"]
    for function in (finite, grouped):
        with pytest.raises(core.HBQError, match="strict_import_v4: duplicate compiled criterion IDs"):
            function("strict_import_v4", overlapping(bundle))
    with pytest.raises(core.HBQError, match="strict_import_v4: duplicate compiled criterion IDs"):
        completion_readiness.readiness(modules, overlapping(bundle), records, artifact_id="synthetic",
                                       task_contract=contract, admission_policy="strict_import_v4")
    with pytest.raises(core.HBQError, match="task contract violates"):
        scoring_completion_envelope.completion_envelope(modules, bundle, records, artifact_id="synthetic",
                                                         task_contract=dict(contract, extra=True), admission_policy="strict_import_v4")
    with pytest.raises(core.HBQError, match="task contract violates"):
        scoring_grouped_completion.grouped_completion_envelope(modules, bundle, records, "synthetic",
                                                               dict(contract, extra=True), admission_policy="strict_import_v4")
    with pytest.raises(core.HBQError, match="Task contract violates"):
        completion_readiness.readiness(modules, bundle, records, artifact_id="synthetic",
                                       task_contract=dict(contract, extra=True), admission_policy="strict_import_v4")
    assert (modules, bundle, records, contract) == before
