"""Check the published aggregate's matched pair arithmetic and screen."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

EXPECTED = "f9bad4e4d2935eb3a0ec4e6b4fe1b4822161ab46ff5456090b812ddbeb04d6b5"


def main():
    raw = (Path(__file__).resolve().parent / "aggregate.json").read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Aggregate bytes differ")
    result = json.loads(raw)
    if result["planned_pairs"] != 25 or result["order_categories"] != {"strict_agreement": 22, "strict_reversal": 3}:
        raise ValueError("Pair or order coverage differs")
    values = {}
    for section, slots in (("mean_reference", 25), ("same_label_sensitivity", 125)):
        data = result[section]
        if data["matched_slots"] != slots:
            raise ValueError("Matched denominator differs")
        values[section] = {}
        for name, row in data["methods"].items():
            counts = row["counts"]
            if sum(counts.get(k, 0) for k in ("agreement", "opposition", "either_tie")) != slots:
                raise ValueError("Pair partition differs")
            if not 0 <= counts.get("prediction_ties", 0) <= counts.get("either_tie", 0):
                raise ValueError("Prediction tie subset differs")
            if row["groups_with_comparisons"] != 5:
                raise ValueError("Prompt coverage differs")
            observed = Fraction(row["equal_prompt_credit_exact"])
            if abs(float(observed) - row["equal_prompt_credit"]) > 1e-12:
                raise ValueError("Credit representation differs")
            # This specific complete sample has equal slots in each group.
            pooled = Fraction(2*counts.get("agreement", 0) + counts.get("either_tie", 0), 2*slots)
            if observed != pooled:
                raise ValueError("Aggregate arithmetic differs")
            values[section][name] = observed
    mean = values["mean_reference"]
    passed = mean["pairwise"] - mean["direct"] >= Fraction(1, 20) and all(
        mean["pairwise"] >= mean[x] for x in ("cwr", "words"))
    if passed or result["exploratory_screen"]["status"] != "does_not_pass_exploratory_screen":
        raise ValueError("Screen outcome differs")
    print(json.dumps({"matched_pairs": 25, "paired_minus_direct": str(mean["pairwise"] - mean["direct"]),
                      "order_reversals": 3, "screen_passed": passed}, sort_keys=True))


if __name__ == "__main__":
    main()
