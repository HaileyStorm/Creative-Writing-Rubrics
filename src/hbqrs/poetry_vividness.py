"""Opt-in direct poetry imagery-vividness evaluation.

The caller owns the evaluator and its transport, permissions, and provenance.
This module does not retry, authenticate responses, or modify CWR scores.
"""
from __future__ import annotations

from collections.abc import Callable
import hashlib
import json
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError

from hbqrs.paths import examples_dir

POLICY = "experimental_direct_poetry_vividness_v1"


class VividnessResponseError(ValueError):
    """A supplied response does not match the direct-vividness schema."""


def prepare(title: str, poem: str) -> tuple[bytes, bytes]:
    """Return the studied UTF-8 prompt and JSON schema as immutable bytes."""
    if not isinstance(title, str) or not isinstance(poem, str) or not title.strip() or not poem.strip():
        raise ValueError("title and poem must be nonempty strings")
    root = examples_dir() / "poetry-vividness-direct"
    instruction = (root / "instruction.txt").read_bytes().decode("utf-8")
    payload = json.dumps({"title": title, "poem": poem.rstrip()}, ensure_ascii=False, separators=(",", ":"))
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


def evaluate(title: str, poem: str, evaluator: Callable[[bytes, bytes], bytes]) -> dict[str, Any]:
    """Call ``evaluator`` once with prompt and schema bytes; validate its JSON bytes.

    Returned hashes identify the local bytes only. They do not establish what a
    remote model received, the model or account used, or response authenticity.
    Evaluator errors propagate; this function does not retry failed calls.
    """
    prompt, schema_bytes = prepare(title, poem)
    response = evaluator(prompt, schema_bytes)
    if not isinstance(response, bytes):
        raise VividnessResponseError("Evaluator must return UTF-8 JSON bytes")
    try:
        schema = json.loads(schema_bytes.decode("utf-8"))
        value = json.loads(response.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
        Draft202012Validator(schema).validate(value)
    except (UnicodeError, ValueError, TypeError, RecursionError, ValidationError):
        raise VividnessResponseError("Evaluator response is not valid direct-vividness JSON") from None
    score = value["vividness"]
    return {
        "policy": POLICY,
        "vividness": None if score is None else int(score),
        "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
        "schema_sha256": hashlib.sha256(schema_bytes).hexdigest(),
        "response_sha256": hashlib.sha256(response).hexdigest(),
    }
