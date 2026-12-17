"""Read scorer readiness from saved long-form score parents without rewriting them."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

from .core import HBQError
from .longform import _report_score_result, _schema, _validate_schema, _validate_workflow_score_details, normalize_score_result
from .strict_input import POLICY as STRICT_INPUT_POLICY, POLICIES as STRICT_INPUT_POLICIES, load_structured_input


def _read_json(path: Path, *, input_policy: str) -> tuple[str, Mapping[str, Any]]:
    if input_policy in STRICT_INPUT_POLICIES:
        value, provenance = load_structured_input(path, policy=input_policy)
        if not isinstance(value, Mapping):
            raise HBQError(f"Saved JSON must be an object: {path}")
        return provenance["sha256"], value
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise HBQError(f"Cannot read saved JSON: {path}") from exc
    try:
        value = json.loads(payload)
    except (ValueError, UnicodeDecodeError) as exc:
        raise HBQError(f"Invalid saved JSON: {path}") from exc
    if not isinstance(value, Mapping):
        raise HBQError(f"Saved JSON must be an object: {path}")
    return hashlib.sha256(payload).hexdigest(), value


def _score_assessment_fields(score: Mapping[str, Any]) -> dict[str, Any]:
    """Project raw score fields without deriving eligibility from rounded coverage."""
    def in_range(value: Any, maximum: int) -> bool:
        return type(value) in (int, float) and 0 <= value <= maximum

    interval = score.get("final_score")
    final_score = None
    if isinstance(interval, Mapping) and {"observed", "lower", "upper"} <= interval.keys():
        observed, lower, upper = (interval[key] for key in ("observed", "lower", "upper"))
        if ((observed is None and lower is None and upper is None)
                or (in_range(lower, 100) and in_range(upper, 100) and lower <= upper
                    and (observed is None or (in_range(observed, 100) and lower <= observed <= upper)))):
            final_score = {"observed": observed, "lower": lower, "upper": upper}
    coverage = score.get("coverage")
    minimum_coverage = score.get("minimum_coverage")
    return {
        "coverage": coverage if in_range(coverage, 1) else None,
        "minimum_coverage": minimum_coverage if in_range(minimum_coverage, 1) else None,
        "final_score": final_score,
    }


def workflow_scorer_readiness(output_dir: str | Path, *, input_policy: str = "historical_v1") -> dict[str, Any]:
    """Derive a source-bound view; strict parsing is optional for new reads."""
    if input_policy not in {"historical_v1", *STRICT_INPUT_POLICIES}:
        raise HBQError("Unsupported saved readiness input policy")
    directory = Path(output_dir)
    report_sha256, report = _read_json(directory / "report.json", input_policy=input_policy)
    _validate_workflow_score_details(report)
    route = report["route"]
    results = report["local_results"]
    local_by_id = {result["scope_id"]: result for result in results}
    if len(local_by_id) != len(results) or set(local_by_id) != set(route["local_unit_ids"]):
        raise HBQError("Report local results do not match selected unit IDs")
    if report["global_result"] is not None and report["global_result"]["scope_id"] != "work":
        raise HBQError("Report global result does not identify the whole work")
    artifact_id = report["artifact"]["artifact_id"]
    scopes = [("work", "global", report["global_result"], artifact_id, route["global_bundle_id"])]
    scopes.extend(
        (unit_id, unit_id, local_by_id[unit_id], f"{artifact_id}-{unit_id}", route["local_bundle_id"])
        for unit_id in route["local_unit_ids"]
    )
    output = []
    for scope_id, folder, result, expected_artifact, expected_bundle in scopes:
        item = {"scope_id": scope_id, "control_state": result["control_state"] if result else None,
                "scorer_status": None, "source_score_sha256": None, "reason": None,
                **_score_assessment_fields({})}
        source = directory / ".private" / "evaluations" / folder / "score.json"
        if result is None:
            item["reason"] = "report_has_no_score"
        else:
            try:
                source.lstat()
            except FileNotFoundError:
                item["reason"] = "source_score_missing"
                output.append(item)
                continue
            except OSError as exc:
                raise HBQError(f"Cannot inspect saved score: {source}") from exc
            score_sha256, score = _read_json(source, input_policy=input_policy)
            _validate_schema(score, _schema("hbq_score_report.schema.json"), "Saved score report")
            if score.get("artifact_id") != expected_artifact or score.get("bundle_id") != expected_bundle:
                raise HBQError(f"Saved score identity differs from workflow report: {source}")
            # Normalize raw scoring fields, never the shortcut for a mapping
            # carrying already-normalized aliases alongside those fields.
            raw_score = {key: value for key, value in score.items() if key not in {"control_state", "score"}}
            normalized = normalize_score_result(raw_score, scope_id=scope_id, label=result["label"])
            normalized = _report_score_result(normalized, raw_score)
            # Historical domains lacked display bounds. Match their exact shape
            # without ignoring any recorded bounds, domain membership or order.
            recorded_domains = result["domains"]
            if len(recorded_domains) == len(normalized["domains"]):
                normalized["domains"] = [
                    domain if "unobserved_bounds" in saved else
                    {key: value for key, value in domain.items() if key != "unobserved_bounds"}
                    for domain, saved in zip(normalized["domains"], recorded_domains, strict=True)
                ]
            # Historical v1 reports could omit optional fields that newer
            # renderers include; compare every field actually recorded.
            if any(key not in normalized or normalized[key] != value for key, value in result.items()):
                raise HBQError(f"Saved score differs from workflow report: {source}")
            item["source_score_sha256"] = score_sha256
            item.update(_score_assessment_fields(score))
            if "status" not in score:
                item["reason"] = "scorer_status_missing"
            else:
                status = score["status"]
                allowed = {"VALID": {"SCORED", "PROVISIONAL"}, "INVALID": {"INELIGIBLE"},
                           "UNRESOLVED": {"UNRESOLVED"}}
                if not isinstance(status, str) or status not in allowed.get(score["hard_gate_status"], set()):
                    raise HBQError(f"Saved scorer status conflicts with its control gate: {source}")
                item["scorer_status"] = status
        output.append(item)
    view = {"readiness_view_version": 1, "report_sha256": report_sha256,
            "provenance": "local saved files; hashes identify bytes and do not authenticate origin",
            "scopes": output}
    if input_policy != "historical_v1":
        view["input_policy"] = input_policy
    return view
