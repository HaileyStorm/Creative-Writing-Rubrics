"""Pinned poetry pilot response/quote validation; no provider or project imports."""
import hashlib
import json
from pathlib import Path

MANIFEST_SHA = "c2c0c9ea54d393ac267b4645c45eff620c94bd158d9d10e50296418d146322fa"
PLAN_SHA = "e5720bb2ac8071b25f2b692a56cf7d0ae860f8e4246d736aa9651d94713365f8"
SCHEMA_SHA = "68d66f6e833006114359248132c14837d9b75c4db4fc3cbca75a2a91aadd138d"
STATES = ("YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def strict_json(raw):
    require(type(raw) is bytes, "Original UTF-8 response bytes required")
    def pairs(items):
        value = {}
        for key, item in items:
            require(key not in value, "Duplicate JSON key")
            value[key] = item
        return value
    def bad_constant(value):
        raise ValueError("Nonfinite JSON constant: " + value)
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_constant)
        # Supported pilot/response shapes are shallow. Bound depth iteratively
        # before reserialization, independently of the interpreter's stack limit.
        pending = [(value, 0)]
        while pending:
            node, depth = pending.pop()
            if depth > 64:
                raise ValueError("JSON nesting depth unsupported")
            if type(node) is dict:
                pending.extend((child, depth + 1) for child in node.values())
            elif type(node) is list:
                pending.extend((child, depth + 1) for child in node)
        canonical(value)
    except UnicodeEncodeError as error:
        raise ValueError("Unpaired Unicode surrogate") from error
    except RecursionError as error:
        raise ValueError("JSON nesting depth unsupported") from error
    return value


def check_schema_subset(schema, value, path="$root"):
    """Only the exact frozen schema vocabulary is supported; unknown shapes fail."""
    require(type(schema) is dict, "Schema object required")
    kind = schema.get("type")
    if kind == "object":
        require(set(schema) == {"type", "properties", "required", "additionalProperties"}
                and schema["additionalProperties"] is False, "Unsupported object schema")
        properties, required = schema["properties"], schema["required"]
        require(type(properties) is dict and type(required) is list
                and len(required) == len(set(required)) and set(required) == set(properties), "Unsupported optional object shape")
        require(type(value) is dict and set(value) == set(properties), path + ": exact keys required")
        for key in properties:
            check_schema_subset(properties[key], value[key], path + "." + key)
    elif kind == "array":
        require(set(schema) == {"type", "items", "minItems", "maxItems"}, "Unsupported array schema")
        require(type(value) is list and schema["minItems"] <= len(value) <= schema["maxItems"], path + ": array length differs")
        for item in value:
            check_schema_subset(schema["items"], item, path + "[]")
    elif kind == "string":
        require(set(schema) in ({"type"}, {"type", "enum"}), "Unsupported string schema")
        require(type(value) is str, path + ": string required")
        require("enum" not in schema or value in schema["enum"], path + ": unknown verdict")
    else:
        raise ValueError("Unsupported schema type")


def load_pilot(stage):
    """Read exactly the six frozen revision-02 files, never imports its source."""
    stage = Path(stage)
    manifest_raw = (stage / "MANIFEST.json").read_bytes()
    require(sha(manifest_raw) == MANIFEST_SHA, "Exact revision-02 manifest required")
    manifest = strict_json(manifest_raw)
    require(set(manifest["files"]) == {"CONTRACT.md", "prepare.py", "stimuli.json", "response-schema.json", "plan.json"}, "Frozen inventory differs")
    captured = {}
    for name, pin in manifest["files"].items():
        raw = (stage / name).read_bytes()
        require(pin == {"bytes": len(raw), "sha256": sha(raw)}, "Frozen file differs: " + name)
        captured[name] = raw
    plan = strict_json(captured["plan.json"])
    schema = strict_json(captured["response-schema.json"])
    stimuli = strict_json(captured["stimuli.json"])
    require(plan["revision"] == 2 and plan["provider_activation"] is False
            and len(plan["operations"]) == 32, "Frozen scope differs")
    return {"manifest_sha256": MANIFEST_SHA, "schema_sha256": sha(captured["response-schema.json"]),
            "plan_sha256": sha(captured["plan.json"]), "plan": plan, "schema": schema,
            "stimuli": stimuli}


def locations(text, quote):
    """All exact character offsets, including overlapping matches; no normalization."""
    require(type(quote) is str and bool(quote.strip()), "Empty/whitespace quotation")
    found, start = [], 0
    while True:
        start = text.find(quote, start)
        if start < 0:
            return found
        found.append({"start_character": start, "end_character": start + len(quote)})
        start += 1


def validate_response(pilot, ordinal, raw):
    require(type(ordinal) is int and 1 <= ordinal <= 32, "Exact planned ordinal required")
    require(raw is None or type(raw) is bytes, "Original response bytes or missing None required")
    require(sha(canonical(pilot["plan"])) == PLAN_SHA
            and sha(canonical(pilot["schema"])) == SCHEMA_SHA
            and sha(canonical(pilot["stimuli"])) == "756685981cd59ce58c5a4cffd6bd4c162e438b3500f3c428153237ee20775add",
            "Captured pilot contents changed")
    require(pilot["plan_sha256"] == PLAN_SHA and pilot["schema_sha256"] == SCHEMA_SHA
            and pilot["manifest_sha256"] == MANIFEST_SHA, "Captured metadata binding changed")
    operation = pilot["plan"]["operations"][ordinal - 1]
    require(operation["ordinal"] == ordinal and operation["schema_sha256"] == pilot["schema_sha256"]
            and sha(operation["prompt"].encode("utf-8")) == operation["prompt_sha256"], "Operation binding differs")
    text = next(f for f in pilot["stimuli"]["families"] if f["id"] == operation["family"])[operation["variant"]]
    require(operation["prompt"].endswith("\n\nPOEM\n" + text), "Exact stimulus/prompt binding differs")
    result = {"ordinal": ordinal, "logical_id": operation["logical_id"],
              "plan_sha256": PLAN_SHA, "schema_sha256": SCHEMA_SHA,
              "prompt_sha256": operation["prompt_sha256"], "stimulus_sha256": sha(text.encode("utf-8")),
              "missing": raw is None, "response_sha256": None if raw is None else sha(raw),
              "literary_or_functional_claim_validation": "NOT_PERFORMED", "native_admission": "NOT_PERFORMED"}
    if raw is None:
        return {**result, "status": "MISSING", "response_shape_valid": None,
                "quote_evidence_valid": None, "leaf_results": None}
    try:
        response = strict_json(raw)
        check_schema_subset(pilot["schema"], response)
    except (ValueError, UnicodeDecodeError, TypeError) as error:
        return {**result, "status": "INVALID_RESPONSE", "response_shape_valid": False,
                "quote_evidence_valid": None, "leaf_results": None, "error": str(error)}
    leaves = {}
    for qid in pilot["plan"]["question_order"]:
        answer = response[qid]
        quotes = []
        for index, quote in enumerate(answer["evidence_quotes"]):
            try:
                matches = locations(text, quote)
                quotes.append({"quote_index": index, "exact_locations": matches,
                               "valid": bool(matches), "ambiguous_location": len(matches) > 1,
                               "error": None if matches else "Quotation absent from exact stimulus"})
            except ValueError as error:
                quotes.append({"quote_index": index, "exact_locations": [], "valid": False,
                               "ambiguous_location": False, "error": str(error)})
        leaves[qid] = {"verdict": answer["verdict"], "explanation": answer["explanation"],
                       "explanation_empty": not bool(answer["explanation"].strip()),
                       "quotes": quotes, "quote_evidence_valid": all(q["valid"] for q in quotes)}
    valid = all(v["quote_evidence_valid"] for v in leaves.values())
    return {**result, "status": "VALID_SHAPE_AND_QUOTES" if valid else "INVALID_EVIDENCE",
            "response_shape_valid": True, "quote_evidence_valid": valid, "leaf_results": leaves}
