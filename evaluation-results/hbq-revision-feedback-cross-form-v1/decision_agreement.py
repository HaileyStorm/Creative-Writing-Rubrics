"""Join the selected revision assessments without exporting text or root-level responses."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

PINS = {
    "revision-freeze-v1.json": "0dfcc3650918e8db45915b5f4efdd9886eab5e54704b70017d2a0e22510d2926",
    "comparison-plan-v2.json": "37b552a2245f6f14ab61cd85a31ff9eda96144f68c6ecd7a88f635b6064f02a8",
    "comparison-analysis-v2.json": "b4df4846433047846f409664315c974232102e9d69ebcea5492b94111329f268",
    "targeted-frozen-v1/plan.json": "1563b40a780fc2e1f3ab478b84af6b62c88c187fc7e4d015b95527670ea60689",
    "targeted-summary-v1.json": "4a3635a35d06209bbbb81842cdeddf041f27726fdc4693dfed145b2eeb0fc7e4",
    "blind-review-v1.json": "6d505cece5eea646410d1ea7065e54a48927a9ad15ad331036a9f46b54425b9a",
}
ARMS = ("generic", "cwr_derived")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path, pin):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == pin, "Changed input: "+path.name)
    return json.loads(data.decode("utf-8-sig"))


def tally(rows):
    return {axis: Counter(row[axis] for row in rows) for axis in rows[0] if axis != "form"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    freeze, plan, prior, target_plan, target, blind = [
        read((Path(__file__).parent if name == "blind-review-v1.json" else args.study)/name, pin)
        for name, pin in PINS.items()
    ]
    require(plan["revision_freeze_sha256"] == target_plan["revision_freeze_sha256"] == PINS["revision-freeze-v1.json"]
            and target["plan_sha256"] == PINS["targeted-frozen-v1/plan.json"]
            and prior["plan_sha256"] == PINS["comparison-plan-v2.json"]
            and blind["saved_comparison_sha256"] == PINS["comparison-analysis-v2.json"], "Plans differ")
    source = freeze["cases_private"]
    packets = {k:read(args.review/k,v) for k,v in blind["packet_sha256"].items()}
    mapping = packets.pop("mapping.private.json")
    reviews = read(args.review/"review-transcription.private.json",blind["review_transcription_sha256"])
    raw = [row for packet in packets.values() for row in packet["cases"]]
    shown = {row["id"]:row for row in raw}
    require(len(raw)==len(shown)==len(source)==6 and shown.keys()==mapping.keys()==reviews.keys()
            and {m["case"] for m in mapping.values()}==source.keys()==target["roots"].keys(),
            "Unmatched roots")
    checks = {}
    for row in target_plan["requests_private"]:
        case = str(row["case"])
        arm, = row["conditions"]
        require(row["artifact_sha256"] == source[case][arm]["sha256"]
                and row["context_sha256"] == source[case]["context_sha256"], "Target source differs")
        checks[case,arm] = row["question_sha256"]
    require(len(checks)==12 and all(checks[k,ARMS[0]]==checks[k,ARMS[1]] for k in source),
            "Targeted criteria differ")
    orders = {}
    for row in plan["requests"]:
        case, order = str(row["case"]), row["order"]
        arms = (row["first_condition"],row["second_condition"])
        require(arms==(ARMS if order=="forward" else ARMS[::-1])
                and sha256(row["prompt"].encode()).hexdigest()==row["prompt_sha256"], "Display order differs")
        orders[case,order] = dict(zip("AB", arms))
    require(len(orders)==12, "Incomplete order coverage")
    rows = []
    for label, item in shown.items():
        sides = mapping[label]
        case = sides["case"]
        original = source[case]
        require(item["form"]==original["form"] and sha256(item["original"].encode()).hexdigest()==original["source_sha256"]
                and {sides["A"],sides["B"]}==set(ARMS), "Review original differs")
        for side in "AB":
            require(sha256(item["revision_"+side].encode()).hexdigest()==original[sides[side]]["sha256"],
                    "Blinded revision differs")
        states = target["roots"][case]
        row = {"form":item["form"],"target":"/".join(states[k] for k in ARMS)}
        answers = prior["answers_private"][case]
        for axis in ("overall","voice"):
            choices = [orders[case,o].get(answers[o][axis],answers[o][axis]) for o in ("forward","reverse")]
            result = choices[0] if choices[0]==choices[1] else "ORDER_DISCORDANT"
            saved = prior["dispositions_private"][case][axis]
            require(result=={"ORIGINAL_A":ARMS[0],"ORIGINAL_B":ARMS[1]}.get(saved,saved),
                    "Original-order recount differs")
            agent = sides[reviews[label][axis]]
            row[axis] = result
            row["blind_"+axis] = agent
            row["shared_"+axis] = result if result==agent else "no_shared_choice"
        loss = reviews[label]["introduced_loss"]
        row["blind_loss"] = "none" if loss=="none" else sides[loss]
        for arm in ARMS:
            defects = [answers[o]["introduced_defects_"+side.lower()]
                       for o in ("forward","reverse") for side,name in orders[case,o].items() if name==arm]
            require(len(defects)==2 and defects[0]==defects[1]==prior["dispositions_private"][case]["introduced_defects_"+arm],
                    "Defect orders do not agree")
            row["defect_"+arm] = defects[0]
        row["overall_and_voice"] = (row["shared_overall"] if row["shared_overall"]==row["shared_voice"]
                                    else "no_shared_choice")
        row["both_flag_cwr_loss"] = "yes" if row["blind_loss"]=="cwr_derived" and row["defect_cwr_derived"]=="PRESENT" else "no"
        rows.append(row)
    totals = tally(rows)
    require(all(totals["blind_"+axis]==blind["review_choices"][axis] for axis in ("overall","voice"))
            and totals["blind_loss"]==blind["reviewer_flagged_introduced_loss"], "Review recount differs")
    report = {"input_sha256":PINS, "roots":len(rows), "all":totals,
              "by_target_generic_then_cwr":{k:tally([r for r in rows if r["target"]==k]) for k in totals["target"]},
              "by_form":{k:tally([r for r in rows if r["form"]==k]) for k in sorted({r["form"] for r in rows})},
              "limits":"Selected synthetic work. Agreement of two display orders and one blinded review per root is not human validation or revision benefit over the original."}
    with args.output.open("x",encoding="utf8",newline="\n") as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write("\n")


if __name__=="__main__":
    main()
