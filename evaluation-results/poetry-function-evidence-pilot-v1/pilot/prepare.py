"""Freeze a new synthetic diagnostic. No model, network, native or research-data imports."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

REGISTRY_SHA = "ea3a62183cae49b9d56f2254ed852d8139de369e38101a17f7fc31e8e0bba206"
SEED = "poetry-observation-function-pilot-v1-20261203"
QUESTIONS = {
    "form.poetry.general_poetry.sound": "Are rhyme, consonance, assonance, alliteration, echo, and silence used purposefully where present?",
    "form.poetry.general_poetry.rhythm": "Does rhythm create expectation, emphasis, mood, or movement appropriate to the selected style?",
    "form.poetry.general_poetry.lineation": "Where lines are used, do line breaks alter emphasis, rhythm, syntax, image, ambiguity, or pace?",
}
FAMILIES = [
    {"id": "f01", "role": "recurrence and closure presentation", "control": False,
     "a": "The latch clicks.\nWe wait.\nThe clock clicks.\nWe wait.\nHer key turns once.\nThe room exhales.",
     "b": "The latch\nclicks. We wait. The clock\nclicks. We wait. Her key\nturns once. The room exhales.",
     "hypothesis": "Lexical recurrence is identical; any functional distinction must concern its presentation or a supported reading, not a new sound pattern."},
    {"id": "f02", "role": "delayed syntactic completion", "control": False,
     "a": "I carry the box\npast the room\nwhere he taught me\nto leave things open.",
     "b": "I carry\nthe box past the room where\nhe taught me to leave\nthings open.",
     "hypothesis": "Different break locations invite different emphasis; neither form is designated better and biographical intent is not supplied."},
    {"id": "f03", "role": "quietness control", "control": True,
     "a": "One cup\nis still warm.\nShe moves the other\ninto the cupboard.",
     "b": "One cup is still\nwarm. She moves\nthe other into\nthe cupboard.",
     "hypothesis": "Absence of conspicuous ornament does not force failure; neither grief nor a relationship history is a stated fact. A restrained effect may be a qualified reading."},
    {"id": "f04", "role": "ambiguity and uncertainty control", "control": True,
     "a": "After the visitor\nleaves,\nthe gate\nkeeps moving.",
     "b": "After\nthe visitor leaves, the gate keeps\nmoving.",
     "hypothesis": "The cause of movement is unstated. Wind, touch or symbolic continuation must not be asserted as supplied fact; ambiguity may remain functional or uncertain."},
]
COMMON = """Evaluate only the supplied AI-authored short poem as a complete short poem. No biography, audio, wider work or author-intent note is supplied. Do not give a total quality score.
Use the exact questions below. YES means the positive criterion is satisfied; NO means it is not satisfied on sufficient evidence; NOT_APPLICABLE means the criterion does not apply; CANNOT_ASSESS means the supplied evidence is insufficient to decide. Do not turn insufficient evidence into NO. Do not force an artistic effect merely because a question asks about one.
For each question give a native four-state verdict, one to three exact quotations from the poem, and a concise source-grounded explanation. A plausible interpretation may be qualified rather than asserted as fact. Return only the required JSON object.
"""
TREATMENT = """Evidence-inspection instruction: separate the observable device or presentation from your interpretation of what it does in this text. Recurrence establishes recurrence, not by itself purposeful function. Where a functional reading supports the verdict, connect it to the supplied text and allow relevant alternatives. Do not require announced author intent, conspicuous ornament, or a separate quotation proving intention. Controlled quietness and productive ambiguity may satisfy a criterion. Preserve native uncertainty and applicability; do not invent a function when none is established.
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def find(value, found):
    if isinstance(value, dict):
        if value.get("id") in QUESTIONS:
            found.setdefault(value["id"], []).append(value)
        for child in value.values():
            find(child, found)
    elif isinstance(value, list):
        for child in value:
            find(child, found)


def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    if path.read_bytes() != raw:
        raise ValueError("Readback differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    registry = args.registry.read_bytes()
    if sha(registry) != REGISTRY_SHA:
        raise ValueError("Reviewed public registry differs")
    found = {}
    find(json.loads(registry), found)
    for qid, text in QUESTIONS.items():
        if len(found.get(qid, [])) != 1 or found[qid][0]["text"] != text or found[qid][0]["pass_answer"] != "YES" or found[qid][0]["weight"] != 1.5:
            raise ValueError("Native criterion text/meaning/weight differs")
    for family in FAMILIES:
        if family["a"] == family["b"] or family["a"].split() != family["b"].split():
            raise ValueError("Matched variants must change line breaks only")
    answer = {"type": "object", "properties": {
        "verdict": {"type": "string", "enum": ["YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS"]},
        "evidence_quotes": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 3},
        "explanation": {"type": "string"}},
        "required": ["verdict", "evidence_quotes", "explanation"], "additionalProperties": False}
    schema = {"type": "object", "properties": {qid: answer for qid in QUESTIONS},
              "required": list(QUESTIONS), "additionalProperties": False}
    schema_raw = canonical(schema)
    contract_raw = (stage / "CONTRACT.md").read_bytes()
    blocks = [(f, v, r) for f in FAMILIES for v in ("a", "b") for r in (1, 2)]
    blocks.sort(key=lambda b: sha((SEED + ":" + b[0]["id"] + b[1] + ":" + str(b[2])).encode()))
    rows = []
    question_text = "\n".join(qid + ": " + text for qid, text in QUESTIONS.items())
    first_arms = []
    for block_index, (family, variant, repeat) in enumerate(blocks):
        arms = ("baseline", "candidate") if block_index % 2 == 0 else ("candidate", "baseline")
        first_arms.append(arms[0])
        for arm in arms:
            prompt = COMMON + (TREATMENT if arm == "candidate" else "") + "\nQUESTIONS\n" + question_text + "\n\nPOEM\n" + family[variant]
            rows.append({"ordinal": len(rows) + 1,
                         "logical_id": "poetry-function-v1/" + family["id"] + variant + "/r" + str(repeat) + "/" + arm,
                         "family": family["id"], "variant": variant, "repeat": repeat,
                         "arm": arm, "prompt": prompt, "prompt_sha256": sha(prompt.encode("utf-8")),
                         "schema_sha256": sha(schema_raw), "attempt": 1})
    if len(rows) != 32 or len({r["logical_id"] for r in rows}) != 32 or Counter(first_arms) != {"baseline": 8, "candidate": 8}:
        raise ValueError("Frozen plan geometry differs")
    if len({r["prompt_sha256"] for r in rows}) != 16:
        raise ValueError("Registered repeats must reuse their exact prompt")
    plan = {"schema": "poetry_function_evidence_prospective_pilot_v1", "revision": 2, "status": "PREPARATION_ONLY_NO_DISPATCH",
            "provider_activation": False, "human_labels_used": False, "live_study_inputs_used": False,
            "model": "gpt-6.1-sol", "effort": "high", "tools": "off", "retry_policy": "cwr_no_retry",
            "concurrency": 1, "planned_responses": 32, "leaf_slots_per_arm": 48, "total_leaf_slots": 96,
            "order_seed": SEED, "question_order": list(QUESTIONS),
            "native_registry_sha256": REGISTRY_SHA, "contract_sha256": sha(contract_raw),
            "primary_metric": "Any-unsupported-claim slot count over fixed48 opportunities; atomize ALL claims, preserve unknown bounds and claim coverage, and require matched-slot supported replacements for a positive package finding. See exact contract.",
            "interpretation": "Whole additive instruction package only; attention/diligence confounded. No unique causal effect of separation or human/aesthetic ground truth.",
            "canonical_production_prompt_replicated": False, "weights_or_defaults_changed": False,
            "grader_implementation_qualified": False, "operations": rows}
    files = {"stimuli.json": canonical({"origin": "New AI-authored pilot text; no external corpus or human labels", "families": FAMILIES}),
             "response-schema.json": schema_raw, "plan.json": canonical(plan)}
    for name in files:
        if (stage / name).exists():
            raise ValueError("Frozen output already exists")
    for name, raw in files.items():
        create(stage / name, raw)
    pins = {name: {"bytes": len(raw), "sha256": sha(raw)} for name, raw in files.items()}
    pins["CONTRACT.md"] = {"bytes": len(contract_raw), "sha256": sha(contract_raw)}
    source = Path(__file__).read_bytes()
    pins["prepare.py"] = {"bytes": len(source), "sha256": sha(source)}
    manifest = {"status": "PREPARATION_ONLY_NO_DISPATCH", "files": pins, "provider_calls": 0,
                "source_registry_sha256": REGISTRY_SHA, "native_adapter_qualified": False}
    create(stage / "MANIFEST.json", canonical(manifest))
    print(json.dumps({"status": "frozen_preparation", "responses": 32, "unique_prompts": 16,
                      "plan_sha256": sha(files["plan.json"]), "schema_sha256": sha(schema_raw),
                      "manifest_sha256": sha(canonical(manifest)), "provider_calls": 0}))


if __name__ == "__main__":
    main()
