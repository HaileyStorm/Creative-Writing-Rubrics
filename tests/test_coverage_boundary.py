"""Invented boundary and real CLI/runner integration; no provider contact."""
from copy import deepcopy
import json
import math

import pytest

from hbqrs import cli, core, coverage_boundary as boundary, runner, runner_v2, scoring_v2
from test_longform_runner import _catalog, _questions


@pytest.fixture
def case(tmp_path):
    registry, bundles = _catalog(tmp_path)
    modules = json.loads(registry.read_bytes())
    leaf = modules[0]["tree"][0]
    other = dict(deepcopy(leaf), id="craft.synthetic.other", criterion_key="craft.synthetic.other")
    modules[0]["tree"].append(other)
    bundle = json.loads(bundles.read_bytes())[0]
    component = {"module_id": modules[0]["module_id"], "include_question_ids": [leaf["id"]]}
    bundle["domains"] = [
        {"domain_id": "yes", "points": 33.3, "components": [component]},
        {"domain_id": "unknown", "points": 66.7, "components": [dict(component, include_question_ids=[other["id"]])]},
    ]
    bundle["coverage_policy"]["minimum_weighted_coverage"] = .333
    verdicts = [{"question_id": q["id"], "verdict": state, "confidence": .8,
                 "evidence": [{"reference": "invented", "summary": "Synthetic evidence."}]}
                for q, state in zip(modules[0]["tree"], ("YES", "CANNOT_ASSESS"))]
    registry.write_text(json.dumps(modules), encoding="utf-8")
    bundles.write_text(json.dumps([bundle]), encoding="utf-8")
    return modules, bundle, verdicts, registry, bundles


def test_equality_below_and_unchanged_historical_score(case):
    modules, bundle, verdicts, *_ = case
    before = deepcopy((modules, bundle, verdicts))
    legacy = core.score_bundle(modules, bundle, verdicts)
    assert legacy["coverage"] == .333 and legacy["status"] == "PROVISIONAL"
    assert scoring_v2.score_bundle(modules, bundle, verdicts)["status"] == "PROVISIONAL"
    exact = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    assert exact["status"] == "SCORED"
    assert exact["coverage_decision"] == {"policy": boundary.EXACT, "coverage": {"numerator": 333, "denominator": 1000},
        "minimum": {"numerator": 333, "denominator": 1000}, "meets_minimum": True, "historical_status": "PROVISIONAL"}
    for key in legacy:
        if key not in {"$schema", "status"}: assert exact[key] == legacy[key]
    bundle["coverage_policy"]["minimum_weighted_coverage"] = math.nextafter(.333, math.inf)
    below = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    assert below["coverage"] == .333 and below["status"] == "PROVISIONAL"
    assert below["coverage_decision"]["meets_minimum"] is False
    bundle["coverage_policy"]["minimum_weighted_coverage"] = .333
    assert (modules, bundle, verdicts) == before


def test_exact_products_na_dynamic_goals_and_gate_precedence(case):
    modules, bundle, verdicts, *_ = case
    # Nested products are formed from decimal factors, not the rounded compiled product.
    yes, unknown = modules[0]["tree"]
    yes["weight"] = 1; unknown["weight"] = 1
    modules[0]["tree"] = [{"type": "group", "id": "g", "weight": .1,
                           "children": [dict(yes, weight=.2), dict(unknown, weight=.4)]}]
    bundle["domains"] = [{"domain_id": "yes", "points": 100, "components": [{"module_id": modules[0]["module_id"], "weight": .3}]}]
    bundle["coverage_policy"]["minimum_weighted_coverage"] = .3333333333333333
    report = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    assert report["coverage_decision"]["coverage"] == {"numerator": 1, "denominator": 3}
    verdicts[1]["verdict"] = "NOT_APPLICABLE"
    report = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    assert report["coverage_decision"]["coverage"] == {"numerator": 1, "denominator": 1}
    gate = dict(yes, id="craft.synthetic.gate", question_type="hard_gate")
    modules[0]["tree"].append(gate)
    for state, status in (("NO", "INELIGIBLE"), ("CANNOT_ASSESS", "UNRESOLVED")):
        result = scoring_v2.score_bundle(modules, bundle, verdicts + [{"question_id": gate["id"], "verdict": state}], coverage_threshold_policy=boundary.EXACT)
        assert result["status"] == status
    # A dynamically generated weighted goal has no original module-tree leaf.
    bundle["task_contract_domain_id"] = "yes"
    contract = {"contract_id": "invented", "weighted_goals": [{"goal_id": "new", "atomic_question": "Is it clear?", "weight": .6,
        "source": {"reference": "invented"}}], "binding_requirements": []}
    assert scoring_v2.score_bundle(modules, bundle, verdicts, task_contract=contract, coverage_threshold_policy=boundary.EXACT)["coverage_decision"]["policy"] == boundary.EXACT


@pytest.mark.parametrize("version", [1, 2])
def test_actual_score_cli(case, tmp_path, version):
    _modules, bundle, verdicts, registry, bundles = case
    path = tmp_path / "verdicts.json"; path.write_text(json.dumps(verdicts), encoding="utf-8")
    output = tmp_path / "score.json"
    args = ["--registry", str(registry), "--bundles", str(bundles), "score", bundle["bundle_id"], str(path),
            "--report-version", str(version), "-o", str(output)]
    assert cli.main(args) == 0
    assert json.loads(output.read_bytes())["status"] == "PROVISIONAL"
    assert cli.main(args + ["--coverage-threshold-policy", boundary.EXACT]) == 0
    assert json.loads(output.read_bytes())["status"] == "SCORED"


def test_actual_runner_descendant_resume_and_policy_identity(case, tmp_path, monkeypatch):
    _modules, bundle, _verdicts, registry, bundles = case
    artifact = tmp_path / "artifact.txt"; artifact.write_text("An invented scene.", encoding="utf-8")
    calls = []
    def synthetic(**kwargs):
        questions = _questions(kwargs["prompt"]); calls.append(questions)
        return json.dumps({"verdicts": [{"question_id": q["question_id"],
            "verdict": "CANNOT_ASSESS" if q["question_id"].endswith("other") else "YES", "confidence": .8,
            "evidence": [{"kind": "exact_quote", "reference": "invented", "exact_quote": "invented scene", "summary": None}],
            "note": "Synthetic."} for q in questions]}), {"reported": {"provider": "openai", "model": "gpt-6.1-sol",
                "reasoning_effort": "high", "session_id": "synthetic-boundary-session"}}
    monkeypatch.setattr(runner, "_call_codex", synthetic)
    opts = dict(artifact_path=artifact, artifact_id="invented", bundle_id=bundle["bundle_id"], registry=registry, bundles=bundles,
        provider="codex", model="gpt-6.1-sol", reasoning="high", batch_size=32, batch_attempts=1, allow_remote=True)
    output = tmp_path / "exact"
    summary = runner_v2.run_judge(**opts, output_dir=output, coverage_threshold_policy=boundary.EXACT)
    assert summary["status"] == "SCORED" and len(calls) == 1
    for name in ("score.json", "score.v2.json"):
        assert json.loads((output / name).read_bytes())["coverage_decision"]["policy"] == boundary.EXACT
    manifest = (output / "run.json").read_bytes()
    assert json.loads(manifest)["configuration"]["coverage_threshold"] == boundary.binding()
    assert runner_v2.run_judge(**opts, output_dir=output, resume=True)["status"] == "SCORED"
    assert len(calls) == 1 and (output / "run.json").read_bytes() == manifest
    with pytest.raises(core.HBQError, match="coverage threshold policy changed"):
        runner_v2.run_judge(**opts, output_dir=output, resume=True, coverage_threshold_policy=boundary.HISTORICAL)
    old = tmp_path / "legacy"
    assert runner_v2.run_judge(**opts, output_dir=old)["status"] == "PROVISIONAL"
    assert "coverage_threshold" not in json.loads((old / "run.json").read_bytes())["configuration"]
    with pytest.raises(core.HBQError, match="coverage threshold policy changed"):
        runner_v2.run_judge(**opts, output_dir=old, resume=True, coverage_threshold_policy=boundary.EXACT)
    assert len(calls) == 2


def test_unused_module_shared_leaf_cannot_change_selected_coverage(case):
    modules, bundle, verdicts, *_ = case
    yes, unknown = modules[0]["tree"]
    modules[0]["tree"] = [{"type": "group", "id": "g", "weight": 1, "children": [yes, unknown]}]
    bundle["domains"] = [{"domain_id": "yes", "points": 100,
                          "components": [{"module_id": modules[0]["module_id"]}]}]
    bundle["coverage_policy"]["minimum_weighted_coverage"] = .75
    selected = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    # Intentionally reuse the same Python leaf object, as YAML aliases can do.
    # Its identical group ID belongs to a different, unselected module.
    modules.append({"module_id": "unused", "tree": [
        {"type": "group", "id": "g", "weight": 9, "children": [yes]}]})
    with_unused = scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT)
    assert with_unused == selected
    assert with_unused["status"] == "PROVISIONAL"
    assert with_unused["coverage_decision"]["coverage"] == {"numerator": 1, "denominator": 2}
    # An unused leaf is not a scoring operand and must not be newly admitted/parsed.
    modules[-1]["tree"][0]["children"].append({"type": "question", "id": "unused.bad", "weight": "unused"})
    assert scoring_v2.score_bundle(modules, bundle, verdicts, coverage_threshold_policy=boundary.EXACT) == selected
