"""Behavioral checks for the experimental comprehensibility warning."""
import io
import json
from contextlib import redirect_stderr, redirect_stdout

from hbqrs import experimental_comprehensibility as ec
from hbqrs.scoring_v2 import IMPORT_ADMISSION_POLICIES


def _score_report(admission=None):
    questions = [
        {"question_id": question_id, "verdict": "YES", "confidence": 1.0, "weight": 1.0}
        for question_id in sorted(ec.QUESTION_IDS)
    ]
    report = {
        "status": "SCORED",
        "hard_gate_status": "VALID",
        "domains": [{"questions": questions}],
    }
    if admission is not None:
        report["import_admission"] = admission
    return report


def _run_cli(monkeypatch, tmp_path, report):
    path = tmp_path / "score.json"
    path.write_text(json.dumps(report), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["experimental_comprehensibility", str(path)])
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        ec.main()
    return json.loads(stdout.getvalue()), stderr.getvalue()


def test_strict_admission_versions_suppress_defaulted_confidence_warning(monkeypatch, tmp_path):
    for policy in IMPORT_ADMISSION_POLICIES[1:]:
        result, warning = _run_cli(
            monkeypatch, tmp_path,
            _score_report({"policy": policy, "validation_scope": "version-specific"}),
        )
        assert result["policy"] == ec.POLICY
        assert warning == ""


def test_historical_or_missing_admission_warns(monkeypatch, tmp_path):
    for admission in (None, {"policy": "historical_permissive_v1"}):
        _result, warning = _run_cli(monkeypatch, tmp_path, _score_report(admission))
        assert "does not record strict verdict admission" in warning
