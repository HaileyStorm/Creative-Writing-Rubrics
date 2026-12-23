"""How informative are two NOs versus just one about a third reading?"""
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

from analyze import PINS, load, sequences


def bounds(item):
    # Relax the non-NO labels. Keep all YES/NO changes, but allow any
    # other changing question to contribute zero or more NOs.
    cats = item["subject_categories"]
    fixed = cats["stable_NO"]
    labels = item["state_counts"]["NO"] - 5 * fixed
    pairs = item["label_cross_tab"][1][1] - 10 * fixed
    changing = item["subjects"] - item["all_five_equal_subjects"]
    triples = []
    for mixed in range(cats["changing_with_yes_and_no"], changing + 1):
        for four in range(mixed + 1):
            # Solve sum(n_k), sum(k*n_k), sum(choose(k,2)*n_k) for k=1..3.
            three = pairs - labels + mixed - 3 * four
            two = labels - mixed - 2 * three - 3 * four
            one = mixed - two - three - four
            if min(one, two, three) >= 0:
                triples.append(10 * fixed + 4 * four + three)
    if not triples:
        raise ValueError("Inconsistent five-reading counts")
    return min(triples), max(triples)


def summarize(labels, pairs, interval):
    # Each unordered pair has three possible held-out readings.
    shared = 3 * pairs
    split = 3 * (4 * labels - 2 * pairs)
    target = 6 * labels
    low, high = interval
    both_hits = [3 * low, 3 * high]
    split_hits = [6 * (pairs - high), 6 * (pairs - low)]
    return {
        "no_triples": interval, "held_out_no": target,
        "both": {"positions": shared, "hits": both_hits,
                 "recurrence": [n / shared for n in both_hits],
                 "fraction_of_held_out_no": [n / target for n in both_hits]},
        "exactly_one": {"positions": split, "hits": split_hits,
                        "recurrence": [n / split for n in split_hits],
                        "fraction_of_held_out_no": [n / target for n in split_hits]},
    }


def direct(bank):
    # Independent enumeration checks the count identities on complete data.
    counts = Counter()
    for states in bank.values():
        for i, j in combinations(range(5), 2):
            k = (states[i] == "NO") + (states[j] == "NO")
            for t in set(range(5)) - {i, j}:
                counts[k, states[t] == "NO"] += 1
    freq = [s.count("NO") for s in bank.values()]
    triples = sum(comb(n, 3) for n in freq)
    result = summarize(sum(freq), sum(comb(n, 2) for n in freq), [triples] * 2)
    for k, key in [(1, "exactly_one"), (2, "both")]:
        if (result[key]["hits"] != [counts[k, True]] * 2 or
                result[key]["positions"] != counts[k, True] + counts[k, False]):
            raise ValueError("Direct recount differs")
    return result


def main():
    initial, v4, historical = map(load, PINS)
    if historical["states"][1] != "NO":
        raise ValueError("State order changed")
    exact = {key: direct(sequences(rows)) for key, rows in initial.items()}
    exact["established_v4_32"] = direct(sequences(v4["leaves"]))
    relaxed = {}
    for group in historical["rows"]:
        items = group["per_item"]
        if group["repetitions"] != 5 or len(items) != group["items"]:
            raise ValueError("Unexpected repeat design")
        interval = list(map(sum, zip(*(bounds(item) for item in items))))
        relaxed[group["cohort"]] = summarize(
            sum(i["state_counts"]["NO"] for i in items),
            sum(i["label_cross_tab"][1][1] for i in items), interval)
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as out:
        json.dump({"sources": PINS, "exact": exact, "outer_bounds": relaxed},
                  out, indent=2, sort_keys=True, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main()
