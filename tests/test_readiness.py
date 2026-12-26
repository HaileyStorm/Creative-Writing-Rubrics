from copy import deepcopy
import json

import pytest

from hbqrs import HBQError, book_root
from hbqrs.cli import main
from hbqrs.core import compile_bundle, compiled_questions, load_bundles, load_modules, resolve_bundle, score_bundle
from hbqrs.longform import normalize_score_result
from hbqrs.readiness import workflow_scorer_readiness
from hbqrs.decision_readiness import decision_readiness, interval_comparison, main as readiness_main
from hbqrs.weights import materialize_weight_profile
from test_html_report import _report


def test_gate_summary_cannot_hide_failed_or_unresolved_verdicts():
    def report(value, state):
        return dict(bundle_id="b", standard="HBQ", bundle_version="1", artifact_id=str(value),
                    status="SCORED", coverage=1, domains=[], penalties=[], hard_gate_status="VALID",
                    hard_gates=[dict(question_id="required", verdict=state)],
                    final_score=dict(observed=value, lower=value, upper=value))

    other = report(10, "YES")
    for state in ("NO", "CANNOT_ASSESS", "unknown", None):
        with pytest.raises(HBQError, match="hard_gate"):
            interval_comparison(report(90, state), other)
    failed = report(90, "CANNOT_ASSESS")
    failed["hard_gates"].append(dict(question_id="second", verdict="NO"))
    failed.update(hard_gate_status="INVALID", status="INELIGIBLE")
    assert interval_comparison(failed, other)["relation"] == "INELIGIBLE"


def test_weight_audit_distinguishes_penalties_hidden_by_display_rounding(
        modules, bundle_by_id, tmp_path, capsys):
    bundle = bundle_by_id["prose.short_story"]
    compiled = compile_bundle(modules, bundle)
    ids = [r["question"]["id"] for r in compiled["penalty_groups"][0]["questions"]]
    bank = [dict(question_id=r["question"]["id"], confidence=1, evidence=[], note="Synthetic",
                 verdict="NO" if r["question"]["id"] == ids[0] else "YES")
            for r in compiled_questions(compiled)]
    reports, paths = [], []
    for name, weight in (("left", 0.0000006), ("right", 0.0000014)):
        profile = dict(profile_id="same-name", profile_version=1, question_weights=[
            dict(question_id=q, weight=weight if q == ids[0] else 0.000001) for q in ids])
        m, b, audit = materialize_weight_profile(modules, bundle, profile)
        report = dict(score_bundle(m, b, bank), weight_profile=audit)
        path = tmp_path / (name + ".json")
        path.write_text(json.dumps(report), encoding="utf-8")
        reports.append(report)
        paths.append(str(path))
    assert interval_comparison(*reports)["relation"] == "LEFT_ABOVE"
    readiness_main([paths[0], "--compare", paths[1], "--explain", "--rounding-aware",
                    "--require-matching-weight-audit", "--require-matching-coverage-policy"])
    output = json.loads(capsys.readouterr().out)
    assert output["comparison_visible_differences"]["different_fields"] == ["weight_profile"]
    assert output["comparison"]["reason"] == "effective_weight_adjustments_differ"
    assert output["rounding_aware_comparison"]["relation"] == "INCOMPARABLE"
    other = deepcopy(reports[0])
    other["weight_profile"]["effective"]["question_weights"].reverse()
    assert interval_comparison(reports[0], other, require_matching_weight_audit=True)["relation"] == "INCONCLUSIVE"
    del other["weight_profile"]
    assert interval_comparison(reports[0], other, require_matching_weight_audit=True)["reason"] == "weight_audit_unavailable"


def test_deduction_trace_distinguishes_clipping_from_display_zero_and_missing(tmp_path, capsys):
    report = dict(bundle_id="b", artifact_id="a", status="PROVISIONAL", hard_gate_status="VALID",
                  coverage=0.5, domains=[], base_score={"observed": 2},
                  penalties=[dict(module_id="p", deduction={"observed": 3},
                                  questions=[dict(question_id="p.q", verdict="NO", weight=1)])],
                  penalty_deduction={"observed": 3}, final_score=dict(observed=0, lower=0, upper=1))
    left, right = tmp_path/"left.json", tmp_path/"right.json"
    left.write_text(json.dumps(report), encoding="utf-8")
    report["base_score"]["observed"] = 2.9999
    right.write_text(json.dumps(report), encoding="utf-8")
    readiness_main([str(left), "--compare", str(right), "--explain-deductions"])
    output = json.loads(capsys.readouterr().out)
    trace = output["readiness"]["deduction_trace"]
    assert trace["floor_state"] == "CLIPPED" and trace["difference_before_floor"] == -1
    assert trace["modules"][0]["no_questions"] == ["p.q"]
    assert output["comparison_readiness"]["deduction_trace"]["floor_state"] == "ZERO_WITHIN_ROUNDING"
    report["base_score"]["observed"] = report["final_score"]["observed"] = None
    missing = decision_readiness(report, explain_deductions=True)["deduction_trace"]
    assert missing["floor_state"] == "UNOBSERVED" and missing["difference_before_floor"] is None
    report["penalty_deduction"]["observed"] = 4
    with pytest.raises(HBQError, match="deductions disagree"):
        decision_readiness(report, explain_deductions=True)


def test_threshold_rejects_contradictory_point_but_preserves_bounds_without_observation():
    report = {"bundle_id": "b", "artifact_id": "a", "status": "SCORED",
              "hard_gate_status": "VALID", "coverage": 1,
              "domains": [{"questions": [{"weight": 1, "verdict": "YES"}]}], "penalties": [],
              "final_score": {"observed": 10, "lower": 90, "upper": 90}}
    with pytest.raises(HBQError, match="outside"):
        decision_readiness(report, threshold=80)
    report.update(status="PROVISIONAL", coverage=0, final_score={"observed": None, "lower": 0, "upper": 100})
    report["domains"][0]["questions"][0]["verdict"] = "CANNOT_ASSESS"
    view = decision_readiness(report, threshold=80)
    assert view["threshold"]["relation"] == "UNRESOLVED"
    assert not view["fully_assessed_point_score"]


def test_decision_readiness_rejects_unrepresentable_and_overflowing_weights():
    report = {"bundle_id": "b", "artifact_id": "a", "status": "SCORED",
              "hard_gate_status": "VALID", "coverage": 1, "domains": [],
              "penalties": [], "final_score": {"observed": 50, "lower": 50, "upper": 50}}
    for weight in (10 ** 400, 1e308):
        report["domains"] = [{"questions": [{"weight": weight, "verdict": "YES"},
                                             {"weight": weight, "verdict": "YES"}]}]
        with pytest.raises(HBQError, match="finite"):
            decision_readiness(report)


def test_decision_readiness_rejects_structured_gate_and_verdict_values():
    report = {"bundle_id": "b", "artifact_id": "a", "status": "SCORED",
              "hard_gate_status": "VALID", "coverage": 1, "domains": [],
              "penalties": [], "final_score": {"observed": 50, "lower": 50, "upper": 50}}
    for invalid in ({}, []):
        report["hard_gate_status"] = invalid
        with pytest.raises(HBQError, match="hard_gate_status"):
            decision_readiness(report)
        report["hard_gate_status"] = "VALID"
        report["domains"] = [{"questions": [{"weight": 1, "verdict": invalid}]}]
        with pytest.raises(HBQError, match="verdict"):
            decision_readiness(report)
        report["domains"] = []


def test_saved_scorer_readiness_is_distinct_from_gate_and_preserves_report(tmp_path, capsys):
    root = book_root()
    modules = load_modules(root / "registry/all_modules.json")
    bundle = resolve_bundle(load_bundles(root / "bundles/all_bundles.json"), "prose.scene")
    rows = compiled_questions(compile_bundle(modules, bundle))
    for sparse, expected in ((True, "PROVISIONAL"), (False, "SCORED")):
        domain_count = 0
        verdicts = []
        for row in rows:
            role = row["role"]
            verdict = "NO" if role == "penalty" else "YES"
            if role == "domain":
                domain_count += 1
                if sparse and domain_count > 1:
                    verdict = "CANNOT_ASSESS"
            verdicts.append({"question_id": row["question"]["id"], "verdict": verdict,
                             "note": "Synthetic", "confidence": 1.0, "evidence": []})
        score = score_bundle(modules, bundle, verdicts, artifact_id="synthetic")
        assert score["hard_gate_status"] == "VALID" and score["status"] == expected
        report = _report(with_hierarchy=False)
        report["artifact"]["artifact_id"] = "synthetic"
        report["route"]["global_bundle_id"] = bundle["bundle_id"]
        report["global_result"] = normalize_score_result(score, scope_id="work", label="Whole work")
        directory = tmp_path / expected
        source = directory / ".private/evaluations/global/score.json"
        source.parent.mkdir(parents=True)
        report_path = directory / "report.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        source.write_text(json.dumps(score), encoding="utf-8")
        before = report_path.read_bytes(), source.read_bytes()
        assert main(["workflow-readiness", str(directory)]) == 0
        view = json.loads(capsys.readouterr().out)
        assert view["scopes"][0]["control_state"] == "VALID"
        assert view["scopes"][0]["scorer_status"] == expected
        assert view["scopes"][1]["reason"] == "source_score_missing"
        assert (report_path.read_bytes(), source.read_bytes()) == before
        source.write_text(json.dumps(dict(score, hard_gates=[{"verdict": "NO"}])), encoding="utf-8")
        with pytest.raises(HBQError, match="hard_gate_status"):
            workflow_scorer_readiness(directory)
        source.write_bytes(before[1])
        if not sparse:
            assert main(["workflow-readiness", str(directory), "--input-policy", "unique_keys_finite_v1"]) == 0
            strict_view = json.loads(capsys.readouterr().out)
            assert strict_view.pop("input_policy") == "unique_keys_finite_v1"
            assert strict_view == view
            ambiguous = before[1].replace(b'"status": "SCORED"', b'"status": "INELIGIBLE", "status": "SCORED"')
            assert ambiguous != before[1]
            source.write_bytes(ambiguous)
            assert workflow_scorer_readiness(directory)["scopes"][0]["scorer_status"] == "SCORED"
            with pytest.raises(HBQError, match="duplicate mapping key"):
                workflow_scorer_readiness(directory, input_policy="unique_keys_finite_v1")
            source.write_bytes(before[1])
            ambiguous_report = before[0].replace(b'"report_version": 1', b'"report_version": 0, "report_version": 1')
            assert ambiguous_report != before[0]
            report_path.write_bytes(ambiguous_report)
            with pytest.raises(HBQError, match="duplicate mapping key"):
                workflow_scorer_readiness(directory, input_policy="unique_keys_finite_v1")
            report_path.write_bytes(before[0])
            source.write_bytes(before[1][:-1] + b', "nonfinite": NaN}')
            with pytest.raises(HBQError, match="non-finite"):
                workflow_scorer_readiness(directory, input_policy="unique_keys_finite_v1")
            source.write_bytes(before[1])
            with pytest.raises(HBQError, match="Unsupported saved readiness input policy"):
                workflow_scorer_readiness(directory, input_policy="unknown")
        report["global_result"].pop("weight_profile", None)
        report["global_result"].pop("confidence_diagnostics", None)
        report_path.write_text(json.dumps(report), encoding="utf-8")
        assert workflow_scorer_readiness(directory)["scopes"][0]["scorer_status"] == expected
        report_path.write_bytes(before[0])
        spoofed = deepcopy(score)
        spoofed.update(deepcopy(json.loads(before[0])["global_result"]))
        spoofed["final_score"] = {"observed": 1, "lower": 1, "upper": 1}
        source.write_text(json.dumps(spoofed), encoding="utf-8")
        with pytest.raises(HBQError, match="differs from workflow report"):
            workflow_scorer_readiness(directory)
        del score["status"]
        source.write_text(json.dumps(score), encoding="utf-8")
        assert workflow_scorer_readiness(directory)["scopes"][0]["reason"] == "scorer_status_missing"
        score["status"] = "INELIGIBLE"
        source.write_text(json.dumps(score), encoding="utf-8")
        with pytest.raises(HBQError, match="conflicts"):
            workflow_scorer_readiness(directory)
        score["status"] = {"unexpected": True}
        source.write_text(json.dumps(score), encoding="utf-8")
        with pytest.raises(HBQError, match="conflicts"):
            workflow_scorer_readiness(directory)
        score["status"] = expected
        score["artifact_id"] = "different"
        source.write_text(json.dumps(score), encoding="utf-8")
        with pytest.raises(HBQError, match="identity differs"):
            workflow_scorer_readiness(directory)
        score["artifact_id"] = "synthetic"
        score["coverage"] = 0.5
        source.write_text(json.dumps(score), encoding="utf-8")
        with pytest.raises(HBQError, match="differs from workflow report"):
            workflow_scorer_readiness(directory)
        source.write_text("{invalid", encoding="utf-8")
        with pytest.raises(HBQError, match="Invalid saved JSON"):
            workflow_scorer_readiness(directory)
