"""Registry admission uses the compiler's selected arithmetic unchanged."""
from copy import deepcopy

import pytest

from hbqrs.core import HBQError, compile_bundle, validate_registry


def registry(*, leaf_weight=1.0, component_weight=1.0, group_weight=1.0,
             questions=1, penalty=False):
    leaves = [
        {"type": "question", "id": f"q{i}", "criterion_key": f"c{i}",
         "question_type": "scored", "text": "Does this hold?",
         "pass_answer": "YES", "weight": leaf_weight}
        for i in range(questions)
    ]
    module = {"module_id": "invented", "tree": [
        {"type": "group", "id": "g", "weight": group_weight, "children": leaves}
    ]}
    bundle = {"bundle_id": "invented", "domains": [
        {"domain_id": "d", "points": 100,
         "components": [{"module_id": "invented", "weight": component_weight}]}
    ], "coverage_policy": {"minimum_weighted_coverage": 0.5}}
    if penalty:
        penalty_module = deepcopy(module)
        penalty_module["module_id"] = "penalty"
        for leaf in penalty_module["tree"][0]["children"]:
            leaf.update(id="p" + leaf["id"], criterion_key="p" + leaf["criterion_key"])
        module["tree"][0]["children"] = [{**leaves[0], "weight": 1.0}]
        bundle["penalty_modules"] = [{"module_id": "penalty", "cap_points": 10}]
        return [module, penalty_module], bundle
    return [module], bundle


def test_validation_rejects_selected_product_and_aggregate_failures():
    cases = [
        (dict(leaf_weight=1e308, component_weight=2.0), "effective weight"),
        (dict(leaf_weight=1e-200, component_weight=1e-200), "effective weight"),
        (dict(leaf_weight=1e200, group_weight=1e200), "effective weight"),
        (dict(leaf_weight=1e308, questions=2), "total domain weight"),
        (dict(leaf_weight=1e308, questions=2, penalty=True), "total penalty weight"),
    ]
    for arguments, message in cases:
        modules, bundle = registry(**arguments)
        before = deepcopy((modules, bundle))
        with pytest.raises(HBQError, match=message):
            compile_bundle(modules, bundle)
        assert any(message in error for error in validate_registry(modules, [bundle]))
        assert (modules, bundle) == before


def test_validation_preserves_selection_and_representable_weights():
    modules, bundle = registry(leaf_weight=1e308, component_weight=2.0)
    modules[0]["tree"][0]["children"].append({
        **modules[0]["tree"][0]["children"][0],
        "id": "selected", "criterion_key": "selected", "weight": 3.0,
    })
    bundle["domains"][0]["components"][0]["include_question_ids"] = ["selected"]
    assert validate_registry(modules, [bundle]) == []
    assert compile_bundle(modules, bundle)["domain_questions"][0]["effective_weight"] == 6.0
    # Positive representable subnormal products remain accepted by compilation.
    modules, bundle = registry(leaf_weight=1e-160, component_weight=1e-160)
    assert validate_registry(modules, [bundle]) == []
    assert compile_bundle(modules, bundle)["domain_questions"][0]["effective_weight"] > 0


def test_normal_registry_still_validates_without_mutation(modules, bundles):
    before = deepcopy((modules, bundles))
    assert validate_registry(modules, bundles) == []
    assert (modules, bundles) == before


def test_schema_less_validation_reports_null_optional_module_list():
    modules, bundle = registry()
    bundle["module_ids"] = None
    assert validate_registry(modules, [bundle]) == [
        "Bundle invented module_ids must be a list"
    ]
    # The validator handles malformed registry structure; direct compilation's
    # historical behavior is unchanged by the admission check.
    with pytest.raises(TypeError):
        compile_bundle(modules, bundle)
