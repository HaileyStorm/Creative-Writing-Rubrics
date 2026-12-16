"""Optional direct story-coherence judgment using a caller-supplied evaluator.

This does not contact a provider itself or change canonical CWR scores.
"""
from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal, DecimalException
import hashlib
import json
from typing import Any

from .paths import examples_dir

POLICY = "experimental_direct_story_coherence_v1"


class CoherenceResponseError(ValueError):
    """The evaluator returned invalid direct-coherence response bytes."""


def prepare(title: str, story: str) -> tuple[bytes, bytes]:
    """Render the studied prompt and its schema, without making a model call."""
    if not isinstance(title, str) or not isinstance(story, str) or not title.strip() or not story.strip():
        raise ValueError("title and story must be nonempty strings")
    root = examples_dir() / "direct-story-coherence"
    instruction = (root / "instruction.txt").read_bytes().decode("utf-8")
    payload = json.dumps({"title_or_condition": title.rstrip(), "story": story.rstrip()},
                         ensure_ascii=False, separators=(",", ":"))
    return (instruction + payload + "\n").encode("utf-8"), (root / "schema.json").read_bytes()


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def _invalid_constant(_: str) -> None:
    raise ValueError("non-finite number")


def evaluate(title: str, story: str, evaluator: Callable[[bytes, bytes], bytes]) -> dict[str, Any]:
    """Call evaluator once and validate its UTF-8 JSON; never retry a failure."""
    prompt, schema = prepare(title, story)
    response = evaluator(prompt, schema)
    if not isinstance(response, bytes):
        raise CoherenceResponseError("Evaluator must return UTF-8 JSON bytes")
    try:
        value = json.loads(response.decode("utf-8"), object_pairs_hook=_unique_object,
                           parse_float=Decimal, parse_constant=_invalid_constant)
        if type(value) is not dict or set(value) != {"coherence"}:
            raise ValueError("expected only coherence")
        score = value["coherence"]
        if score is not None:
            if type(score) not in (int, Decimal) or not 0 <= score <= 100 or score != int(score):
                raise ValueError("coherence must be null or an exact integer from 0 to 100")
            score = int(score)
    except (UnicodeError, ValueError, TypeError, RecursionError, DecimalException, OverflowError):
        raise CoherenceResponseError("Evaluator response is not valid direct-coherence JSON") from None
    return {"policy": POLICY, "coherence": score,
            "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
            "schema_sha256": hashlib.sha256(schema).hexdigest(),
            "response_sha256": hashlib.sha256(response).hexdigest()}
