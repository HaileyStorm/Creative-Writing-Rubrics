"""Whole-poem adaptation of the published aesthetic-appeal question.

This is a supplied-response contract, not a model call or human validation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from . import poetry_aa_v3 as v3

METHOD = "poetry_aa_whole_poem_question_endpoints_v4"
POLICY = "supplied_poetry_AA_whole_poem_v4_admission_v1"
PRESENTATION = v3.PRESENTATION
PoetryAAValidationError = v3.PoetryAAValidationError
_V3_SHA256 = "48ec37967d4ae12c577b9fd213f4f2b19e21dabc6dd0a90485f3224da9eb7ade"
__all__ = ["METHOD", "POLICY", "PRESENTATION", "PoetryAAValidationError",
           "contract", "present_text", "render_prompt", "wire_schema", "validate_response_bytes"]


def _resources() -> dict[str, bytes]:
    try:
        digest = hashlib.sha256(Path(v3.__file__).read_bytes()).hexdigest()
    except OSError:
        v3._reject("CONTRACT_RESOURCE_UNAVAILABLE")
    if digest != _V3_SHA256:
        v3._reject("CONTRACT_RESOURCE_CHANGED")
    return v3._resources()


def _schema(raw: dict[str, bytes], kind: str) -> dict[str, Any]:
    value = json.loads(raw[kind])
    method = value["properties"]["result"]["properties"]["method"]
    if kind == "wire_schema":
        method["enum"] = [METHOD]
    else:
        method["const"] = METHOD
    return value


def _binding(raw: dict[str, bytes]) -> dict[str, Any]:
    return {"module_sha256": v3._sha(Path(__file__).read_bytes()),
            "v3_dependency": v3._binding(raw)}


def _poem(raw: bytes) -> str:
    text = v3._text(raw)
    if not text.strip():
        v3._reject("PRESENTED_POEM_SCOPE")
    return text


def contract() -> dict[str, Any]:
    raw = _resources()
    source = v3.contract()["source"]
    return {"method": METHOD, "admission_policy": POLICY,
            "presentation_policy": PRESENTATION, "source": source,
            "human_procedure_reproduced": False, "scope": "whole presented poem",
            "binding": _binding(raw)}


def present_text(raw: bytes) -> bytes:
    _resources()
    return v3.present_text(raw)


def render_prompt(presented_poem: bytes, *, presented_context: bytes = b"") -> str:
    raw = _resources()
    poem, context = _poem(presented_poem), v3._text(presented_context)
    prompt = raw["prompt"].decode("utf-8")
    prompt = prompt.replace("Published AA question and endpoints: poetry comparator v3",
                            "Whole-poem AA question and endpoints: poetry comparator v4")
    prompt = prompt.replace(v3.METHOD, METHOD)
    return (prompt.rstrip() + "\n\n## Common task context\n\n" + context
            + "\n\n## Presented poem\n\n" + poem + "\n")


def wire_schema() -> dict[str, Any]:
    return _schema(_resources(), "wire_schema")


def validate_response_bytes(raw_response: bytes, presented_poem: bytes) -> dict[str, Any]:
    raw = _resources()
    poem, value = _poem(presented_poem), v3._parse(raw_response)
    if next(Draft202012Validator(_schema(raw, "semantic_schema")).iter_errors(value), None) is not None:
        v3._reject("SEMANTIC_SCHEMA")
    if value["status"] == "CANNOT_ASSESS":
        if not value["abstention_reason"].strip():
            v3._reject("BLANK_ABSTENTION_REASON")
    else:
        result = value["result"]
        if type(result["score"]) is not int or not result["rationale"].strip():
            v3._reject("SCORE_OR_RATIONALE")
        if any(not item.strip() for key in ("strengths", "limitations") for item in result[key]):
            v3._reject("BLANK_DESCRIPTION")
        for item in result["evidence"]:
            if not item["quote"].strip() or item["quote"] not in poem:
                v3._reject("EXACT_QUOTE")
            if not item["explanation"].strip():
                v3._reject("BLANK_EXPLANATION")
    return {"policy": POLICY, "method": METHOD, "status": "SEMANTICS_VALIDATED_ONLY",
            "assessment_status": value["status"], "response": value,
            "raw_response_sha256": v3._sha(raw_response), "presented_poem_sha256": v3._sha(presented_poem),
            "binding": _binding(raw), "scope": "supplied_bytes_only",
            "native_source_authenticated": False, "provider_execution_verified": False,
            "human_validity_established": False, "tools_off_verified": False}
