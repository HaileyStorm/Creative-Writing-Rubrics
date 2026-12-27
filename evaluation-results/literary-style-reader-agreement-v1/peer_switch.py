"""Do different readers make the same change on the same two questions?"""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

from crossover import comparisons
from cadence import METHODS


def classify(first, second):
    a,b = first
    c,d = second
    if (a == b) != (c == d):
        return "one_switch"
    return ("both_stay_" if a == b else "both_switch_") + ("same" if a == c else "opposite")


def summarize(rows):
    groups = defaultdict(list)
    moves = {}
    for pair,a,b,x,y,p,q in rows:
        groups[pair,a,b].append((x,y))
        moves[pair,a,b] = {k:int(u) if u*v<0 else 0
                           for k,u,v in zip(METHODS,p,q,strict=True)}
    matched = {key:v for key,v in groups.items() if len(v)>=2}
    if not matched:
        raise ValueError("No paired readers")
    counts = Counter()
    by_text = defaultdict(Counter)
    by_question = []
    for (pair,a,b),votes in matched.items():
        cell = Counter(classify(x,y) for x,y in combinations(votes,2))
        counts.update(cell)
        by_question.append(cell)
        for text in (*pair,a,b):
            by_text[text].update(cell)

    def margin(c):
        return (c["both_switch_same"]-c["both_switch_opposite"])/c.total()

    def conditional(c):
        same,opp = c["both_switch_same"],c["both_switch_opposite"]
        return (same-opp)/(same+opp+.5*c["one_switch"])

    omit = [conditional(counts-c) for c in by_text.values()]
    # Each switching reader is the target once per eligible peer.
    opportunities = 2*(counts["both_switch_same"]+counts["both_switch_opposite"])+counts["one_switch"]
    controls = {}
    for method in ("cadence","trigram","first","length"):
        votes = Counter()
        for key,choices in matched.items():
            for x,y in choices:
                if x!=y:
                    votes[x*moves[key][method]] += len(choices)-1
        if votes.total()!=opportunities:
            raise ValueError("Unmatched switch denominators")
        controls[method] = dict(follow=votes[1],oppose=votes[-1],other=votes[0],
                                net=(votes[1]-votes[-1])/opportunities)
    return dict(questions=len(groups),matched_questions=len(matched),
                controls=controls,opportunities=opportunities,
                reader_slots=len(rows),matched_slots=sum(map(len,matched.values())),
                pairings=counts.total(),counts=counts,net_all=margin(counts),
                equal_question_net_all=sum(map(margin,by_question))/len(by_question),
                net_given_switch=conditional(counts),omit_excerpt=[min(omit),max(omit)])


if __name__=="__main__":
    _,panels = comparisons(Path(sys.argv[1]))
    print(json.dumps({k:summarize(v) for k,v in panels.items()},indent=2,sort_keys=True))
