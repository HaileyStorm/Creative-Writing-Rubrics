"""Experimental pairwise repetition-function comparison with a caller-supplied evaluator.

The comparison does not contact a provider or alter canonical CWR scores.
"""
from __future__ import annotations

from collections.abc import Callable
import hashlib
import json
from typing import Any

from .paths import examples_dir

POLICY = "experimental_direct_repetition_pair_v1"


class RepetitionPairResponseError(ValueError):
    """The evaluator returned invalid repetition-comparison response bytes."""


def prepare(passage_a: str, passage_b: str) -> tuple[bytes, bytes]:
    """Render the studied ordered comparison without making a model call."""
    if (not isinstance(passage_a, str) or not passage_a.strip() or
            not isinstance(passage_b, str) or not passage_b.strip()):
        raise ValueError("both passages must be nonempty strings")
    root = examples_dir() / "direct-repetition-pair"
    instruction = (root / "instruction.txt").read_bytes()
    schema = (root / "schema.json").read_bytes()
    prompt = instruction + b"\nPASSAGE A:\n" + passage_a.encode("utf-8") + b"\n\nPASSAGE B:\n" + passage_b.encode("utf-8") + b"\n"
    return prompt, schema


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def _invalid_constant(_: str) -> None:
    raise ValueError("non-finite number")


def evaluate(passage_a: str, passage_b: str,
             evaluator: Callable[[bytes, bytes], bytes]) -> dict[str, Any]:
    """Call the evaluator once and validate its response; never retry a failure."""
    prompt, schema = prepare(passage_a, passage_b)
    response = evaluator(prompt, schema)
    if not isinstance(response, bytes):
        raise RepetitionPairResponseError("Evaluator must return UTF-8 JSON bytes")
    try:
        value = json.loads(response.decode("utf-8"), object_pairs_hook=_unique_object,
                           parse_constant=_invalid_constant)
        if (type(value) is not dict or set(value) != {"choice", "reason"} or
                value["choice"] not in ("A", "B", "TIE", "CANNOT_ASSESS") or
                not isinstance(value["reason"], str)):
            raise ValueError("unexpected choice or reason")
    except (UnicodeError, ValueError, TypeError, RecursionError):
        raise RepetitionPairResponseError("Evaluator response is not valid repetition-comparison JSON") from None
    return {"policy": POLICY, "choice": value["choice"], "reason": value["reason"],
            "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
            "schema_sha256": hashlib.sha256(schema).hexdigest(),
            "response_sha256": hashlib.sha256(response).hexdigest()}
