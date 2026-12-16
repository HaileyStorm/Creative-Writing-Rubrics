#!/usr/bin/env python3
"""Validate, compile, and score HBQ-RS creative-rubric bundles.

All scoring leaves are positive propositions: YES is a pass, NO is a failure,
NOT_APPLICABLE removes a leaf, and CANNOT_ASSESS preserves uncertainty.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any, Iterable, Mapping, MutableMapping, Sequence

import yaml

VERDICTS = {"YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS"}
SCORED_TYPES = {"scored", "subjective_threshold"}
QUESTION_TYPES = {"hard_gate", "scored", "subjective_threshold", "diagnostic"}


@dataclass(frozen=True)
class SelectedLeaf:
    """One selected question with its effective bundle-scoring metadata.

    Attributes:
        module_id: Owning rubric module.
        domain_id: Scored domain, penalty identifier, or supplemental role.
        question: Original question record.
        component_weight: Bundle component multiplier.
        group_weight: Product of ancestor-group weights.
        effective_weight: Leaf × component × ancestor weights.
        group_ids: Ordered ancestor group IDs.
        role: ``domain``, ``hard_gate``, ``penalty``, or ``supplemental``.
        cap_points: Penalty cap when role is ``penalty``.
    """

    module_id: str
    domain_id: str | None
    question: dict[str, Any]
    component_weight: float
    group_weight: float
    effective_weight: float
    group_ids: tuple[str, ...]
    role: str
    cap_points: float | None = None


class HBQError(ValueError):
    """Raised when a registry, bundle, or verdict set is invalid."""


def task_contract_version(contract: Mapping[str, Any]) -> int:
    """Select explicit task semantics, retaining omitted-version legacy callers.

    Strict schema entry points still require ``contract_version``. Numeric
    JSON representations 1/1.0 and 2/2.0 denote the same version; Booleans and
    unknown versions are rejected by strict schema-selection entry points.
    """

    if not isinstance(contract, Mapping):
        raise HBQError("Task contract must be an object")
    version = contract.get("contract_version", 1)
    if type(version) not in (int, float) or version not in (1, 2):
        raise HBQError("Unsupported task contract version; expected 1 or 2")
    return int(version)


def task_contract_schema_name(contract: Mapping[str, Any]) -> str:
    """Choose the strict schema for the selected task semantics."""

    return "hbq_task_contract.v2.schema.json" if task_contract_version(contract) == 2 else "hbq_task_contract.schema.json"


def route_selection_schema_name(contract: Mapping[str, Any]) -> str:
    """Choose a route schema from its nested task contract's semantics."""

    return "hbq_route_selection.v2.schema.json" if task_contract_version(contract) == 2 else "hbq_route_selection.schema.json"


def _read_jsonl(path: Path) -> list[Any]:
    """Read a JSON Lines file, ignoring blank lines."""

    values: list[Any] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            values.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise HBQError(f"Invalid JSONL in {path} at line {line_number}: {exc}") from exc
    return values


def load_data(path: str | Path) -> Any:
    """Load JSON, JSONL, YAML, or YML from ``path``."""

    source = Path(path)
    if not source.exists():
        raise HBQError(f"File does not exist: {source}")
    suffix = source.suffix.lower()
    if suffix == ".jsonl":
        return _read_jsonl(source)
    if suffix == ".json":
        return json.loads(source.read_text(encoding="utf-8"))
    if suffix in {".yaml", ".yml"}:
        return yaml.safe_load(source.read_text(encoding="utf-8"))
    raise HBQError(f"Unsupported file type for {source}; expected JSON, JSONL, YAML, or YML")


def _write_stream_utf8(stream: Any, text: str) -> None:
    """Write redirected output as UTF-8 while respecting terminal streams."""
    buffer = getattr(stream, "buffer", None)
    if buffer is not None and not stream.isatty():
        stream.flush()
        buffer.write(text.encode("utf-8"))
    else:
        stream.write(text)


def _write_stdout_utf8(text: str) -> None:
    _write_stream_utf8(sys.stdout, text)


def write_data(path: str | Path | None, value: Any, *, fmt: str | None = None) -> None:
    """Write a value as JSON or YAML, or print it when no path is supplied."""

    target = Path(path) if path else None
    selected = (fmt or (target.suffix.lstrip(".") if target else "json")).lower()
    if selected in {"yaml", "yml"}:
        text = yaml.safe_dump(value, sort_keys=False, allow_unicode=True, width=110)
    elif selected == "json":
        text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    else:
        raise HBQError(f"Unsupported output format: {selected}")
    if target:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    else:
        _write_stdout_utf8(text)


def _ensure_list(value: Any, label: str) -> list[dict[str, Any]]:
    """Normalize a loaded registry or bundle collection to a list of objects."""

    if isinstance(value, dict):
        if label == "modules" and "modules" in value:
            value = value["modules"]
        elif label == "bundles" and "bundles" in value:
            value = value["bundles"]
        else:
            value = [value]
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise HBQError(f"Expected {label} to be an object or list of objects")
    return value


def load_modules(path: str | Path) -> list[dict[str, Any]]:
    """Load one or more HBQ-RS module records."""

    return _ensure_list(load_data(path), "modules")


def load_bundles(path: str | Path) -> list[dict[str, Any]]:
    """Load one or more HBQ-RS bundle records."""

    return _ensure_list(load_data(path), "bundles")


def _scoring_number(value: Any, *, label: str, allow_zero: bool = False) -> float:
    """Reject weights and point values that cannot produce meaningful scores."""

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise HBQError(f"{label} must be a finite number") from exc
    if not math.isfinite(number) or number < 0 or (not allow_zero and number == 0):
        qualifier = "nonnegative" if allow_zero else "positive"
        raise HBQError(f"{label} must be a finite {qualifier} number")
    return number


def _validate_coverage_policy(bundle: Mapping[str, Any]) -> None:
    """Reject policies that can label insufficient evidence as scored."""

    policy = bundle.get("coverage_policy")
    if not isinstance(policy, Mapping):
        raise HBQError("Coverage policy must be an object")
    if "minimum_weighted_coverage" not in policy:
        raise HBQError("Coverage policy must specify minimum weighted coverage")
    threshold = policy["minimum_weighted_coverage"]
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise HBQError("Minimum weighted coverage must be a finite number between 0 and 1")
    try:
        valid = math.isfinite(threshold) and 0 <= threshold <= 1
    except OverflowError:
        valid = False
    if not valid:
        raise HBQError("Minimum weighted coverage must be a finite number between 0 and 1")
    if policy.get("below_threshold_status", "PROVISIONAL") != "PROVISIONAL":
        raise HBQError("Below-threshold status must be PROVISIONAL")


def _reject_nonfinite_report(value: Any, *, path: str = "score report") -> None:
    """Do not return a report containing an overflow or non-finite value."""

    if isinstance(value, float) and not math.isfinite(value):
        raise HBQError(f"{path} contains a non-finite number")
    if isinstance(value, Mapping):
        for key, child in value.items():
            _reject_nonfinite_report(child, path=f"{path}/{key}")
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _reject_nonfinite_report(child, path=f"{path}/{index}")


def _underflowed_product(left: float, right: float) -> bool:
    return left != 0 and right != 0 and abs(left * right) < sys.float_info.min


def _weighted_share(scale: float, numerator: float, denominator: float) -> float:
    """Preserve ordinary arithmetic while avoiding extreme intermediate products."""

    product = scale * numerator
    if not math.isfinite(product) or _underflowed_product(scale, numerator):
        return scale * (numerator / denominator)
    return product / denominator


def _report_weight(value: float) -> float:
    """Keep the ordinary six-place display without erasing positive weights."""

    rounded = round(value, 6)
    return value if value != 0 and rounded == 0 else rounded


def _report_nonzero_points(value: float) -> float:
    """Keep four-place score display without erasing positive point values."""

    rounded = round(value, 4)
    return value if value != 0 and rounded == 0 else rounded


def walk_tree(
    nodes: Sequence[dict[str, Any]],
    *,
    group_ids: tuple[str, ...] = (),
    group_weight: float = 1.0,
) -> Iterable[tuple[dict[str, Any], tuple[str, ...], float]]:
    """Yield each question, ancestor IDs, and product of ancestor weights."""

    for node in nodes:
        node_type = node.get("type")
        if node_type == "question":
            yield node, group_ids, group_weight
        elif node_type == "group":
            weight = _scoring_number(node.get("weight", 1.0), label=f"Group {node.get('id')} weight")
            effective_group_weight = _scoring_number(
                group_weight * weight, label=f"Group {node.get('id')} effective weight"
            )
            yield from walk_tree(
                node.get("children", []),
                group_ids=(*group_ids, str(node.get("id", ""))),
                group_weight=effective_group_weight,
            )
        else:
            raise HBQError(f"Unknown rubric-tree node type: {node_type!r}")


def select_leaves(module_record: dict[str, Any], component: Mapping[str, Any]) -> list[tuple[dict[str, Any], tuple[str, ...], float]]:
    """Select leaves from a module according to a bundle component's selectors."""

    exact = set(component.get("include_question_ids", []) or [])
    groups = set(component.get("include_group_ids", []) or [])
    selected: list[tuple[dict[str, Any], tuple[str, ...], float]] = []
    for leaf, ancestors, group_weight in walk_tree(module_record.get("tree", [])):
        if exact and leaf.get("id") not in exact:
            continue
        if groups and not groups.intersection(ancestors):
            continue
        selected.append((leaf, ancestors, group_weight))
    return selected


def index_modules(modules: Sequence[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Create a unique module-ID index."""

    result: dict[str, dict[str, Any]] = {}
    for record in modules:
        module_id = record.get("module_id")
        if not isinstance(module_id, str) or not module_id:
            raise HBQError("Every module needs a non-empty module_id")
        if module_id in result:
            raise HBQError(f"Duplicate module_id: {module_id}")
        result[module_id] = record
    return result


def index_bundles(bundles: Sequence[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Create a unique bundle-ID index."""

    result: dict[str, dict[str, Any]] = {}
    for record in bundles:
        bundle_id = record.get("bundle_id")
        if not isinstance(bundle_id, str) or not bundle_id:
            raise HBQError("Every bundle needs a non-empty bundle_id")
        if bundle_id in result:
            raise HBQError(f"Duplicate bundle_id: {bundle_id}")
        result[bundle_id] = record
    return result


def validate_registry(
    modules: Sequence[dict[str, Any]],
    bundles: Sequence[dict[str, Any]],
    *,
    module_schema: Mapping[str, Any] | None = None,
    bundle_schema: Mapping[str, Any] | None = None,
) -> list[str]:
    """Return structural, ownership, selector, and optional schema errors."""

    errors: list[str] = []
    try:
        module_by_id = index_modules(modules)
    except HBQError as exc:
        errors.append(str(exc))
        module_by_id = {m.get("module_id", f"invalid:{i}"): m for i, m in enumerate(modules)}
    try:
        index_bundles(bundles)
    except HBQError as exc:
        errors.append(str(exc))

    question_ids: set[str] = set()
    criterion_owners: dict[str, tuple[str, str]] = {}
    for module_id, record in module_by_id.items():
        try:
            leaves = list(walk_tree(record.get("tree", [])))
        except HBQError as exc:
            errors.append(f"{module_id}: {exc}")
            continue
        if not leaves:
            errors.append(f"Module {module_id} contains no questions")
        for leaf, _, _ in leaves:
            qid = leaf.get("id")
            if not isinstance(qid, str) or not qid:
                errors.append(f"Module {module_id} has a question without an ID")
                continue
            if qid in question_ids:
                errors.append(f"Duplicate question ID: {qid}")
            question_ids.add(qid)
            if leaf.get("pass_answer") != "YES":
                errors.append(f"Question {qid} is not positive-oriented")
            if not str(leaf.get("text", "")).rstrip().endswith("?"):
                errors.append(f"Question {qid} is not phrased as a question")
            if leaf.get("question_type") not in QUESTION_TYPES:
                errors.append(f"Question {qid} has invalid question_type {leaf.get('question_type')!r}")
            try:
                _scoring_number(leaf.get("weight", 0), label=f"Question {qid} weight")
            except HBQError as exc:
                errors.append(str(exc))
            key = leaf.get("criterion_key")
            if not isinstance(key, str) or not key:
                errors.append(f"Question {qid} lacks criterion_key")
            elif key in criterion_owners and criterion_owners[key] != (module_id, qid):
                errors.append(
                    f"Criterion {key} has multiple owners: {criterion_owners[key]} and {(module_id, qid)}"
                )
            else:
                criterion_owners[key] = (module_id, qid)

    for bundle in bundles:
        bundle_id = bundle.get("bundle_id", "<missing>")
        if "module_ids" in bundle and not isinstance(bundle["module_ids"], list):
            errors.append(f"Bundle {bundle_id} module_ids must be a list")
        try:
            _validate_coverage_policy(bundle)
        except HBQError as exc:
            errors.append(f"Bundle {bundle_id}: {exc}")
        domains = bundle.get("domains", [])
        domain_ids = {str(domain.get("domain_id")) for domain in domains}
        if len(domain_ids) != len(domains):
            errors.append(f"Bundle {bundle_id} has duplicate domain IDs")
        task_contract_domain_id = str(bundle.get("task_contract_domain_id", "task"))
        if "task_contract_domain_id" in bundle and task_contract_domain_id not in domain_ids:
            errors.append(
                f"Bundle {bundle_id} task_contract_domain_id {task_contract_domain_id!r} is not a domain"
            )
        try:
            total = sum(
                _scoring_number(
                    domain.get("points", 0),
                    label=f"Bundle {bundle_id} domain {domain.get('domain_id')} points",
                    allow_zero=True,
                )
                for domain in domains
            )
            if not math.isclose(total, 100.0, abs_tol=1e-8):
                errors.append(f"Bundle {bundle_id} domain points sum to {total}, not 100")
        except HBQError as exc:
            errors.append(str(exc))
        scored_question_owners: dict[str, str] = {}
        for domain in domains:
            domain_id = domain.get("domain_id", "<missing>")
            selected_count = 0
            for component in domain.get("components", []):
                module_id = component.get("module_id")
                try:
                    _scoring_number(
                        component.get("weight", 1.0), label=f"Bundle {bundle_id} component {module_id} weight"
                    )
                except HBQError as exc:
                    errors.append(str(exc))
                if module_id not in module_by_id:
                    errors.append(f"Bundle {bundle_id} references missing module {module_id}")
                    continue
                try:
                    leaves = select_leaves(module_by_id[module_id], component)
                except HBQError as exc:
                    errors.append(f"Bundle {bundle_id} component {module_id}: {exc}")
                    continue
                if not leaves:
                    errors.append(
                        f"Bundle {bundle_id} domain {domain_id} component {module_id} selects no questions"
                    )
                selected_count += len(leaves)
                for leaf, _, _ in leaves:
                    qid = leaf["id"]
                    if qid in scored_question_owners:
                        errors.append(
                            f"Bundle {bundle_id} double-scores {qid} in "
                            f"{scored_question_owners[qid]} and {domain_id}"
                        )
                    else:
                        scored_question_owners[qid] = str(domain_id)
            if selected_count == 0:
                errors.append(f"Bundle {bundle_id} domain {domain_id} has no selected questions")
        penalty_module_ids: set[str] = set()
        for penalty in bundle.get("penalty_modules", []):
            module_id = penalty.get("module_id")
            if module_id in penalty_module_ids:
                errors.append(f"Bundle {bundle_id} has duplicate penalty module {module_id}")
            penalty_module_ids.add(module_id)
            if module_id not in module_by_id:
                errors.append(f"Bundle {bundle_id} references missing penalty module {module_id}")
            try:
                _scoring_number(
                    penalty.get("cap_points", -1),
                    label=f"Bundle {bundle_id} penalty {module_id} cap", allow_zero=True,
                )
            except HBQError as exc:
                errors.append(str(exc))

    if module_schema is not None or bundle_schema is not None:
        try:
            import jsonschema
        except ImportError:
            errors.append("jsonschema is unavailable; schema validation was requested")
        else:
            if module_schema is not None:
                validator = jsonschema.Draft202012Validator(module_schema)
                for record in modules:
                    for err in validator.iter_errors(record):
                        location = "/".join(str(p) for p in err.absolute_path)
                        errors.append(f"Schema module {record.get('module_id')}/{location}: {err.message}")
            if bundle_schema is not None:
                validator = jsonschema.Draft202012Validator(bundle_schema)
                for record in bundles:
                    for err in validator.iter_errors(record):
                        location = "/".join(str(p) for p in err.absolute_path)
                        errors.append(f"Schema bundle {record.get('bundle_id')}/{location}: {err.message}")
    # Reuse compilation's selected-weight arithmetic and aggregate guards.  A
    # structurally valid registry must not validate successfully when its finite
    # factors underflow or overflow during the actual compilation arithmetic.
    if not errors:
        for bundle in bundles:
            try:
                compile_bundle(modules, bundle)
            except HBQError as exc:
                errors.append(str(exc))
    return errors


def compile_bundle(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    *,
    task_contract: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile a bundle to a flat, judge-ready question packet.

    Domain questions, hard gates, bounded penalty questions, and unscored overlay
    questions are separated.  The packet retains all original activation text,
    profile metadata, evidence requirements, and effective weights.
    """

    # Low-level compilation historically accepted arbitrary version fields.
    # Only explicit numeric v2 opts in; strict entry points validate separately.
    version = task_contract.get("contract_version") if task_contract is not None else None
    contract_version = 2 if type(version) in (int, float) and version == 2 else 1
    _validate_coverage_policy(bundle)
    module_by_id = index_modules(modules)
    bundle_id = str(bundle.get("bundle_id"))
    domain_questions: list[dict[str, Any]] = []
    hard_gates: dict[str, dict[str, Any]] = {}
    supplemental: dict[str, dict[str, Any]] = {}
    used_module_ids: set[str] = set()
    scored_qids: dict[str, str] = {}
    seen_domain_ids: set[str] = set()

    for domain in bundle.get("domains", []):
        domain_id = str(domain["domain_id"])
        if domain_id in seen_domain_ids:
            raise HBQError(f"Bundle {bundle_id} has duplicate domain IDs")
        seen_domain_ids.add(domain_id)
        domain_points = _scoring_number(
            domain.get("points", 0), label=f"Bundle {bundle_id} domain {domain_id} points", allow_zero=True
        )
        for component in domain.get("components", []):
            module_id = str(component["module_id"])
            if module_id not in module_by_id:
                raise HBQError(f"Bundle {bundle_id} references missing module {module_id}")
            used_module_ids.add(module_id)
            component_weight = _scoring_number(
                component.get("weight", 1.0), label=f"Bundle {bundle_id} component {module_id} weight"
            )
            leaves = select_leaves(module_by_id[module_id], component)
            if not leaves:
                raise HBQError(f"Component {module_id} in {bundle_id}/{domain_id} selects no questions")
            for leaf, ancestors, group_weight in leaves:
                qid = leaf["id"]
                qtype = leaf["question_type"]
                leaf_weight = _scoring_number(leaf["weight"], label=f"Question {qid} weight")
                effective_weight = _scoring_number(
                    leaf_weight * component_weight * group_weight, label=f"Question {qid} effective weight"
                )
                record = {
                    "module_id": module_id,
                    "domain_id": domain_id,
                    "domain_title": domain.get("title", domain_id),
                    "domain_points": domain_points,
                    "question": leaf,
                    "component_weight": component_weight,
                    "group_weight": group_weight,
                    "effective_weight": effective_weight,
                    "group_ids": list(ancestors),
                }
                if qtype == "hard_gate":
                    hard_gates.setdefault(qid, {**record, "role": "hard_gate"})
                elif qtype in SCORED_TYPES:
                    if qid in scored_qids:
                        raise HBQError(
                            f"Bundle {bundle_id} double-scores {qid} in {scored_qids[qid]} and {domain_id}"
                        )
                    scored_qids[qid] = domain_id
                    domain_questions.append({**record, "role": "domain"})
                else:
                    supplemental.setdefault(qid, {**record, "role": "supplemental"})

    _scoring_number(
        sum(
            _scoring_number(domain.get("points", 0), label=f"Bundle {bundle_id} domain points", allow_zero=True)
            for domain in bundle.get("domains", [])
        ),
        label=f"Bundle {bundle_id} total domain points", allow_zero=True,
    )

    penalty_groups: list[dict[str, Any]] = []
    penalty_module_ids: set[str] = set()
    for penalty in bundle.get("penalty_modules", []):
        module_id = str(penalty["module_id"])
        if module_id not in module_by_id:
            raise HBQError(f"Bundle {bundle_id} references missing penalty module {module_id}")
        if module_id in penalty_module_ids:
            raise HBQError(f"Bundle {bundle_id} has duplicate penalty module {module_id}")
        cap_points = _scoring_number(
            penalty["cap_points"], label=f"Bundle {bundle_id} penalty {module_id} cap", allow_zero=True
        )
        penalty_module_ids.add(module_id)
        used_module_ids.add(module_id)
        questions: list[dict[str, Any]] = []
        for leaf, ancestors, group_weight in walk_tree(module_by_id[module_id].get("tree", [])):
            if leaf.get("question_type") not in SCORED_TYPES:
                raise HBQError(
                    f"Penalty module {module_id} in {bundle_id} contains non-scored question {leaf.get('id')}"
                )
            leaf_weight = _scoring_number(leaf["weight"], label=f"Question {leaf['id']} weight")
            effective_weight = _scoring_number(
                leaf_weight * group_weight, label=f"Question {leaf['id']} effective weight"
            )
            questions.append(
                {
                    "module_id": module_id,
                    "penalty_id": module_id,
                    "question": leaf,
                    "component_weight": 1.0,
                    "group_weight": group_weight,
                    "effective_weight": effective_weight,
                    "group_ids": list(ancestors),
                    "role": "penalty",
                    "cap_points": cap_points,
                }
            )
        penalty_groups.append(
            {
                "module_id": module_id,
                "title": module_by_id[module_id].get("title", module_id),
                "cap_points": cap_points,
                "questions": questions,
            }
        )

    # Modules that are attached as overlays but own no bundle points remain
    # visible to the judge as supplemental diagnostics.  They never silently
    # acquire score weight.
    for module_id in bundle.get("module_ids", []):
        module_id = str(module_id)
        if module_id in used_module_ids or module_id in penalty_module_ids:
            continue
        if module_id not in module_by_id:
            raise HBQError(f"Bundle {bundle_id} lists missing module {module_id}")
        for leaf, ancestors, group_weight in walk_tree(module_by_id[module_id].get("tree", [])):
            qid = leaf["id"]
            leaf_weight = _scoring_number(leaf["weight"], label=f"Question {qid} weight")
            effective_weight = _scoring_number(
                leaf_weight * group_weight, label=f"Question {qid} effective weight"
            )
            record = {
                "module_id": module_id,
                "domain_id": None,
                "question": leaf,
                "component_weight": 1.0,
                "group_weight": group_weight,
                "effective_weight": effective_weight,
                "group_ids": list(ancestors),
                "role": "hard_gate" if leaf["question_type"] == "hard_gate" else "supplemental",
            }
            if leaf["question_type"] == "hard_gate":
                hard_gates.setdefault(qid, record)
            else:
                supplemental.setdefault(qid, record)

    contract_record: dict[str, Any] | None = None
    if task_contract is not None:
        contract_id = str(task_contract.get("contract_id", "")).strip()
        if not contract_id or any(character not in "abcdefghijklmnopqrstuvwxyz0123456789_.-" for character in contract_id):
            raise HBQError("Task contract requires a non-empty contract_id")
        domain_id = str(bundle.get("task_contract_domain_id", "task"))
        domain = next((item for item in bundle.get("domains", []) if str(item.get("domain_id")) == domain_id), None)
        if domain is None:
            raise HBQError(f"Task contract domain {domain_id!r} is not present in bundle {bundle_id}")
        module_id = f"task.contract.{contract_id}"
        goals = task_contract.get("weighted_goals", [])
        requirements = task_contract.get("binding_requirements", [])
        if not isinstance(goals, list) or not isinstance(requirements, list):
            raise HBQError("Task contract goals and requirements must be arrays")
        seen_contract_ids: set[str] = set()

        def contract_question(
            item: Any,
            *,
            id_key: str,
            question_type: str,
            default_weight: float,
        ) -> dict[str, Any]:
            if not isinstance(item, Mapping):
                raise HBQError("Task contract entries must be objects")
            entry_id = str(item.get(id_key, "")).strip()
            qid = f"{module_id}.{entry_id}"
            text = str(item.get("atomic_question", "")).strip()
            source = item.get("source", {})
            source_reference = str(source.get("reference", "")).strip() if isinstance(source, Mapping) else ""
            if not entry_id or not text or not source_reference:
                raise HBQError(f"Every task contract entry requires {id_key}, atomic_question, and source.reference")
            if qid in seen_contract_ids or qid in scored_qids or qid in hard_gates or qid in supplemental:
                raise HBQError(f"Duplicate task contract question ID: {qid}")
            seen_contract_ids.add(qid)
            weight = float(item.get("weight", default_weight))
            if not math.isfinite(weight) or weight <= 0:
                raise HBQError(f"Task contract question {qid} requires a positive finite weight")
            leaf = {
                "id": qid,
                "type": "question",
                "criterion_key": qid,
                "text": text,
                "pass_answer": "YES",
                "weight": weight,
                "question_type": question_type,
                "severity": str(item.get("severity", "material")),
                "applies_when": "Activated by the frozen task contract before judging.",
                "source_reference": source_reference,
                "evidence_policy": {
                    "required": True,
                    "minimum_references": 1,
                    "reference_style": "artifact span, unit ID, timestamp, or source ID",
                },
                "tags": ["dynamic_task_contract"],
            }
            verification = item.get("verification")
            if question_type == "hard_gate" and isinstance(verification, Mapping):
                leaf["verification"] = dict(verification)
                if verification.get("method") == "absence":
                    if contract_version == 2:
                        leaf["applies_when"] = (
                            "The frozen prohibition applies throughout the evaluated scope. "
                            "Return YES when the prohibited condition is absent and NO when it is present. "
                            "Return CANNOT_ASSESS only when the supplied evidence is insufficient to "
                            "determine whether the condition is present or absent. Absence alone does "
                            "not justify NOT_APPLICABLE."
                        )
                    else:
                        leaf["applies_when"] = (
                            "The frozen constraint is activated by a contradictory depiction or statement. "
                            "If the relevant situation never occurs in the evaluated scope, return "
                            "NOT_APPLICABLE rather than CANNOT_ASSESS."
                        )
            return leaf

        for item in goals:
            leaf = contract_question(item, id_key="goal_id", question_type="scored", default_weight=1.0)
            qid = str(leaf["id"])
            scored_qids[qid] = domain_id
            domain_questions.append(
                {
                    "module_id": module_id,
                    "domain_id": domain_id,
                    "domain_title": domain.get("title", domain_id),
                    "domain_points": float(domain.get("points", 0)),
                    "question": leaf,
                    "component_weight": 1.0,
                    "group_weight": 1.0,
                    "effective_weight": float(leaf["weight"]),
                    "group_ids": [],
                    "role": "domain",
                }
            )
        for item in requirements:
            if not isinstance(item, Mapping) or item.get("objective") is not True or item.get("non_negotiable") is not True:
                raise HBQError("Binding requirements must be objective and explicitly non-negotiable")
            leaf = contract_question(item, id_key="requirement_id", question_type="hard_gate", default_weight=1.0)
            hard_gates[str(leaf["id"])] = {
                "module_id": module_id,
                "domain_id": domain_id,
                "domain_title": domain.get("title", domain_id),
                "domain_points": float(domain.get("points", 0)),
                "question": leaf,
                "component_weight": 1.0,
                "group_weight": 1.0,
                "effective_weight": float(leaf["weight"]),
                "group_ids": [],
                "role": "hard_gate",
            }
        contract_record = {
            "contract_id": contract_id,
            "domain_id": domain_id,
            "weighted_goal_ids": [f"{module_id}.{item['goal_id']}" for item in goals],
            "binding_requirement_ids": [f"{module_id}.{item['requirement_id']}" for item in requirements],
        }

    for role, records in (
        ("domain", domain_questions),
        ("hard gate", hard_gates.values()),
        ("penalty", (record for group in penalty_groups for record in group["questions"])),
        ("supplemental", supplemental.values()),
    ):
        _scoring_number(
            sum(record["effective_weight"] for record in records),
            label=f"Bundle {bundle_id} total {role} weight", allow_zero=True,
        )

    return {
        "standard": bundle.get("standard"),
        "bundle_id": bundle_id,
        "bundle_version": bundle.get("version"),
        "title": bundle.get("title"),
        "description": bundle.get("description"),
        "artifact_types": bundle.get("artifact_types", []),
        "valid_scopes": bundle.get("valid_scopes", []),
        "profile": bundle.get("profile", {}),
        "judge_policy": bundle.get("judge_policy", {}),
        "coverage_policy": bundle.get("coverage_policy", {}),
        "hard_gate_policy": bundle.get("hard_gate_policy", {}),
        "task_contract": contract_record,
        "excerpt_and_incomplete_policy": bundle.get("excerpt_and_incomplete_policy", {}),
        "domains": bundle.get("domains", []),
        "domain_questions": domain_questions,
        "hard_gates": list(hard_gates.values()),
        "penalty_groups": penalty_groups,
        "supplemental_questions": list(supplemental.values()),
        "counts": {
            "domain_questions": len(domain_questions),
            "hard_gates": len(hard_gates),
            "penalty_questions": sum(len(group["questions"]) for group in penalty_groups),
            "supplemental_questions": len(supplemental),
        },
    }


def compiled_questions(compiled: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Flatten a compiled bundle into its ordered judge-question records."""

    rows: list[dict[str, Any]] = []
    for item in compiled.get("domain_questions", []):
        rows.append({**item, "role": "domain"})
    for item in compiled.get("hard_gates", []):
        rows.append({**item, "role": "hard_gate"})
    for group in compiled.get("penalty_groups", []):
        for item in group.get("questions", []):
            rows.append({**item, "role": "penalty", "penalty_module_id": group.get("module_id")})
    for item in compiled.get("supplemental_questions", []):
        rows.append({**item, "role": "supplemental"})
    return rows


def _normalize_verdict_records(
    value: Any, *, reject_conflicting_compact_ids: bool = False
) -> list[dict[str, Any]]:
    """Normalize a verdict collection to a list of objects."""

    if isinstance(value, dict):
        if "verdicts" in value:
            value = value["verdicts"]
        elif "question_id" in value:
            value = [value]
        else:
            # Convenience compact map: {question_id: "YES"}.
            compact: list[dict[str, Any]] = []
            for question_id, verdict in value.items():
                if isinstance(verdict, str):
                    compact.append({"question_id": question_id, "verdict": verdict})
                elif isinstance(verdict, dict):
                    if (reject_conflicting_compact_ids and "question_id" in verdict
                            and verdict["question_id"] != question_id):
                        raise HBQError(f"Compact verdict identity disagrees with its key: {question_id}")
                    compact.append({"question_id": question_id, **verdict})
                else:
                    raise HBQError(f"Unsupported compact verdict value for {question_id}")
            value = compact
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise HBQError("Verdicts must be a list, an object containing 'verdicts', or a compact question map")
    return value


def load_verdicts(
    path: str | Path, *, reject_conflicting_compact_ids: bool = False
) -> list[dict[str, Any]]:
    """Load verdict records from JSON, JSONL, or YAML."""

    return _normalize_verdict_records(
        load_data(path), reject_conflicting_compact_ids=reject_conflicting_compact_ids
    )


def _verdict_index(verdicts: Sequence[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Index verdicts by question and report duplicates or malformed records."""

    result: dict[str, dict[str, Any]] = {}
    issues: list[str] = []
    for index, record in enumerate(verdicts):
        question_id = record.get("question_id")
        verdict = str(record.get("verdict", "")).upper()
        if not isinstance(question_id, str) or not question_id:
            issues.append(f"Verdict record {index} lacks question_id")
            continue
        if question_id in result:
            issues.append(f"Duplicate verdict for {question_id}; the first record was retained")
            continue
        if verdict not in VERDICTS:
            issues.append(f"Verdict for {question_id} has invalid state {verdict!r}")
            verdict = "CANNOT_ASSESS"
        normalized = dict(record)
        normalized["verdict"] = verdict
        result[question_id] = normalized
    return result, issues


def _get_verdict(
    question_record: Mapping[str, Any],
    verdict_by_id: Mapping[str, dict[str, Any]],
    issues: list[str],
) -> dict[str, Any]:
    """Return a verdict, treating omitted selected questions as unassessed."""

    question = question_record["question"]
    question_id = question["id"]
    verdict = dict(verdict_by_id.get(question_id, {}))
    if not verdict:
        verdict = {
            "question_id": question_id,
            "verdict": "CANNOT_ASSESS",
            "confidence": 0.0,
            "evidence": [],
            "note": "No verdict supplied.",
        }
        issues.append(f"Missing verdict for selected question {question_id}; treated as CANNOT_ASSESS")
    state = verdict["verdict"]
    evidence = verdict.get("evidence") or []
    policy = question.get("evidence_policy", {})
    required_refs = int(policy.get("minimum_references", 0)) if policy.get("required") else 0
    if state in {"YES", "NO"}:
        try:
            evidence_count = len(evidence)
        except TypeError:
            issues.append(f"Verdict for {question_id} has non-list evidence; treated as no evidence")
            evidence = []
            verdict["evidence"] = evidence
            evidence_count = 0
        if evidence_count < required_refs:
            issues.append(
                f"Verdict {state} for {question_id} has {evidence_count} evidence references; {required_refs} required"
            )
    if state == "NOT_APPLICABLE" and not str(verdict.get("note", "")).strip():
        issues.append(f"NOT_APPLICABLE verdict for {question_id} lacks an activation-condition reason")
    raw_confidence = verdict.get("confidence", 0.0)
    try:
        confidence = float(raw_confidence)
    except OverflowError:
        if isinstance(raw_confidence, int):
            confidence = 1.0 if raw_confidence > 0 else 0.0
            issues.append(f"Verdict for {question_id} has confidence outside 0..1")
        else:
            confidence = 0.0
            issues.append(f"Verdict for {question_id} has nonnumeric confidence")
    except (TypeError, ValueError):
        confidence = 0.0
        issues.append(f"Verdict for {question_id} has nonnumeric confidence")
    if not 0.0 <= confidence <= 1.0:
        issues.append(f"Verdict for {question_id} has confidence outside 0..1")
        confidence = min(1.0, max(0.0, confidence))
    verdict["confidence"] = confidence
    return verdict


def _enforce_subjective_ladders(
    compiled: Mapping[str, Any],
    effective_states: MutableMapping[str, str],
    issues: list[str],
) -> None:
    """Fail-close inconsistent cumulative holistic threshold verdicts."""

    ladders: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for record in compiled["domain_questions"]:
        question = record["question"]
        if question.get("question_type") != "subjective_threshold":
            continue
        module_id = record["module_id"]
        qid = question["id"]
        suffix = qid.rsplit("threshold_", 1)[-1]
        try:
            order = int(suffix.split("_", 1)[0])
        except (ValueError, IndexError):
            order = len(ladders[module_id]) + 1
        ladders[module_id].append((qid, order))
    for module_id, values in ladders.items():
        prior_passed = True
        for qid, _ in sorted(values, key=lambda item: item[1]):
            state = effective_states[qid]
            if state == "YES" and not prior_passed:
                effective_states[qid] = "NO"
                issues.append(
                    f"Subjective ladder {module_id} had {qid}=YES after a lower threshold failed or was unassessed; normalized to NO"
                )
                state = "NO"
            prior_passed = prior_passed and state == "YES"


def _triplet(
    observed: float | None, lower: float | None, upper: float | None, *, preserve_tiny: bool = False
) -> dict[str, float | None]:
    """Round and return an observed/lower/upper score triplet."""

    def rounded(value: float | None) -> float | None:
        if value is None:
            return None
        return _report_nonzero_points(float(value)) if preserve_tiny else round(float(value), 4)

    return {"observed": rounded(observed), "lower": rounded(lower), "upper": rounded(upper)}


def score_bundle(
    modules: Sequence[dict[str, Any]],
    bundle: dict[str, Any],
    verdicts: Sequence[dict[str, Any]],
    *,
    artifact_id: str | None = None,
    task_contract: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Score verdicts under one bundle using HBQ-RS uncertainty rules."""

    compiled = compile_bundle(modules, bundle, task_contract=task_contract)
    verdict_by_id, issues = _verdict_index(verdicts)
    selected_ids = {
        record["question"]["id"]
        for record in compiled["domain_questions"] + compiled["hard_gates"] + compiled["supplemental_questions"]
    }
    selected_ids.update(
        record["question"]["id"]
        for group_record in compiled["penalty_groups"]
        for record in group_record["questions"]
    )
    for extra in sorted(set(verdict_by_id) - selected_ids):
        issues.append(f"Verdict supplied for question not selected by bundle: {extra}")

    all_selected_records: dict[str, dict[str, Any]] = {}
    for record in compiled["domain_questions"] + compiled["hard_gates"] + compiled["supplemental_questions"]:
        all_selected_records.setdefault(record["question"]["id"], record)
    for penalty_group in compiled["penalty_groups"]:
        for record in penalty_group["questions"]:
            all_selected_records.setdefault(record["question"]["id"], record)

    normalized_verdicts: dict[str, dict[str, Any]] = {}
    effective_states: dict[str, str] = {}
    for qid, record in all_selected_records.items():
        verdict = _get_verdict(record, verdict_by_id, issues)
        normalized_verdicts[qid] = verdict
        effective_states[qid] = verdict["verdict"]
    _enforce_subjective_ladders(compiled, effective_states, issues)

    # Hard gates are eligibility, never quality points.
    hard_gate_results: list[dict[str, Any]] = []
    hard_no = False
    hard_unknown = False
    for record in compiled["hard_gates"]:
        qid = record["question"]["id"]
        state = effective_states[qid]
        hard_gate_results.append(
            {
                "question_id": qid,
                "verdict": state,
                "module_id": record["module_id"],
                "evidence": normalized_verdicts[qid].get("evidence", []),
            }
        )
        if state == "NO":
            hard_no = True
        elif state == "CANNOT_ASSESS":
            hard_unknown = True
    hard_gate_status = "INVALID" if hard_no else "UNRESOLVED" if hard_unknown else "VALID"

    # Domain scoring.
    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    domain_meta: dict[str, dict[str, Any]] = {}
    for domain in bundle.get("domains", []):
        domain_meta[str(domain["domain_id"])] = domain
    for record in compiled["domain_questions"]:
        by_domain[str(record["domain_id"])].append(record)

    domain_reports: list[dict[str, Any]] = []
    active_points = 0.0
    observed_points_base = 0.0
    observed_point_capacity = 0.0
    lower_points_base = 0.0
    upper_points_base = 0.0
    weighted_assessed_points = 0.0
    confidence_numerator = 0.0
    confidence_denominator = 0.0
    normalization_terms: list[tuple[float, float, float, float, float, float | None]] = []

    for domain_id, meta in domain_meta.items():
        points = float(meta["points"])
        passed = failed = unassessed = 0.0
        assessed_confidence = 0.0
        assessed_confidence_weight = 0.0
        confidence_terms: list[tuple[float, float]] = []
        question_reports: list[dict[str, Any]] = []
        for record in by_domain.get(domain_id, []):
            qid = record["question"]["id"]
            state = effective_states[qid]
            weight = float(record["effective_weight"])
            verdict = normalized_verdicts[qid]
            question_reports.append(
                {
                    "question_id": qid,
                    "module_id": record["module_id"],
                    "verdict": state,
                    "weight": _report_weight(weight),
                    "confidence": verdict.get("confidence", 0.0),
                    "evidence": verdict.get("evidence", []),
                }
            )
            if state == "NOT_APPLICABLE":
                continue
            if state == "CANNOT_ASSESS":
                unassessed += weight
            elif state == "YES":
                passed += weight
                assessed_confidence += weight * float(verdict.get("confidence", 0.0))
                assessed_confidence_weight += weight
                confidence_terms.append((weight, float(verdict.get("confidence", 0.0))))
            elif state == "NO":
                failed += weight
                assessed_confidence += weight * float(verdict.get("confidence", 0.0))
                assessed_confidence_weight += weight
                confidence_terms.append((weight, float(verdict.get("confidence", 0.0))))
        assessed = passed + failed
        applicable = assessed + unassessed
        if applicable > 0:
            active_points += points
            lower = _weighted_share(points, passed, applicable)
            upper = _weighted_share(points, passed + unassessed, applicable)
            lower_points_base += lower
            upper_points_base += upper
            coverage = assessed / applicable
            weighted_assessed_points += points * coverage
        else:
            lower = upper = None
            coverage = None
        if assessed > 0:
            observed = _weighted_share(points, passed, assessed)
            observed_points_base += observed
            observed_point_capacity += points
        else:
            observed = None
        if assessed_confidence_weight > 0:
            if any(_underflowed_product(weight, confidence) for weight, confidence in confidence_terms):
                scale = max(weight for weight, _ in confidence_terms)
                domain_confidence = sum(weight / scale * confidence for weight, confidence in confidence_terms) / sum(
                    weight / scale for weight, _ in confidence_terms
                )
            else:
                domain_confidence = assessed_confidence / assessed_confidence_weight
            confidence_numerator += points * domain_confidence
            confidence_denominator += points
        else:
            domain_confidence = None
        normalization_terms.append((points, passed, assessed, unassessed, applicable, domain_confidence))
        domain_reports.append(
            {
                "domain_id": domain_id,
                "title": meta.get("title", domain_id),
                "nominal_points": points,
                "active": applicable > 0,
                "weights": {
                    "passed": _report_weight(passed),
                    "failed": _report_weight(failed),
                    "unassessed": _report_weight(unassessed),
                    "applicable": _report_weight(applicable),
                },
                "coverage": None if coverage is None else round(coverage, 4),
                "confidence": None if domain_confidence is None else round(domain_confidence, 4),
                "score": _triplet(observed, lower, upper, preserve_tiny=True),
                "questions": question_reports,
            }
        )

    # If an entire conditional domain is N/A, its points are proportionally
    # reallocated among active domains. This is essential for, e.g., a
    # single-stanza haiku under a bundle that also contains sequence criteria.
    normalization_factor = 100.0 / active_points if active_points > 0 else 0.0
    observed_factor = 100.0 / observed_point_capacity if observed_point_capacity > 0 else 0.0
    base_observed = observed_points_base * observed_factor if observed_point_capacity > 0 else None
    base_lower = lower_points_base * normalization_factor if active_points > 0 else None
    base_upper = upper_points_base * normalization_factor if active_points > 0 else None
    weighted_coverage = weighted_assessed_points / active_points if active_points > 0 else 0.0
    overall_confidence = confidence_numerator / confidence_denominator if confidence_denominator > 0 else 0.0

    # Very small but valid active point totals can overflow the 100 / total
    # normalization and underflow point-weighted intermediate products. Scale
    # each domain by its actual total first in that exceptional case.
    if active_points > 0 and not math.isfinite(normalization_factor):
        base_lower = 100.0 * sum((points / active_points) * (passed / applicable)
                                 for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
                                 if applicable > 0)
        base_upper = 100.0 * sum((points / active_points) * ((passed + unassessed) / applicable)
                                 for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
                                 if applicable > 0)
        weighted_coverage = sum((points / active_points) * (assessed / applicable)
                                for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
                                if applicable > 0)
    # Subnormal point-weighted coverage can lose the assessed share even
    # when the normalization factor is finite. Normalize first in that case.
    if active_points > 0 and any(
        _underflowed_product(points, assessed / applicable)
        for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
        if applicable > 0
    ):
        weighted_coverage = math.fsum(
            (points / active_points) * (assessed / applicable)
            for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
            if applicable > 0
        )
    if observed_point_capacity > 0 and not math.isfinite(observed_factor):
        base_observed = 100.0 * sum((points / observed_point_capacity) * (passed / assessed)
                                    for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
                                    if assessed > 0)
    if confidence_denominator > 0 and not math.isfinite(100.0 / confidence_denominator):
        overall_confidence = sum((points / confidence_denominator) * confidence
                                 for points, passed, assessed, unassessed, applicable, confidence in normalization_terms
                                 if confidence is not None)

    penalty_reports: list[dict[str, Any]] = []
    penalty_observed_total = 0.0
    penalty_lower_total = 0.0
    penalty_upper_total = 0.0
    for group_record in compiled["penalty_groups"]:
        cap = float(group_record["cap_points"])
        passed = failed = unassessed = 0.0
        question_reports: list[dict[str, Any]] = []
        for record in group_record["questions"]:
            qid = record["question"]["id"]
            state = effective_states[qid]
            weight = float(record["effective_weight"])
            verdict = normalized_verdicts[qid]
            question_reports.append(
                {
                    "question_id": qid,
                    "verdict": state,
                    "weight": _report_weight(weight),
                    "confidence": verdict.get("confidence", 0.0),
                    "evidence": verdict.get("evidence", []),
                }
            )
            if state == "NOT_APPLICABLE":
                continue
            if state == "CANNOT_ASSESS":
                unassessed += weight
            elif state == "YES":
                passed += weight
            elif state == "NO":
                failed += weight
        assessed = passed + failed
        applicable = assessed + unassessed
        observed = _weighted_share(cap, failed, assessed) if assessed > 0 else 0.0
        lower = _weighted_share(cap, failed, applicable) if applicable > 0 else 0.0
        upper = _weighted_share(cap, failed + unassessed, applicable) if applicable > 0 else 0.0
        coverage = assessed / applicable if applicable > 0 else 1.0
        penalty_observed_total += observed
        penalty_lower_total += lower
        penalty_upper_total += upper
        penalty_reports.append(
            {
                "module_id": group_record["module_id"],
                "title": group_record["title"],
                "cap_points": cap,
                "coverage": round(coverage, 4),
                "weights": {
                    "passed": _report_weight(passed),
                    "failed": _report_weight(failed),
                    "unassessed": _report_weight(unassessed),
                    "applicable": _report_weight(applicable),
                },
                "deduction": _triplet(observed, lower, upper),
                "questions": question_reports,
            }
        )

    final_observed = None if base_observed is None else max(0.0, base_observed - penalty_observed_total)
    final_lower = None if base_lower is None else max(0.0, base_lower - penalty_upper_total)
    final_upper = None if base_upper is None else max(0.0, base_upper - penalty_lower_total)
    minimum_coverage = float(bundle.get("coverage_policy", {}).get("minimum_weighted_coverage", 0.0))
    if hard_gate_status == "INVALID":
        status = "INELIGIBLE"
    elif hard_gate_status == "UNRESOLVED":
        status = "UNRESOLVED"
    elif base_observed is None:
        status = str(bundle.get("coverage_policy", {}).get("below_threshold_status", "PROVISIONAL"))
    elif weighted_coverage < minimum_coverage:
        status = str(bundle.get("coverage_policy", {}).get("below_threshold_status", "PROVISIONAL"))
    else:
        status = "SCORED"

    # Supplemental questions are reported but not forced into coverage or score.
    supplemental_results: list[dict[str, Any]] = []
    for record in compiled["supplemental_questions"]:
        qid = record["question"]["id"]
        supplemental_results.append(
            {
                "question_id": qid,
                "module_id": record["module_id"],
                "verdict": effective_states[qid],
                "confidence": normalized_verdicts[qid].get("confidence", 0.0),
                "evidence": normalized_verdicts[qid].get("evidence", []),
            }
        )

    artifact = artifact_id
    if artifact is None:
        artifact = next((str(v.get("artifact_id")) for v in verdicts if v.get("artifact_id")), "artifact")

    report = {
        "$schema": "../schema/hbq_score_report.schema.json",
        "standard": bundle.get("standard"),
        "bundle_id": bundle.get("bundle_id"),
        "bundle_version": bundle.get("version"),
        "task_contract": compiled.get("task_contract"),
        "artifact_id": artifact,
        "status": status,
        "hard_gate_status": hard_gate_status,
        "hard_gates": hard_gate_results,
        "coverage": round(weighted_coverage, 4),
        "minimum_coverage": minimum_coverage,
        "confidence": round(overall_confidence, 4),
        "active_nominal_points": _report_nonzero_points(active_points),
        "inactive_points_reallocated": round(max(0.0, 100.0 - active_points), 4),
        "base_score": _triplet(base_observed, base_lower, base_upper),
        "penalty_deduction": _triplet(
            penalty_observed_total,
            penalty_lower_total,
            penalty_upper_total,
        ),
        "final_score": _triplet(final_observed, final_lower, final_upper),
        "domains": domain_reports,
        "penalties": penalty_reports,
        "supplemental": supplemental_results,
        "issues": sorted(set(issues)),
    }
    _reject_nonfinite_report(report)
    return report


def resolve_bundle(bundles: Sequence[dict[str, Any]], bundle_id: str) -> dict[str, Any]:
    """Return a named bundle or raise with a useful message."""

    index = index_bundles(bundles)
    if bundle_id not in index:
        nearby = ", ".join(sorted(index)[:20])
        raise HBQError(f"Unknown bundle {bundle_id!r}. Available examples: {nearby}")
    return index[bundle_id]
