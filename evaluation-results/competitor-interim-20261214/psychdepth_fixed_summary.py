"""Project the saved PsychDepth fixed-confidence control without exposing inputs."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

PIN = "ab8d7dfb64b0c7297759dd9cb42ebf54ccc7fa19a2549699e7f5aaf12b999233"
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("aggregate", type=Path)
    args = parser.parse_args()
    raw = args.aggregate.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Aggregate changed")
    src = json.loads(raw)
    if (src["scope_stories"], src["premises"], src["within_premise_pairs"], src["reader_pair_slots"]) != (51,10,110,550):
        raise ValueError("Cohort changed")
    vals = {k: Fraction(v) for k,v in src["equal_premise_credit"]["exact"].items()}
    if vals != {"canonical":Fraction(1637,3000),"fixed_09":Fraction(1637,3000),"projection":Fraction(1609,3000),"adapted_pds":Fraction(603,1000),"word_count":Fraction(1783,3000)}:
        raise ValueError("Credits changed")
    result = {"policy":"psychdepth_fixed_confidence_public_summary_v1", "source_aggregate_sha256":PIN,
      "planned_stories":61,"analyzed_stories":51,"premises":10,"readers":5,"within_premise_pairs":110,"reader_pair_slots":550,
      "equal_premise_credit":{k:{"exact":str(v),"decimal":float(v)} for k,v in vals.items()},
      "fixed_vs_canonical_order":src["fixed_09_vs_canonical_order"],
      "variable_vs_fixed_order":src["projection_vs_fixed_09_order"],
      "variable_minus_fixed":{"exact":str(vals["projection"]-vals["fixed_09"]),"decimal":float(vals["projection"]-vals["fixed_09"])},
      "scope":"Post-hoc replay of saved full-rubric judgments against previously opened reader values; no new votes.",
      "control":"Assign .9 to assessed YES and .1 to assessed NO, except ladder-forced NO stays zero. Preserve original weights, eligibility, coverage, gates and penalty deductions. The .9 constant is arbitrary and not fitted.",
      "limitations":["Selected exposed stories, repeated readers and premises are dependent; this is not independent confirmation.","Fixed compression changes the relative influence of unchanged penalties; this result does not test every possible constant or calibrate confidence.","Adapted PDS is closer to the reader instrument; construct and encoding limitations remain."]}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__ == "__main__": main()
