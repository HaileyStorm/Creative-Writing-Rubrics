"""Invented arithmetic only; never load the public aggregate or private research."""
import copy
import importlib.util
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("state_decomp_invented", Path(__file__).with_name("analyze.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
S = m.STATES


def invented_metrics(sequences):
    """Independent small labelled-sequence oracle for frozen-parent fields."""
    counts = Counter({s: 0 for s in S})
    categories = Counter({**{"stable_" + s: 0 for s in S},
                          "changing_with_yes_and_no": 0, "changing_without_yes_and_no": 0})
    table = [[0] * 4 for _ in S]
    for seq in sequences:
        counts.update(seq)
        unique = set(seq)
        key = ("stable_" + seq[0] if len(unique) == 1 else
               "changing_with_yes_and_no" if {"YES", "NO"} <= unique else "changing_without_yes_and_no")
        categories[key] += 1
        for i, j in itertools.combinations(range(5), 2):
            table[S.index(seq[i])][S.index(seq[j])] += 1
    n = len(sequences)
    same = sum(table[i][i] for i in range(4))
    p = {s: Fraction(counts[s], 5 * n) for s in S}
    po, pe = Fraction(same, 10 * n), sum((x * x for x in p.values()), Fraction(0))
    stable = sum(categories["stable_" + s] for s in S)
    value = {"subjects": n, "raw_labels": 5 * n, "repeat_pairs": 10 * n,
             "label_cross_tab": table, "state_counts": dict(counts), "state_fractions": p,
             "same_label_pairs": same, "observed_agreement": po, "marginal_chance_agreement": pe,
             "fleiss_form_kappa": (po - pe) / (1 - pe) if pe != 1 else None,
             "kappa_status": "defined" if pe != 1 else "undefined_single_category_margin",
             "yes_no_pairs": table[0][1] + table[1][0],
             "assessed_vs_other_pairs": sum(table[a][b] + table[b][a]
                                              for a in (0, 1) for b in (2, 3)),
             "not_applicable_vs_cannot_assess_pairs": table[2][3] + table[3][2],
             "subject_categories": dict(categories), "all_five_equal_subjects": stable,
             "all_five_equal_fraction": Fraction(stable, n)}
    return json.loads(m.canonical(value))


def refused(value):
    try:
        m.describe(value)
    except ValueError:
        return
    raise AssertionError("Malformed invented parent was accepted")


def main():
    mixed = ["YES", "YES", "NO", "NO", "NO"]
    na = ["NOT_APPLICABLE"] * 5
    ca = ["CANNOT_ASSESS"] * 5
    original = invented_metrics([mixed, na, ca])
    a = m.describe(original)
    assert a["observed_agreement"] == Fraction(4, 5)
    assert a["state_retention"] == dict(zip(S, [Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(1)]))
    # Same state-conditional retention, greater share of the changing subject.
    b = m.describe(invented_metrics([mixed, mixed, na, ca]))
    d = m.decompose(a, b)
    assert d["observed_difference"] == d["composition_total"] == Fraction(-1, 10)
    assert d["retention_total"] == 0
    # Exactly unchanged state frequencies, all repeat labels now stable.
    stable = m.describe(invented_metrics([["YES"] * 5] * 2 + [["NO"] * 5] * 3 + [na] * 5 + [ca] * 5))
    d = m.decompose(a, stable)
    assert a["prevalence"] == stable["prevalence"]
    assert d["observed_difference"] == d["retention_total"] == Fraction(1, 5)
    assert d["composition_total"] == 0
    # Reversing index orientation cannot change a symmetric endpoint statistic.
    transposed = copy.deepcopy(original)
    transposed["label_cross_tab"] = list(map(list, zip(*original["label_cross_tab"])))
    assert m.describe(transposed) == a
    # One absent state must not acquire an invented retention value or decomposition.
    absent = m.describe(invented_metrics([mixed, na]))
    assert absent["state_retention"]["CANNOT_ASSESS"] is None
    assert m.decompose(a, absent)["status"] == "undefined_state_conditional_retention"
    assert m.decompose(a, absent)["composition_total"] is None
    constant = m.describe(invented_metrics([["NO"] * 5]))
    assert constant["parent_kappa"] is None and constant["observed_agreement"] == 1
    # Frozen source relation and count evidence must be verified before new statistics.
    for key in ["observed_agreement", "marginal_chance_agreement"]:
        bad = copy.deepcopy(original)
        bad[key] = {"numerator": 0, "denominator": 1}
        refused(bad)
    bad = copy.deepcopy(original)
    bad["label_cross_tab"][0][1] += 1
    refused(bad)
    bad = copy.deepcopy(original)
    bad["state_counts"]["YES"] = True
    refused(bad)
    print(json.dumps({"status": "PASS", "scope": "invented sequences only",
                      "checks": ["composition-only difference", "retention-only difference",
                                 "orientation symmetry", "absent-state and constant-margin nulls",
                                 "frozen observed/prevalence and invalid-count rejection"],
                      "public_or_private_research_files_read": 0}))


if __name__ == "__main__":
    main()
