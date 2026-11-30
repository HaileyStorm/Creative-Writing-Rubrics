"""Portable, provider-free contract and supplied-response admission for poetry AA.

The versioned wire grammar and complete local semantic schema are distinct.
This module neither executes a judge nor authenticates supplied response bytes.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from .core import HBQError
from .paths import prompts_dir, schema_dir

METHOD = "poetry_aa_published_question_endpoints_wire_v3"
POLICY = "supplied_poetry_AA_v3_admission_v1"
PRESENTATION = "utf8_sig_decode_then_python_str_rstrip_v1"
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
_PINS = {
    "prompt": "c7cf852e89053deb18d1e770360997bbaff80c95a314a1f9e47259143cad4a69",
    "wire_schema": "29b9e10d86184e65fa36a087cd4091b5c347c2b4f98a29c1a08bff5112c5dfcb",
    "semantic_schema": "ebab3c911974df22279e0e1f9e4f8db0fb9b85553177aa3cec3868fb42be57e9",
}
__all__ = ["METHOD", "POLICY", "PRESENTATION", "PoetryAAValidationError",
           "contract", "present_text", "render_prompt", "wire_schema", "validate_response_bytes"]


class PoetryAAValidationError(HBQError):
    """A fixed failure code; messages never echo supplied poem/response text."""

    def __init__(self, failure_type: str):
        self.failure_type = failure_type
        super().__init__("Poetry AA response rejected: " + failure_type)


def _reject(code: str) -> None:
    raise PoetryAAValidationError(code) from None


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _resources() -> dict[str, bytes]:
    # One captured read of each resource; all consumers in this call use it.
    try:
        paths = {
            "prompt": prompts_dir() / "judge" / "POETRY_AA_PUBLISHED_V3.md",
            "wire_schema": schema_dir() / "poetry-aa-v3-wire.schema.json",
            "semantic_schema": schema_dir() / "poetry-aa-v3-semantic.schema.json",
        }
        raw = {key: path.read_bytes() for key, path in paths.items()}
    except OSError:
        _reject("CONTRACT_RESOURCE_UNAVAILABLE")
    if any(_sha(data) != _PINS[key] for key, data in raw.items()):
        _reject("CONTRACT_RESOURCE_CHANGED")
    return raw


def _binding(raw: dict[str, bytes]) -> dict[str, Any]:
    return {"module_sha256": _sha(Path(__file__).read_bytes()),
            "resources": {key: {"sha256": _sha(data), "bytes": len(data)} for key, data in raw.items()}}


def contract() -> dict[str, Any]:
    """Return verified method/resource identity and its published attribution."""
    raw = _resources()
    return {"method": METHOD, "admission_policy": POLICY, "presentation_policy": PRESENTATION,
            "source": {"url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/",
                       "doi": "10.1038/s41597-025-06189-w",
                       "section": "Methods / Experimental procedure",
                       "question": "How aesthetically appealing is the poem?",
                       "scale": [1, 7], "endpoint_labels": {"1": "very low", "7": "very high"},
                       "intermediate_verbal_anchors_added": False},
            "human_procedure_reproduced": False, "scope": "presented three-line poetry",
            "binding": _binding(raw)}


def _text(raw: bytes, *, three_lines: bool = False) -> str:
    if type(raw) is not bytes:
        _reject("INPUT_TYPE")
    try:
        text = raw.decode("utf-8")
    except UnicodeError:
        _reject("INPUT_UTF8")
    if three_lines and len(text.splitlines()) != 3:
        _reject("PRESENTED_POEM_SCOPE")
    return text


def present_text(raw: bytes) -> bytes:
    """Explicit opt-in presentation transform; preserve internal line breaks.

    Decode UTF-8-sig, remove trailing Python string whitespace and encode UTF-8.
    Keep raw and presented hashes separately. Validation never calls this.
    """
    if type(raw) is not bytes:
        _reject("INPUT_TYPE")
    try:
        return raw.decode("utf-8-sig").rstrip().encode("utf-8")
    except UnicodeError:
        _reject("INPUT_UTF8")


def render_prompt(presented_poem: bytes, *, presented_context: bytes = b"") -> str:
    """Render the named prompt without silently transforming supplied sections."""
    raw = _resources()
    poem = _text(presented_poem, three_lines=True)
    context = _text(presented_context)
    return (raw["prompt"].decode("utf-8").rstrip() + "\n\n## Common task context\n\n"
            + context + "\n\n## Presented poem\n\n" + poem + "\n")


def wire_schema() -> dict[str, Any]:
    """Return a fresh provider-facing schema; not the local semantic schema.

    The fixed schema uses only type/properties/required/additionalProperties/
    enum/items. Returning it does not prove a provider will accept it.
    """
    return json.loads(_resources()["wire_schema"])


class _JSONIssue(ValueError):
    pass


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, child in pairs:
        if key in value:
            raise _JSONIssue("JSON_DUPLICATE_KEY")
        value[key] = child
    return value


def _finite(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise _JSONIssue("JSON_NONFINITE")
    return value


def _constant(text: str) -> None:
    raise _JSONIssue("JSON_NONFINITE")


def _parse(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        _reject("INPUT_TYPE")
    if not raw or len(raw) > MAX_RESPONSE_BYTES:
        _reject("RESPONSE_BYTE_BOUND")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                           parse_float=_finite, parse_constant=_constant)
    except _JSONIssue as exc:
        _reject(str(exc))
    except RecursionError:
        _reject("JSON_DEPTH")
    except (UnicodeError, ValueError):
        _reject("JSON_SYNTAX_OR_UTF8")
    if type(value) is not dict:
        _reject("RESPONSE_OBJECT_REQUIRED")
    return value


def validate_response_bytes(raw_response: bytes, presented_poem: bytes) -> dict[str, Any]:
    """Admit supplied original response bytes against exact presented poem bytes.

    This strict API does not repair, normalize, dispatch, retry, load ratings,
    verify a prompt/native receipt, or determine literary/human correctness.
    """
    raw = _resources()
    poem = _text(presented_poem, three_lines=True)
    value = _parse(raw_response)
    validator = Draft202012Validator(json.loads(raw["semantic_schema"]))
    if next(validator.iter_errors(value), None) is not None:
        _reject("SEMANTIC_SCHEMA")
    if value["status"] == "CANNOT_ASSESS":
        if not value["abstention_reason"].strip():
            _reject("BLANK_ABSTENTION_REASON")
    else:
        result = value["result"]
        if type(result["score"]) is not int or not result["rationale"].strip():
            _reject("SCORE_OR_RATIONALE")
        if any(not item.strip() for key in ("strengths", "limitations") for item in result[key]):
            _reject("BLANK_DESCRIPTION")
        for item in result["evidence"]:
            if not item["quote"].strip() or item["quote"] not in poem:
                _reject("EXACT_QUOTE")
            if not item["explanation"].strip():
                _reject("BLANK_EXPLANATION")
    return {"policy": POLICY, "method": METHOD, "status": "SEMANTICS_VALIDATED_ONLY",
            "assessment_status": value["status"], "response": value,
            "raw_response_sha256": _sha(raw_response), "presented_poem_sha256": _sha(presented_poem),
            "binding": _binding(raw), "scope": "supplied_bytes_only",
            "native_source_authenticated": False, "provider_execution_verified": False,
            "human_validity_established": False, "tools_off_verified": False}
