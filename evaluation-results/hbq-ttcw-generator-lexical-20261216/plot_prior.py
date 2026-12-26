"""Check how much within-plot agreement survives removing story-specific information."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import random
from statistics import mean
import sys

from analyze import FEATURES_SHA, GENERATOR_SHA, read

SEED = 20261226
DRAWS = 10000


def inputs(root):
    features = read(root/"ttcw-controls437/private-features.json", FEATURES_SHA)
    meta = read(root/"ttcw-within-generator1526/freeze.json", GENERATOR_SHA)
    selected = features["cohort_membership"]["all_five_28"]
    if len(set(selected)) != 28 or selected != meta["cohorts"]["all_five_28"]:
        raise ValueError("Fixed cohort changed")
    records = {r["story_id"]:r for r in features["features_and_existing_targets"]}
    labels = {r["id"]:r for r in meta["generator_metadata"]}
    generators, plots, scores = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, key in enumerate(selected):
        row, label = records[key], labels[key]
        if row["plot"] != label["plot"]:
            raise ValueError("Plot mismatch")
        generators[label["generator"]].append(i)
        plots[row["plot"]].append(i)
        for method, value in row["saved_scores"].items():
            scores[method].append(F(str(value)))
        scores["expert"].append(F(str(row["expert_mean"])))
        t = row["TTR_rational"]
        scores["ttr"].append(F(t["numerator"], t["denominator"]))
        scores["length"].append(row["lexical_token_count"])
    if (sorted(map(len, generators.values())) != [8,10,10] or len(plots) != 12
            or any(len(set(g) & set(p)) > 1 for p in plots.values() for g in generators.values())):
        raise ValueError("Expected at most one story per generator per plot")
    return list(generators.values()), list(plots.values()), scores


def sign(x, y):
    return (x > y) - (x < y)


def prior(values, generators):
    # Each generator appears at most once on the excluded plot.
    return {i:mean(values[j] for j in g if i != j) for g in generators for i in g}


def orders(values, pairs):
    return [sign(values[i], values[j]) for i, j in pairs]


def matched_plots(generators, plots, pairs):
    source = {i:g for g in generators for i in g}
    matches = []
    for i, j in pairs:
        training = []
        for plot in plots:
            if i in plot or j in plot:
                continue
            left = set(plot).intersection(source[i])
            right = set(plot).intersection(source[j])
            if left and right:
                training.append((left.pop(), right.pop()))
        if not training:
            raise ValueError("No other shared plot")
        matches.append(training)
    return matches


def matched_prior(values, matches):
    return [sign(sum(values[i]-values[j] for i,j in training), 0) for training in matches]


def compare(pred, truth, clusters, baseline):
    credit = [(1+p*t)/2 for p,t in zip(pred, truth, strict=True)]
    grouped = [[credit[i] for i in g] for g in clusters]
    leave = [mean(v for j,group in enumerate(grouped) if j != i for v in group)
             for i in range(len(grouped))]
    return dict(correct=credit.count(1), wrong=credit.count(0), ties=credit.count(.5),
                credit=mean(credit), equal_plot=mean(map(mean, grouped)),
                omit_one_plot_fixed=[min(leave), max(leave)],
                vs_expert_prior=dict(Counter("better" if a*t>b*t else "worse" if a*t<b*t else "same"
                                             for a,b,t in zip(pred, baseline, truth, strict=True))))


def against_matched(pred, truth, clusters, matched):
    differences = [(a-b)*t/2 for a,b,t in zip(pred, matched, truth, strict=True)]
    leave = [mean(v for i,v in enumerate(differences) if i not in g) for g in clusters]
    return dict(better=sum(v > 0 for v in differences), worse=sum(v < 0 for v in differences),
                tied=sum(v == 0 for v in differences), difference=mean(differences),
                omit_one_plot_fixed=[min(leave),max(leave)])


def analyze(root):
    generators, plots, scores = inputs(root)
    pairs, clusters = [], []
    for group in plots:
        start = len(pairs)
        pairs.extend(combinations(group, 2))
        if len(pairs) > start:
            clusters.append(range(start, len(pairs)))
    expert = scores.pop("expert")
    truth = orders(expert, pairs)
    if len(pairs) != 22 or not all(truth):
        raise ValueError("Unexpected reference support")
    reference = orders(prior(expert, generators), pairs)
    matches = matched_plots(generators, plots, pairs)
    matched = matched_prior(expert, matches)
    result = dict(stories=len(expert), plot_sizes=sorted(map(len, plots)), pairs=len(pairs),
                  plots_with_pairs=len(clusters), draws=DRAWS, seed=SEED,
                  shared_plot_counts=Counter(map(len, matches)),
                  matched_expert_prior=compare(matched, truth, clusters, reference),
                  expert_prior=compare(reference, truth, clusters, reference), methods={})

    rng = random.Random(SEED)
    shuffles = []
    for _ in range(DRAWS):
        order = list(range(len(expert)))
        for group in generators:
            for dest, source in zip(group, rng.sample(group, len(group))):
                order[dest] = source
        shuffles.append(order)
    lookup = {i:g for g in generators for i in g}
    for name, values in scores.items():
        predicted = orders(values, pairs)
        direct = compare(predicted, truth, clusters, reference)
        blind = compare(orders(prior(values, generators), pairs), truth, clusters, reference)
        paired = compare(matched_prior(values, matches), truth, clusters, reference)
        matrix = [[sign(a,b) for b in values] for a in values]
        expected = mean(mean(F(1+t*matrix[u][v], 2) for u in lookup[i] for v in lookup[j])
                        for (i,j),t in zip(pairs, truth))
        totals = sorted(sum(1+t*matrix[p[i]][p[j]] for (i,j),t in zip(pairs, truth))
                        for p in shuffles)
        denom = len(pairs)*2
        result["methods"][name] = dict(
            vs_matched_expert=against_matched(predicted, truth, clusters, matched),
            observed=direct, score_prior=blind, matched_score_prior=paired, shuffled_mean=float(expected),
            shuffled_middle_95=[totals[249]/denom, totals[9749]/denom],
            at_least_observed=sum(x >= round(direct["credit"]*denom) for x in totals))
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True, allow_nan=False))
