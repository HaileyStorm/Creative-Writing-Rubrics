"""Opt-in hierarchy reconstruction for the current long-form producer.

V2 and v3 retain their historical producer commitments.
This checks supplied-input consistency, not the authenticity of those inputs.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from . import hierarchical_provenance_v2 as previous
from . import longform
from .core import HBQError
from .paths import schema_dir

POLICY = "strict_hierarchical_provenance_reconstruction_v4"
ENGINE_SHA256 = "104f635f33c60eca0fa805f1c82e7374d1e49ae32f82b1496caee53526841daa"
HELPERS_SHA256 = "5513710c490451f66694e103605d02ed5cfad442a8d29038bd9f28809e4ad0c0"
PROFILE_SCHEMA_SHA256 = "755dd8829177e4a8433f4d5747ad8c0acd0b20482a497d766e94f03027dfeeb2"
__all__ = ["POLICY", "validate_hierarchical_score_provenance_v4"]


def validate_hierarchical_score_provenance_v4(
    hierarchy: Mapping[str, Any], *, profile: Mapping[str, Any],
    global_result: Mapping[str, Any] | None,
    local_results: Sequence[Mapping[str, Any]],
    unit_headings: Mapping[str, str | None] | None = None,
) -> dict[str, Any]:
    """Reconstruct a complete hierarchy from the exact supplied sources."""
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
    try:
        paths = {
            "producer": (Path(longform.__file__), ENGINE_SHA256),
            "helpers": (Path(previous.__file__), HELPERS_SHA256),
            "profile_schema": (schema_dir() / "hbq_hierarchical_score_profile.schema.json", PROFILE_SCHEMA_SHA256),
            "verifier": (Path(__file__), None),
        }
        captured = {name: path.read_bytes() for name, (path, _) in paths.items()}
    except OSError as error:
        raise HBQError("Supported hierarchical producer resources are unavailable") from error
    if any(pin is not None and previous._sha(captured[name]) != pin
           for name, (_, pin) in paths.items()):
        raise HBQError("Unsupported hierarchical producer, helpers, or profile-schema bytes")
    try:
        actual = previous._json_copy(hierarchy)
        inputs = previous._json_copy({"profile": profile, "global_result": global_result,
                                     "local_results": local_results, "unit_headings": unit_headings})
    except RecursionError as error:
        raise HBQError("Strict hierarchical provenance input nesting is unsupported") from error
    actual_bytes, input_bytes = previous._canonical(actual), previous._canonical(inputs)
    for result in inputs["local_results"]:
        previous._source_result(result, local=True)
    if inputs["global_result"] is not None:
        previous._source_result(inputs["global_result"], local=False)
        if inputs["global_result"].get("scope_id", "work") != "work":
            raise HBQError("Global result does not identify the whole work")
    try:
        expected = longform.compute_hierarchical_score(
            inputs["profile"], global_result=inputs["global_result"],
            local_results=inputs["local_results"], unit_headings=inputs["unit_headings"],
        )
    except OSError as error:
        raise HBQError("Hierarchical producer resources became unavailable") from error
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        raise HBQError("Supplied sources/profile cannot reconstruct a supported hierarchy") from error
    if expected is None or previous._canonical(expected) != actual_bytes:
        raise HBQError("Hierarchy does not match reconstruction from supplied profile and source results")
    try:
        if any(path.read_bytes() != captured[name] for name, (path, _) in paths.items()):
            raise HBQError("Hierarchical producer resources changed during reconstruction")
    except OSError as error:
        raise HBQError("Hierarchical producer resources became unavailable") from error
    return {
        "policy": POLICY,
        "status": "SUPPLIED_INPUT_SELF_CONSISTENCY_VALIDATED",
        "hierarchy_sha256": previous._sha(actual_bytes),
        "supplied_inputs_sha256": previous._sha(input_bytes),
        "verifier_source_file_sha256": previous._sha(captured["verifier"]),
        "helper_source_file_sha256": HELPERS_SHA256,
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
