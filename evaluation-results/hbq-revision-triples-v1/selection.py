"""Cross-check edit selection on the other round of the same model panel."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean

from analyze import ARMS, decode


def outcome(edit):
    if not edit["grounded"] or edit["change"] not in ("better", "level", "worse"):
        raise ValueError(edit)
    if "unclear" in (edit["voice"], edit["defect"]):
        raise ValueError(edit)
    if edit["voice"] == "lost" or edit["defect"] == "yes":
        return -1
    return {"better": 1, "level": 0, "worse": -1}[edit["change"]]


def evaluate(group, t):
    winners = [group[first, t][0] for first in ARMS]
    if not set(winners) <= set(ARMS):
        raise ValueError(winners)
    winner = winners[0] if winners[0] == winners[1] else None

    def gains(arm):
        return all(outcome(group[first, t][1][arm]) == 1 for first in ARMS)

    choices = {"always CWR": "cwr", "always generic": "generic",
               "CWR first": winners[0], "generic first": winners[1],
               "agreed winner": winner,
               "winner + gain": winner if winner and gains(winner) else None}
    for arm in ARMS:
        choices[arm + " + gain"] = arm if gains(arm) else None
    for rule, arm in choices.items():
        held = [outcome(group[first, 1-t][1][arm]) for first in ARMS] if arm else []
        yield rule, (arm, held)


def main():
    groups = decode(json.loads(Path(__file__).with_name("result.json").read_bytes()))
    for label, forms in {"clean": ("story", "poem"), "story": ("story",),
                         "poem": ("poem",), "exception": ("excerpt",)}.items():
        panel = [[dict(evaluate(group, t)) for t in range(2)]
                 for (_, form), group in groups.items() if form in forms]
        scores = {}
        for rule in panel[0][0]:
            choices = Counter()
            ratings = Counter()
            nets = []
            switches = 0
            for rounds in panel:
                pair = [r[rule] for r in rounds]
                switches += pair[0][0] != pair[1][0]
                nets.append(sum(sum(values) for _, values in pair) / 4)
                for arm, values in pair:
                    choices[arm] += 1
                    ratings.update(values)
            scores[rule] = nets
            omit = [mean(nets[:i] + nets[i+1:]) for i in range(len(nets))]
            print(label, rule, [choices[k] for k in (*ARMS, None)], switches,
                  [ratings[k] for k in (1, 0, -1)],
                  [round(x, 4) for x in (mean(nets), min(omit), max(omit))])
        for rule, values in scores.items():
            diff = [x-y for x, y in zip(scores["agreed winner"], values)]
            omit = [mean(diff[:i] + diff[i+1:]) for i in range(len(diff))]
            print(label, "agreed minus", rule, mean(diff), min(omit), max(omit))


if __name__ == "__main__":
    main()
