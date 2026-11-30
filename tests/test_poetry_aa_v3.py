"""Explicit provider-free acceptance using invented poem and response bytes."""
from pathlib import Path
import hashlib
import json

import pytest
from jsonschema import Draft202012Validator

from hbqrs import poetry_aa_v3 as aa

ROOT = Path(__file__).resolve().parents[1]
POEM = b"An invented lantern waits.\nA paper river turns.\nThe empty cup cools."


@pytest.fixture(autouse=True)
def resources(monkeypatch):
    monkeypatch.setattr(aa, "prompts_dir", lambda: ROOT / "prompts")
    monkeypatch.setattr(aa, "schema_dir", lambda: ROOT / "schema")


def answer():
    return {"status": "SCORED", "result": {"method": aa.METHOD, "score": 4,
        "rationale": "Invented fixture rationale.", "strengths": [], "limitations": [],
        "evidence": [{"quote": "invented lantern", "explanation": "An explicit invented image."}]},
        "abstention_reason": None}


def encoded(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


def reject(code, raw, poem=POEM):
    with pytest.raises(aa.PoetryAAValidationError) as caught:
        aa.validate_response_bytes(raw, poem)
    assert caught.value.failure_type == code
    assert "invented lantern" not in str(caught.value)
    assert caught.value.__suppress_context__


def test_contract_wire_inventory_closed_objects_and_fresh_return():
    contract = aa.contract()
    assert contract["method"] == aa.METHOD
    assert contract["source"]["question"] == "How aesthetically appealing is the poem?"
    wire = aa.wire_schema()
    allowed = {"type", "properties", "required", "additionalProperties", "enum", "items"}
    observed = set()
    def visit(node):
        observed.update(node)
        assert set(node) <= allowed
        if "object" in node.get("type", []):
            assert node["additionalProperties"] is False
            assert set(node["required"]) == set(node["properties"])
        for child in node.get("properties", {}).values():
            visit(child)
        if "items" in node:
            visit(node["items"])
    visit(wire)
    assert observed == allowed
    Draft202012Validator.check_schema(wire)
    wire["properties"]["status"]["enum"].append("INVENTED")
    assert "INVENTED" not in aa.wire_schema()["properties"]["status"]["enum"]


def test_explicit_presentation_exact_rendering_and_no_validation_normalization():
    raw = b"\xef\xbb\xbf" + POEM.replace(b"\n", b"\r\n") + b"  \r\n"
    presented = aa.present_text(raw)
    assert presented == POEM.replace(b"\n", b"\r\n")
    context = b"An invented context.\r\nInternal line breaks remain."
    prompt = aa.render_prompt(presented, presented_context=context)
    assert ("## Common task context\n\n" + context.decode()
            + "\n\n## Presented poem\n\n" + presented.decode() + "\n") in prompt
    value = answer()
    value["result"]["evidence"][0]["quote"] = "waits.\nA paper"
    reject("EXACT_QUOTE", encoded(value), presented)
    reject("PRESENTED_POEM_SCOPE", encoded(answer()), b"one line")


def test_scored_and_abstained_supplied_bytes_have_hashes_without_provenance_claims():
    raw = encoded(answer()).replace(b", ", b",\r\n ")
    receipt = aa.validate_response_bytes(raw, POEM)
    assert receipt["assessment_status"] == "SCORED"
    assert receipt["raw_response_sha256"] == hashlib.sha256(raw).hexdigest()
    assert receipt["presented_poem_sha256"] == hashlib.sha256(POEM).hexdigest()
    assert receipt["policy"] == "supplied_poetry_AA_v3_admission_v1"
    assert all(receipt[key] is False for key in ("native_source_authenticated", "provider_execution_verified",
                                               "human_validity_established", "tools_off_verified"))
    abstain = {"status": "CANNOT_ASSESS", "result": None, "abstention_reason": "Insufficient supplied material."}
    assert aa.validate_response_bytes(encoded(abstain), POEM)["response"] == abstain


def test_wire_acceptance_does_not_replace_complete_local_semantic_admission():
    wire = Draft202012Validator(aa.wire_schema())
    invalid = [
        {"status": "SCORED", "result": None, "abstention_reason": None},
        {"status": "CANNOT_ASSESS", "result": None, "abstention_reason": " "},
    ]
    for change in ("score", "quotes", "strengths", "abstention", "rationale", "method"):
        value = answer()
        if change == "score": value["result"]["score"] = 8
        if change == "quotes": value["result"]["evidence"] = []
        if change == "strengths": value["result"]["strengths"] = ["x"] * 5
        if change == "abstention": value["abstention_reason"] = "unexpected"
        if change == "rationale": value["result"]["rationale"] = " "
        if change == "method": value["result"]["method"] = "poetry_aa_published_question_endpoints_v2"
        invalid.append(value)
    assert wire.is_valid(invalid[0])
    for value in invalid:
        with pytest.raises(aa.PoetryAAValidationError):
            aa.validate_response_bytes(encoded(value), POEM)


def test_strict_original_JSON_and_typed_sanitized_rejections():
    reject("JSON_DUPLICATE_KEY", b'{"status":"CANNOT_ASSESS",' + encoded(answer())[1:])
    for token in (b"NaN", b"Infinity", b"1e999"):
        reject("JSON_NONFINITE", b'{"score":' + token + b'}')
    reject("JSON_DEPTH", b'[' * 50000 + b'0' + b']' * 50000)
    reject("JSON_SYNTAX_OR_UTF8", b'\xff')
    reject("RESPONSE_OBJECT_REQUIRED", b'[]')
    reject("INPUT_TYPE", answer())


def test_resource_changes_reject_without_silent_contract_rebinding(tmp_path, monkeypatch):
    root = tmp_path / "schema"
    root.mkdir()
    for name in ("poetry-aa-v3-wire.schema.json", "poetry-aa-v3-semantic.schema.json"):
        (root / name).write_bytes((ROOT / "schema" / name).read_bytes())
    (root / "poetry-aa-v3-wire.schema.json").write_bytes(b'{"type":"object"}')
    monkeypatch.setattr(aa, "schema_dir", lambda: root)
    reject("CONTRACT_RESOURCE_CHANGED", encoded(answer()))
