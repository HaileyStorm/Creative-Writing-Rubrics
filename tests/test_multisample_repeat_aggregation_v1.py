"""Invented-only behavioral acceptance of retrospective subset arithmetic."""
from fractions import Fraction
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "evaluation-results/hbq-multisample-repeat-aggregation-v1/analyze.py"
spec = importlib.util.spec_from_file_location("repeat_aggregation_under_test", PATH)
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


def invented_panel():
    cohorts = {"original_rubric_v1_0_0": list(range(6)), "v8_rubric_v1_2_1": list(range(6, 11))}
    ranges = {analysis.BASELINE: (0, 100), "compact_analytic": (1, 5), "holistic_anchored": (1, 7),
              "cambridge_igcse_0500_p2_mj_2024": (0, 40), "naplan_narrative_2022": (0, 47),
              "oregon_narrative_2017": (6, 36)}
    human, panel = {}, {arm: {} for arm in ranges}
    for items in cohorts.values():
        for ordinal, item in enumerate(items):
            fraction = Fraction(ordinal, len(items) - 1)
            human[item] = 1 + 4 * fraction
            for arm, (low, high) in ranges.items():
                ascending = low + (high - low) * fraction
                descending = high - (high - low) * fraction
                middle = Fraction(low + high, 2)
                values = [ascending] * 5
                if arm == analysis.BASELINE:
                    values = [ascending, middle, descending, ascending, descending]
                elif arm == "compact_analytic":
                    values = [descending, ascending, middle, ascending, descending]
                elif arm == "holistic_anchored":
                    values = [middle] * 5
                panel[arm][item] = values
    return panel, cohorts, human


def test_common_subsets_paired_definedness_and_undefined_correlations():
    reader, _profile, _tracked = analysis.load_reader()
    panel, cohorts, human = invented_panel()
    rows, contrasts = analysis.calculate(panel, cohorts, human, reader.direction_table)
    assert len(rows) == 60 and len(contrasts) == 50
    for row in rows:
        assert row["subsets"] == {1: 5, 2: 10, 3: 10, 4: 5, 5: 1}[row["k"]]
        assert row["spearman"]["defined"] + row["spearman"]["undefined"] == row["subsets"]
        if row["arm"] == "holistic_anchored":
            assert row["spearman"]["mean"] is None and row["spearman"]["defined"] == 0
            assert row["correct_rate_on_strict_human_pairs"]["mean"] == 0
    for row in contrasts:
        if row["arm"] == "compact_analytic" and row["k"] == 1:
            values = row["spearman_difference_arm_minus_hbq"]
            # The three common defined positions give [-2,0,0]. Separately
            # filtering each arm then subtracting its mean would wrongly give0.
            assert values["defined"] == 3 and values["undefined"] == 2
            assert values["mean"] == pytest.approx(-2 / 3)
    assert analysis.rho([Fraction(1), Fraction(1)], [Fraction(1), Fraction(2)]) is None
    assert analysis.rank([Fraction(2), Fraction(2), Fraction(3)]) == [Fraction(3, 2), Fraction(3, 2), Fraction(3)]
    cohorts["v8_rubric_v1_2_1"][0] = 0
    with pytest.raises(ValueError, match="overlap"):
        analysis.calculate(panel, cohorts, human, reader.direction_table)


def test_CLI_uses_selective_reader_rechecks_bytes_and_never_overwrites(tmp_path, monkeypatch):
    reader, profile, tracked_reader = analysis.load_reader()
    panel, cohorts, human = invented_panel()
    source = tmp_path / "source"; source.mkdir()
    frozen = tmp_path / "frozen" / "contract.json"; frozen.parent.mkdir(); frozen.write_bytes(b"invented frozen marker")
    tracked_path = source / "invented.txt"; tracked_path.write_bytes(b"invented retained marker")
    original = tracked_path.read_bytes()
    calls = []
    def selective(source_path, frozen_path, received_profile):
        calls.append((source_path, frozen_path))
        assert received_profile == profile
        return panel, {}, cohorts, human, {tracked_path: original}
    monkeypatch.setattr(reader, "load_inputs", selective)
    monkeypatch.setattr(analysis, "load_reader", lambda: (reader, profile, tracked_reader))
    # The staged-only runner supplies the real public-reader repository root.
    monkeypatch.setattr(analysis, "REPO", Path(reader.__file__).resolve().parents[2])
    output = tmp_path / "output"
    argv = ["--source-root", str(source), "--frozen-contract", str(frozen), "--output-root", str(output)]
    assert analysis.main(argv) == 0
    assert calls == [(source.resolve(), frozen.resolve())]
    result = json.loads((output / "report.json").read_bytes())
    assert len(result["rows"]) == 60 and len(result["paired_vs_hbq"]) == 50
    assert "per_item" not in result and result["provider_calls_made"] == 0
    with pytest.raises(ValueError, match="Fresh output"):
        analysis.main(argv)
    tracked_path.write_bytes(b"changed after supplied snapshot")
    argv[-1] = str(tmp_path / "changed-output")
    with pytest.raises(ValueError, match="Source changed"):
        analysis.main(argv)
    assert not (tmp_path / "changed-output").exists()


def test_reader_pin_rejects_changed_code_before_execution(tmp_path):
    helper = tmp_path / analysis.READER
    helper.parent.mkdir(parents=True)
    helper.write_bytes(b"raise AssertionError('must never execute')")
    (tmp_path / analysis.PROFILE).write_bytes(b"{}")
    with pytest.raises(ValueError, match="reader/profile changed"):
        analysis.load_reader(tmp_path)
