"""One composed invented-response acceptance check; no historical outputs or labels."""
import argparse
import copy
import json
from pathlib import Path
from validate_response import load_pilot, validate_response, check_schema_subset, STATES


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", required=True, type=Path)
    args = parser.parse_args()
    pilot = load_pilot(args.pilot)
    ordinal = next(r["ordinal"] for r in pilot["plan"]["operations"]
                   if r["family"] == "f01" and r["variant"] == "a")
    qids = pilot["plan"]["question_order"]
    response = {qid: {"verdict": STATES[i], "evidence_quotes": ["We wait."],
                      "explanation": ""} for i, qid in enumerate(qids)}
    def encode(value):
        return json.dumps(value).encode()
    observed = set()
    for state in STATES:
        response[qids[0]]["verdict"] = state
        result = validate_response(pilot, ordinal, encode(response))
        require(result["status"] == "VALID_SHAPE_AND_QUOTES", "Invented response rejected")
        for leaf in result["leaf_results"].values():
            require(len(leaf["quotes"][0]["exact_locations"]) == 2
                    and leaf["quotes"][0]["ambiguous_location"]
                    and leaf["explanation_empty"], "Ambiguity/empty explanation lost")
        observed.add(result["leaf_results"][qids[0]]["verdict"])
    require(observed == set(STATES), "Native states changed")
    require(validate_response(pilot, ordinal, None)["status"] == "MISSING", "Missing imputed")
    invalid_shapes = [b"", b"null", b"[]", b"{\"x\":1,\"x\":2}", b"{\"x\":NaN}", b"\xff"]
    altered = copy.deepcopy(response); altered[qids[0]]["verdict"] = True
    invalid_shapes.append(encode(altered))
    altered = copy.deepcopy(response); altered[qids[0]]["verdict"] = "UNKNOWN"
    invalid_shapes.append(encode(altered))
    altered = copy.deepcopy(response); altered[qids[0]]["extra"] = "ignored?"
    invalid_shapes.append(encode(altered))
    altered = copy.deepcopy(response); del altered[qids[1]]
    invalid_shapes.append(encode(altered))
    altered = copy.deepcopy(response); altered[qids[0]]["evidence_quotes"] = []
    invalid_shapes.append(encode(altered))
    altered = copy.deepcopy(response); altered[qids[0]]["explanation"] = "\ud800"
    invalid_shapes.append(encode(altered))
    for raw in invalid_shapes:
        require(validate_response(pilot, ordinal, raw)["status"] == "INVALID_RESPONSE", "Invalid shape accepted")
    deep = b"[" * 5000 + b"0" + b"]" * 5000
    rejected = validate_response(pilot, ordinal, deep)
    require(rejected["status"] == "INVALID_RESPONSE" and rejected["error"] == "JSON nesting depth unsupported",
            "Deep malformed response escaped structured rejection")
    for key in ("plan_sha256", "schema_sha256", "manifest_sha256"):
        changed = copy.deepcopy(pilot); changed[key] = "0" * 64
        try:
            validate_response(changed, ordinal, encode(response))
        except ValueError:
            pass
        else:
            raise AssertionError("Forged metadata digest accepted: " + key)
    for bad_quote in ("", "   ", "The kettle clicks.", "We wait", "The latch clicks. We wait."):
        # A proper exact substring is legal, so the shortened real quote stays valid.
        altered = copy.deepcopy(response); altered[qids[0]]["evidence_quotes"] = [bad_quote]
        result = validate_response(pilot, ordinal, encode(altered))
        expected = "VALID_SHAPE_AND_QUOTES" if bad_quote == "We wait" else "INVALID_EVIDENCE"
        require(result["status"] == expected, "Exact quotation policy differs")
        require(result["leaf_results"][qids[0]]["verdict"] == response[qids[0]]["verdict"], "Invalid evidence rewrote verdict")
    changed = copy.deepcopy(pilot); changed["plan"]["operations"][ordinal - 1]["prompt"] += "changed"
    try:
        validate_response(changed, ordinal, encode(response))
    except ValueError:
        pass
    else:
        raise AssertionError("Mutated frozen prompt accepted")
    try:
        check_schema_subset({"type": "integer"}, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("Unknown schema vocabulary accepted")
    print(json.dumps({"status": "PASS", "scope": "Invented responses against exact new AI-authored pilot text",
                      "all_four_states_preserved": True, "missing_preserved": True,
                      "all_quote_locations_preserved": True, "invalid_shapes_rejected": len(invalid_shapes),
                      "invalid_evidence_not_repaired": True, "captured_prompt_drift_rejected": True,
                      "deep_json_rejected_structurally": True, "forged_metadata_digests_rejected": True,
                      "provider_calls": 0, "human_target_records_opened": False}))


if __name__ == "__main__":
    main()
