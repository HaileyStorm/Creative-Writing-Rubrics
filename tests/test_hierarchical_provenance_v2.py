"""Invented component intervals only; no studies, prompts or provider calls."""
from copy import deepcopy

import pytest

from hbqrs import longform
from hbqrs.core import HBQError
from hbqrs.hierarchical_provenance_v2 import POLICY, validate_hierarchical_score_provenance_v2 as validate


def example(reducer):
    units = [f"unit-{i:04d}-{i:012x}" for i in range(1, 6)]
    local = [{"scope_id": unit, "score": {"observed": score, "lower": score, "upper": score}}
             for unit, score in zip(units, (20, 20, 60, 100, 100))]
    global_result = {"scope_id": "work", "score": {"observed": 80, "lower": 70, "upper": 90}}
    profile = {"profile_version": 1, "profile_id": "invented.mixed", "global_weight": 1,
               "local_weight": 3, "local_reducer": reducer, "unfinished_unit_ids": [units[0]],
               "unfinished_unit_weight": 2, "prologue_epilogue_weight": .5}
    headings = {units[0]: "Prologue", units[1]: "Prologue continuation"}
    inputs = dict(profile=profile, global_result=global_result, local_results=local, unit_headings=headings)
    hierarchy = longform.compute_hierarchical_score(**inputs)
    return hierarchy, inputs


def test_all_reducers_reconstruct_mixed_components_and_preserve_inputs():
    for reducer in ("weighted_mean", "weakest_unit", "trim_one_per_tail"):
        hierarchy, inputs = example(reducer)
        before = deepcopy((hierarchy, inputs))
        receipt = validate(hierarchy, **inputs)
        assert receipt["policy"] == POLICY and receipt["status"] == "SUPPLIED_INPUT_SELF_CONSISTENCY_VALIDATED"
        assert receipt["source_inputs_authenticated"] is False
        assert receipt["historical_artifacts_or_defaults_modified"] is False
        assert (hierarchy, inputs) == before
        assignments = hierarchy["local_component"]["unit_weight_assignments"]
        assert assignments[0]["weight_class"] == "unfinished"
        if reducer == "weakest_unit":
            assert hierarchy["local_component"]["selected_weakest_unit_id"] == inputs["local_results"][0]["scope_id"]
            assert 0 < assignments[0]["effective_weight"] < 1  # producer metadata is not one-hot
        if reducer == "trim_one_per_tail":
            assert [row["source_index"] for row in hierarchy["local_component"]["trimmed_tail"]["excluded_units"]] == [0, 4]


def test_local_global_top_weight_and_metadata_tampering_rejected_for_all_reducers():
    for reducer in ("weighted_mean", "weakest_unit", "trim_one_per_tail"):
        hierarchy, inputs = example(reducer)
        for field in ("local", "top", "global", "top_weight", "assignment", "extra", "boolean"):
            changed = deepcopy(hierarchy)
            if field == "local": changed["local_component"]["score"] = dict.fromkeys(("observed", "lower", "upper"), 99.0)
            elif field == "top": changed["score"] = dict.fromkeys(("observed", "lower", "upper"), 99.0)
            elif field == "global": changed["global_component"]["score"] = dict.fromkeys(("observed", "lower", "upper"), 99.0)
            elif field == "top_weight": changed["global_component"]["effective_weight"] = .9
            elif field == "assignment": changed["local_component"]["unit_weight_assignments"][1]["effective_weight"] = .9
            elif field == "extra": changed["unrecognized"] = "invented"
            else: changed["global_component"]["requested_weight"] = True
            with pytest.raises(HBQError, match="reconstruction"):
                validate(changed, **inputs)
        changed_sources = deepcopy(inputs)
        changed_sources["global_result"]["score"] = dict.fromkeys(("observed", "lower", "upper"), 85.0)
        with pytest.raises(HBQError, match="reconstruction"):
            validate(hierarchy, **changed_sources)


def test_disabled_local_and_zero_modifier_null_intervals_remain_supported():
    u1, u2 = "unit-0001-000000000001", "unit-0002-000000000002"
    global_only = dict(profile={"profile_version": 1, "profile_id": "invented.global", "global_weight": 1,
                                "local_weight": 0, "local_reducer": "weighted_mean"},
                       global_result={"score": {"observed": 80, "lower": 70, "upper": 90}},
                       local_results=[{"scope_id": u1, "score": None}, {"scope_id": u2, "score": None}])
    hierarchy = longform.compute_hierarchical_score(**global_only)
    assert hierarchy["local_component"]["score"] is None
    validate(hierarchy, **global_only)
    zero_unit = dict(profile={"profile_version": 1, "profile_id": "invented.zero", "global_weight": 0,
                              "local_weight": 1, "local_reducer": "weighted_mean", "unfinished_unit_ids": [u1],
                              "unfinished_unit_weight": 0}, global_result=None,
                    local_results=[{"scope_id": u1, "score": None},
                                   {"scope_id": u2, "score": {"observed": 60, "lower": 50, "upper": 70}}])
    hierarchy = longform.compute_hierarchical_score(**zero_unit)
    assert hierarchy["score"]["observed"] == 60
    validate(hierarchy, **zero_unit)


def test_malformed_sources_and_unsupported_zero_local_reducers_fail_closed():
    hierarchy, inputs = example("weighted_mean")
    for bad in (True, float("nan"), 10**309, "80"):
        changed = deepcopy(inputs)
        changed["global_result"]["score"]["observed"] = bad
        with pytest.raises(HBQError): validate(hierarchy, **changed)
    changed = deepcopy(inputs); changed["local_results"][1]["scope_id"] = changed["local_results"][0]["scope_id"]
    with pytest.raises(HBQError): validate(hierarchy, **changed)
    for reducer in ("weakest_unit", "trim_one_per_tail"):
        changed = deepcopy(inputs); changed["profile"].update(local_reducer=reducer, local_weight=0)
        with pytest.raises(HBQError): validate(hierarchy, **changed)
