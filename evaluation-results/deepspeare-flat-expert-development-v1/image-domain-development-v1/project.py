"""Retrospective image-domain projection; does not open expert references."""
import hashlib
import json
import argparse
from pathlib import Path

FREEZE_SHA = "8a2ff711a79f741c823de3dad475c19db4f39216b1afe3a0c17d9c7dd2fac3dd"
BUNDLE_SHA = "711ec8c63886bda119de68ac03eb202ffb2136eaa0200db17ac03de6eb15e704"


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("source hash mismatch: " + path.name)
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Retained private deepspeare-source directory")
    parser.add_argument("output", type=Path, help="New private projection file")
    args = parser.parse_args()
    root = args.source
    predictions = read(root / "prediction-freeze/predictions-94615.json", FREEZE_SHA)["cases"]
    compiled = read(root / "render-cwr-v2/compiled-bundle.json", BUNDLE_SHA)
    questions = {q["question"]["id"]: q["effective_weight"] for q in compiled["domain_questions"] if q["domain_id"] == "image"}
    if len(predictions) != 12 or len(questions) != 6:
        raise ValueError("unexpected original study geometry")
    result = []
    for i, prediction in enumerate(predictions, 1):
        case_dir = root / "serial-run/live-v1" / f"case-{i:03}"
        paths = json.loads((case_dir / "native-directories.json").read_bytes())
        completed = json.loads((case_dir / "cwr-completed.json").read_bytes())
        seal_info = completed["case_result_seal"]
        if seal_info["sha256"] != prediction["cwr"]["case_seal_sha256"]:
            raise ValueError("case seal mismatch")
        seal = read(Path(paths["cwr"]) / seal_info["path"], seal_info["sha256"])
        if seal["story"]["sha256"] != prediction["text_sha256"]:
            raise ValueError("artifact mismatch")
        score_info = seal["files"]["score"]
        score = read(Path(paths["cwr"]) / score_info["path"], score_info["sha256"])
        domain = next(d for d in score["domains"] if d["domain_id"] == "image")
        saved = {q["question_id"]: q["verdict"] for q in domain["questions"]}
        expected = {qid: prediction["cwr"]["verdict_states"][qid] for qid in questions}
        if saved != expected or not domain["active"] or domain["nominal_points"] != 18.0:
            raise ValueError("image domain differs from retained freeze")
        # Use exact compiled weights to check the original domain calculations.
        applicable = sum(w for q, w in questions.items() if saved[q] != "NOT_APPLICABLE")
        assessed = sum(w for q, w in questions.items() if saved[q] in ("YES", "NO"))
        yes = sum(w for q, w in questions.items() if saved[q] == "YES")
        if not assessed or not applicable:
            raise ValueError("no usable image-domain support")
        if round(assessed / applicable, 4) != domain["coverage"]:
            raise ValueError("coverage does not reproduce")
        if round(18 * yes / assessed, 4) != domain["score"]["observed"]:
            raise ValueError("score does not reproduce")
        result.append({"text_sha256": prediction["text_sha256"],
                       "field_sha256": prediction["field_sha256"],
                       "tsv_line_1_based": prediction["tsv_line_1_based"],
                       "source_condition": prediction["source_condition"],
                       "coverage": domain["coverage"],
                       "eligible": assessed / applicable >= 0.88,
                       "image_observed": domain["score"]["observed"],
                       "direct": prediction["direct"]["scores"]})
    output = {"policy": "image_domain_retrospective_v1", "input": FREEZE_SHA,
              "compiled": BUNDLE_SHA, "coverage_threshold": 0.88, "cases": result}
    raw = (json.dumps(output, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(raw)
    print("Frozen 12 image-domain projections; eligible:", sum(c["eligible"] for c in result))
    print("sha256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
