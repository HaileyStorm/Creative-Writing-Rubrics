"""Bind P5 feedback targets to the previously selected blind later readings."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from repeat_orders import read

DEVELOPMENT = Path(__file__).resolve().parents[1] / "cwr-ai-revision-utility-p5-v1"
PINS = {
    "originals": "ce93d077f0543466f2bf602b3b2801496590a70fbc1fd2c8a61b621d157bf2a2",
    "feedback": "6bfa5d37bb749760fcf55fc7bc8815d251ff3c76ce99e549ce5c55f693c3e412",
    "revisions": "3785df7cd277d4a36b91af24f956e9bde9bc2c229c89d4dffc68f9142c48b162",
}
ADMITTED = "baac74c2b52433061b5df46bd834b5dd0b48b6734a08df0e4a2bf63d82829078"
SELECTION = "485003577f923f57df0f4c11ec95e9020a84bdf8a59c10b5ebf6036c9f33d67f"
ARMS = {"unchanged_original": "original", "strong_generic_feedback_revision": "generic",
        "cwr_feedback_revision": "cwr"}


def digest(text):
    return sha256(text.encode("utf8")).hexdigest()


def analyze(path):
    public = {k: read(DEVELOPMENT / (k+"-development.json"), v) for k, v in PINS.items()}
    originals = {r["root_id"]: r for r in public["originals"]["drafts"]}
    feedback = {(r["root_id"], r["method"]): r for r in public["feedback"]["feedbacks"]}
    revisions = {(r["root_id"], r["method"]): r for r in public["revisions"]["revisions"]}
    records = [x for x in read(path, ADMITTED) if x["request"]["repeat"] in (1, 2)]
    ids = [x["request"]["request_sha256"] for x in records]
    if (digest(json.dumps(ids, separators=(",", ":"))+"\n") != SELECTION
            or len(set(ids)) != 432 or len({x["native_thread_id"] for x in records}) != 432):
        raise ValueError("Later-cycle selection differs")
    banks, voice, compiled, roots = defaultdict(dict), {}, {}, {}
    for x in records:
        q = x["request"]
        if not (x["tools_off"] and x["native_and_semantic_admitted"] and q["endpoint"] == "sol"):
            raise ValueError("Unqualified request")
        if q["arm"] not in ("hbq", "preservation"):
            continue
        form, root, arm = q["form"], q["group_id"], ARMS[q["intervention"]]
        key = form, arm, q["repeat"]
        original = originals[root]
        if roots.setdefault(form, root) != root or original["form"] != form:
            raise ValueError("Root mismatch")
        h = digest(original["text"])
        candidate = h if arm == "original" else digest(revisions[root, arm]["text"])
        if q["arm"] == "preservation":
            if (key in voice or {s["role"]: s["sha256"] for s in q["sources"]}
                    != {"reference": h, "candidate": candidate}):
                raise ValueError("Preservation input mismatch")
            voice[key] = x["response"]["result"]
            continue
        if ([s["sha256"] for s in q["sources"]] != [candidate]
                or compiled.setdefault(form, q["compiled_sha256"]) != q["compiled_sha256"]):
            raise ValueError("Bank input mismatch")
        values = x["response"]["verdicts"]
        if [v["question_id"] for v in values] != q["question_ids"]:
            raise ValueError("Question order mismatch")
        for v in values:
            if v["question_id"] in banks[key]:
                raise ValueError("Duplicate question")
            banks[key][v["question_id"]] = v["verdict"]

    results = {}
    for form, n in (("story", 178), ("excerpt", 170), ("poem", 89)):
        root = roots[form]
        original = originals[root]["text"]
        issues = feedback[root, "cwr"]["issues"]
        targets = {k for issue in issues for k in issue["criterion_ids"]}
        quotes = {issue["quote"] for issue in issues}
        keys = [(form, a, t) for a in ARMS.values() for t in (1, 2)]
        questions = set(banks[keys[0]])
        if (len(questions) != n or not targets <= questions or not all(q and q in original for q in quotes)
                or any(banks[k].keys() != questions for k in keys)):
            raise ValueError("Incomplete feedback join")
        arms = {}
        for arm in ARMS.values():
            pair = [(form, arm, t) for t in (1, 2)]
            output = dict(target_states=Counter(banks[k][q] for k in pair for q in targets),
                          voice_scores=Counter(voice[k]["voice_preservation"] for k in pair),
                          defects=Counter(d["kind"]+":"+d["certainty"] for k in pair
                                          for d in voice[k]["introduced_defects"]))
            if arm != "original":
                revision = revisions[root, arm]
                if (revision["feedback_body_sha256"] != digest(feedback[root, arm]["feedback_body"])
                        or revision["original_text_sha256"] != digest(original)
                        or revision["revision_text_sha256"] != digest(revision["text"])
                        or revision["strict_native_execution_admitted"] != (form != "excerpt" or arm != "generic")):
                    raise ValueError("Feedback lineage mismatch")
                output["cwr_quotes_absent"] = sum(q not in revision["text"] for q in quotes)
                output["changes_from_original"] = Counter(
                    banks[form, "original", t][q]+"->"+banks[form, arm, t][q]
                    for t in (1, 2) for q in questions
                    if banks[form, "original", t][q] != banks[form, arm, t][q])
            arms[arm] = output
        results[form] = dict(criteria=n, cwr_targets=len(targets), cwr_quotes=len(quotes),
                             invariant_across_versions_and_cycles=sum(
                                 len({banks[k][q] for k in keys}) == 1 for q in questions),
                             generic_exception=form == "excerpt", arms=arms)
    return dict(forms=results, admitted_sha256=ADMITTED, selection_sha256=SELECTION, public=PINS)


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1]), indent=2, sort_keys=True))
