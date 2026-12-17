"""Opt-in direct poetry imagery-vividness evaluation.

The caller owns the evaluator and its transport, permissions, and provenance.
This module does not retry, authenticate responses, or modify CWR scores.
"""
from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal, DecimalException
import hashlib
import json
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from hbqrs.paths import examples_dir

LEGACY_POLICY = "experimental_direct_poetry_vividness_v1"
POLICY = "experimental_direct_poetry_vividness_v2"


class VividnessResponseError(ValueError):
    """A supplied response does not match the direct-vividness schema."""


def prepare(title: str | None, poem: str, *, context: str | None = None) -> tuple[bytes, bytes]:
    """Return the studied UTF-8 prompt and JSON schema as immutable bytes."""
    if title is not None and (not isinstance(title, str) or not title.strip()):
        raise ValueError("title must be a nonempty string or None")
    if not isinstance(poem, str) or not poem.strip():
        raise ValueError("poem must be a nonempty string")
    if context is not None and (not isinstance(context, str) or not context.strip()):
        raise ValueError("context must be a nonempty string or None")
    root = examples_dir() / "poetry-vividness-direct"
    instruction = (root / "instruction.txt").read_bytes().decode("utf-8")
    fields = {"title": title, "poem": poem.rstrip()}
    if context is not None:
        fields["context"] = context.rstrip()
    payload = json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
    prompt = (instruction + payload + "\n").encode("utf-8")
    return prompt, (root / "schema.json").read_bytes()


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _invalid_constant(_: str) -> None:
    raise ValueError("non-finite JSON number")


def evaluate(
    title: str | None, poem: str, evaluator: Callable[[bytes, bytes], bytes], *, context: str | None = None,
    response_policy: str = POLICY,
) -> dict[str, Any]:
    """Call ``evaluator`` once with prompt and schema bytes; validate its JSON bytes.

    Returned hashes identify the local bytes only. They do not establish what a
    remote model received, the model or account used, or response authenticity.
    Evaluator errors propagate; this function does not retry failed calls.
    V2 admits numeric scores by their exact JSON value. V1 retains historical
    floating-point parsing for explicitly requested replay.
    """
    if response_policy not in {POLICY, LEGACY_POLICY}:
        raise ValueError("Unknown poetry-vividness response policy")
    prompt, schema_bytes = prepare(title, poem, context=context)
    response = evaluator(prompt, schema_bytes)
    if not isinstance(response, bytes):
        raise VividnessResponseError("Evaluator must return UTF-8 JSON bytes")
    try:
        schema = json.loads(schema_bytes.decode("utf-8"))
        options = {"object_pairs_hook": _unique_object, "parse_constant": _invalid_constant}
        if response_policy == POLICY:
            options["parse_float"] = Decimal
        value = json.loads(response.decode("utf-8"), **options)
        if response_policy == POLICY and isinstance(value, dict) and isinstance(value.get("vividness"), Decimal):
            number = value["vividness"]
            if not number.is_finite() or number not in tuple(Decimal(i) for i in range(1, 8)):
                raise ValueError("vividness must be an exact integer from 1 to 7")
            value["vividness"] = int(number)
        Draft202012Validator(schema).validate(value)
    except (UnicodeError, ValueError, TypeError, RecursionError, DecimalException, ValidationError):
        raise VividnessResponseError("Evaluator response is not valid direct-vividness JSON") from None
    score = value["vividness"]
    return {
        "policy": response_policy,
        "vividness": None if score is None else int(score),
        "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
        "schema_sha256": hashlib.sha256(schema_bytes).hexdigest(),
        "response_sha256": hashlib.sha256(response).hexdigest(),
    }
