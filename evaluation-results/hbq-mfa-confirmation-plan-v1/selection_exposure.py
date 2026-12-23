"""Reconcile the later selected comparison with the original blinded MFA design."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PINS = {
    "partition.py": "3eb6213c57f0db8c3b4f12600c2bef9cf33865e75edbfdbed07a3b8fc372baff",
    "project.py": "e3a0204594893b0b7886c08918673d59aab77c6cd47ad4d1878b9b217c9c23f4",
    "selected-preference-aggregate-v1.json": "bfdb59f93c4919eb382fc12a2faed97d5fe186e53d2ddb0153d8d493762b4675",
    "exposure-audit-003.json": "4bf6eb2a3687870cb8bb7460acb701d1917b4e445cdd4db90c2f1129eac3cabc",
    "private-membership.json": "202ec58ddc0e4cb103bbb62b31c250d92bd8d53bdee84d73f52d4bd1dc0cda6e",
}
SEAL = {
    "private_metadata_file_sha256": "ba0b418384d55af5b3b97ca40acc67e82f71eebff3fc22d0011196d5870e600a",
    "summary_file_sha256": "5a224007e7c7b264c464c47de0d8c8a1c529dc3913b5c32510fa2dd46373ed94",
    "source_recipe_file_sha256": "74acddc9ac4c60d0ad813046ef33191e880365a3460c0e356475daf5a04abc77",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, pin=None):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == (pin or PINS[path.name]), "Changed input: "+path.name)
    return raw


def reconcile(root, predictions):
    checked(HERE/"partition.py")
    checked(HERE.parent/"hbq-mfa-metadata-seal-v2/project.py")
    api = runpy.run_path(str(HERE/"partition.py"))
    canonical, sha, design = (api[k] for k in ("canonical","sha","design"))
    metadata, pins = api["load_inputs"](root.parent/"mfa-sealed-metadata/full-reference-run-002")
    require(all(pins[k] == v for k,v in SEAL.items()), "Seal changed")
    old = json.loads(checked(root/"exposure-audit-003.json"))
    original = checked(root/"partition-candidate-002/private-membership.json")
    _, ledger = design(metadata, exposure={k:old[k] for k in ("target_hashes","text_hashes","audit_complete")})
    require(canonical(ledger) == original, "Earlier design no longer reproduces")
    published = json.loads(checked(HERE.parent/"hbq-mfa-selected-preference-development-v1/selected-preference-aggregate-v1.json"))
    selection = json.loads(checked(root/"conditional-benchmark-frozen-001/selection.json",published["selection_sha256"]))
    pred = json.loads(checked(predictions,published["prediction_sha256"]))
    components = ledger["components"]
    reserve = {t for c in components if c["partition"]=="confirmation" for t in c["target_hashes"]}
    fine = {u["target_hash"] for u in ledger["evaluation_units"]
            if u["release"]=="author-style" and u["condition"]=="finetuned"}
    pairs = {tuple("mfa-"+h for h in p["excerpt_hashes"]):p for p in selection["pairs"]}
    require(len(pairs)==len(selection["pairs"])==145 and
            {p["target_hash"] for p in pairs.values()}==reserve=={t["target_hash"] for t in selection["selected_targets"]},
            "Original quality selection changed")
    selected = [pairs[tuple(ids)] for ids in pred["pairs"]]
    chosen = {p["pair_id"]:p for p in selected}
    require(len(chosen)==len(selected)==published["selected_pairs"],"Incomplete pair join")
    units = {u["unit_sha256"]:u for u in ledger["evaluation_units"]}
    selected_units = {}
    for pair in selected:
        for key in pair["unit_sha256s"]:
            u = units[key]
            require(u["partition"]=="confirmation" and u["task"]=="quality" and u["release"]=="author-style"
                    and u["target_hash"]==pair["target_hash"] and u["candidate_excerpt_hashes"]==pair["excerpt_hashes"],
                    "Selected unit identity differs")
            selected_units[pair["pair_id"],u["panel"]] = u
    ballots = [b for b in selection["planned_ballots"] if b["pair_id"] in chosen]
    ballot_ids = {b["ballot_id"] for b in ballots}
    require(len(ballots)==len(ballot_ids) and ballot_ids=={k for p in selected for k in p["planned_ballot_ids"]},
            "Ballot set differs")
    for b in ballots:
        u = selected_units[b["pair_id"],b["panel"]]
        require(b["target_hash"]==u["target_hash"] and b["source_field"]=="Preference" and
                b["ballot_id"]==sha(canonical({k:v for k,v in b.items() if k!="ballot_id"})) and
                {k:b[k] for k in ("metadata_row_sha256","ordered_pair_hash","writer_hash")} in u["row_memberships"],
                "Ballot commitment differs")
    counts = Counter(b["panel"] for b in ballots)
    require(counts=={k:v["binary"] for k,v in published["panels"].items()},"Published panel totals differ")

    seeds = set(old["target_hashes"]) | {p["target_hash"] for p in selected}
    closed = [c for c in components if seeds.intersection(c["target_hashes"])]
    targets = {t for c in closed for t in c["target_hashes"]}
    texts = {h for c in closed for h in c["text_hashes"]}
    require(set(old["text_hashes"])<=texts,"Lost previous exclusions")
    exposure = {"target_hashes":sorted(targets),"text_hashes":sorted(texts),"audit_complete":False}
    updated, pending = design(metadata,exposure=exposure)
    require(updated["state"]=="pending_design_decision" and updated["exposure_audit"]["unmatched_identifiers"]==0
            and all(c["partition"]=="unassigned" for c in pending["components"]), "Unexpected assignment")
    remaining = reserve-targets
    residual = [p for p in pairs.values() if p["target_hash"] in remaining]
    remaining_texts = {h for p in residual for h in p["excerpt_hashes"]}
    require(not remaining_texts.intersection(texts), "Residual shares excluded text")
    result = {
        "policy":"mfa_selected_exposure_reconciliation_v1","input_sha256":{**PINS,**SEAL,
            "selection":published["selection_sha256"],"predictions":published["prediction_sha256"]},
        "prior_target_exclusions":len(old["target_hashes"]),"selected_pairs":len(selected),
        "selected_texts":len({h for p in selected for h in p["excerpt_hashes"]}),
        "matched_panel_units":len(selected_units),"matched_binary_ballots":dict(counts),
        "newly_excluded_confirmation_targets":len(targets & reserve),
        "newly_excluded_confirmation_fine_targets":len(targets & reserve & fine),
        "closed_targets":len(targets),"closed_fine_targets":len(targets & fine),"closed_texts":len(texts),
        "closed_metadata_rows":sum(r["target_hash"] in targets for r in metadata["rows"]),
        "exclusion_input_sha256":sha(canonical(exposure)),
        "requested_counts":updated["requested_counts"],"state":updated["state"],
        "pending_decisions":updated["pending_decisions"],"exposure_audit":updated["exposure_audit"],
        "original_confirmation_after_exclusions_upper_bounds":{
            "targets":len(remaining),"fine_targets":len(remaining & fine),"quality_pairs":len(residual),
            "quality_texts":len(remaining_texts),"planned_ballot_slots":dict(Counter(
                b["panel"] for b in selection["planned_ballots"] if b["target_hash"] in remaining))},
        "unused_certified":0,"new_assignment":False,"provider_calls":0,
        "limits":"Selected development exposure only; other exposure unresolved. No source prose, ballot choices or rationales read."
    }
    return canonical(exposure),result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("confirmation-root","predictions","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--private-exclusions",type=Path)
    args=parser.parse_args()
    if args.private_exclusions:
        dest=args.private_exclusions.resolve()
        require(not dest.is_relative_to(HERE.parents[1]) and dest!=args.output.resolve(),
                "Keep exclusions outside the repository and separate from the public output")
    private,report=reconcile(args.confirmation_root,args.predictions)
    if args.private_exclusions:
        with dest.open("xb") as f:
            f.write(private)
    with args.output.open("x",encoding="utf8",newline="\n") as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write("\n")


if __name__=="__main__":
    main()
