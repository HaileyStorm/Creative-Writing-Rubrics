"""Opt-in exact reconstruction of one supported hierarchical-score producer.

This validates local self-consistency in a trusted Python runtime. It neither
changes old validators/renderers nor authenticates source results or execution.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
from typing import Any

from . import longform
from .core import HBQError
from .paths import schema_dir

POLICY = "strict_hierarchical_provenance_reconstruction_v2"
ENGINE_SHA256 = "253ee02351584f29010ccd85a226beae752ba558cf6db369b51fb6a0bcb3826f"
PROFILE_SCHEMA_SHA256 = "755dd8829177e4a8433f4d5747ad8c0acd0b20482a497d766e94f03027dfeeb2"
__all__ = ["POLICY", "validate_hierarchical_score_provenance_v2"]


def _json_copy(value: Any) -> Any:
    if value is None or type(value) in (str, int, bool):
        return value
    if type(value) is float:
        if math.isfinite(value):
            return value
        raise HBQError("Strict hierarchical provenance requires finite JSON data")
    if isinstance(value, Mapping):
        if any(type(key) is not str for key in value):
            raise HBQError("Strict hierarchical provenance requires string JSON keys")
        return {key: _json_copy(child) for key, child in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [_json_copy(child) for child in value]
    raise HBQError("Strict hierarchical provenance requires JSON data")


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as error:
        raise HBQError("Strict hierarchical provenance requires bounded finite JSON data") from error


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _engine_files() -> dict[str, tuple[Path, bytes]]:
    try:
        paths = {"producer": Path(longform.__file__),
                 "profile_schema": schema_dir() / "hbq_hierarchical_score_profile.schema.json"}
        files = {name: (path, path.read_bytes()) for name, path in paths.items()}
    except OSError as error:
        raise HBQError("Supported hierarchical producer resources are unavailable") from error
    if (_sha(files["producer"][1]) != ENGINE_SHA256
            or _sha(files["profile_schema"][1]) != PROFILE_SCHEMA_SHA256):
        raise HBQError("Unsupported hierarchical producer or profile-schema bytes")
    return files


def _source_result(value: Any, *, local: bool) -> None:
    if not isinstance(value, dict) or "score" not in value:
        raise HBQError("Source results must be normalized objects with score fields")
    if local and (type(value.get("scope_id")) is not str or not value["scope_id"].strip()):
        raise HBQError("Local source results require nonblank scope IDs")
    score = value["score"]
    if score is None:
        return
    try:
        valid = (type(score) is dict and set(score) == {"observed", "lower", "upper"}
                 and all(type(score[key]) in (int, float) and math.isfinite(score[key])
                         for key in ("observed", "lower", "upper")))
    except OverflowError:
        valid = False
    if not valid:
        raise HBQError("Source intervals must be null or complete finite numeric triplets")
    # Preserve the producer's four-place normalization and interval rules.
    longform._interval(score)


def validate_hierarchical_score_provenance_v2(
    hierarchy: Mapping[str, Any], *, profile: Mapping[str, Any],
    global_result: Mapping[str, Any] | None,
    local_results: Sequence[Mapping[str, Any]],
    unit_headings: Mapping[str, str | None] | None = None,
) -> dict[str, Any]:
    """Reconstruct the entire composite from explicit supplied source inputs.

    Pass the original profile, normalized global/local source results, and the
    same deterministic headings used by the producer. Global input is explicit
    even if null. Positive weighted components must have observed intervals;
    disabled components/zero-modifier units may have null source intervals.

    Every hierarchy field must match the supported producer's exact JSON value,
    including metadata, assignments, all components and the combined interval.
    This intentionally distinguishes booleans/integers/floats and unknown fields.
    No scoring, eligibility, interpretation or renderer default is changed.
    """
    if not isinstance(hierarchy, Mapping) or not isinstance(profile, Mapping):
        raise HBQError("Hierarchy and original profile must be objects")
    if (not isinstance(local_results, Sequence) or isinstance(local_results, (str, bytes, bytearray))
            or not all(isinstance(value, Mapping) for value in local_results)):
        raise HBQError("Local source results must be an ordered sequence of objects")
    if global_result is not None and not isinstance(global_result, Mapping):
        raise HBQError("Global source result must be an object or null")
    if unit_headings is not None and (not isinstance(unit_headings, Mapping)
            or any(type(key) is not str or (value is not None and type(value) is not str)
                   for key, value in unit_headings.items())):
        raise HBQError("Unit headings must map string IDs to text or null")
    module_path = Path(__file__)
    module_raw = module_path.read_bytes()
    try:
        actual = _json_copy(hierarchy)
        inputs = _json_copy({"profile": profile, "global_result": global_result,
                             "local_results": local_results, "unit_headings": unit_headings})
    except RecursionError as error:
        raise HBQError("Strict hierarchical provenance input nesting is unsupported") from error
    actual_bytes, input_bytes = _canonical(actual), _canonical(inputs)
    for result in inputs["local_results"]:
        _source_result(result, local=True)
    if inputs["global_result"] is not None:
        _source_result(inputs["global_result"], local=False)
    engine_files = _engine_files()
    try:
        expected = longform.compute_hierarchical_score(
            deepcopy(inputs["profile"]), global_result=deepcopy(inputs["global_result"]),
            local_results=deepcopy(inputs["local_results"]), unit_headings=deepcopy(inputs["unit_headings"]),
        )
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        raise HBQError("Supplied sources/profile cannot reconstruct a supported hierarchy") from error
    if expected is None or _canonical(expected) != actual_bytes:
        raise HBQError("Hierarchy does not match reconstruction from supplied profile and source results")
    try:
        if any(path.read_bytes() != raw for path, raw in engine_files.values()) or module_path.read_bytes() != module_raw:
            raise HBQError("Hierarchical producer resources changed during reconstruction")
    except OSError as error:
        raise HBQError("Hierarchical producer resources became unavailable") from error
    return {
        "policy": POLICY,
        "status": "SUPPLIED_INPUT_SELF_CONSISTENCY_VALIDATED",
        "hierarchy_sha256": _sha(actual_bytes),
        "supplied_inputs_sha256": _sha(input_bytes),
        "verifier_source_file_sha256": _sha(module_raw),
        "producer_source_file_sha256": ENGINE_SHA256,
        "profile_schema_sha256": PROFILE_SCHEMA_SHA256,
        "scope": "exact_reconstruction_from_explicit_supplied_profile_global_local_and_headings",
        "trusted_runtime_and_stable_files_required": True,
        "source_inputs_authenticated": False,
        "authorized_profile_established": False,
        "native_or_provider_execution_authenticated": False,
        "source_control_states_or_eligibility_validated": False,
        "historical_artifacts_or_defaults_modified": False,
    }
