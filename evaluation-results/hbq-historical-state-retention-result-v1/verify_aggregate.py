"""Independent exact arithmetic check using only the pinned public parent."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def rational(value):
    require(type(value) is dict and set(value) == {"numerator", "denominator"},
            "Exact rational object required")
    require(type(value["numerator"]) is int and type(value["denominator"]) is int
            and value["denominator"] > 0, "Exact rational operands required")
    return Fraction(value["numerator"], value["denominator"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-package", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    protocol_raw = (args.run / "protocol.json").read_bytes()
    require(sha(protocol_raw) == "253a772ea291a3b86dd51a9935c669afd3e08b543e40c59f900e6dd7e9d27f70",
            "Protocol pin differs")
    protocol = json.loads(protocol_raw)
    captured = {}
    for name, pin in protocol["inputs"].items():
        raw = (args.public_package / name).read_bytes()
        require(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "Public pin differs")
        captured[name] = raw
    parent = json.loads(captured["result.json"])
    report_raw = (args.run / "report.json").read_bytes()
    report = json.loads(report_raw)
    terminal = json.loads((args.run / "terminal.json").read_bytes())
    require(terminal["status"] == "completed", "Run incomplete")
    for name, pin in terminal["files"].items():
        require(name in {"analyze.py", "protocol.json", "report.json"}, "Unknown run file")
        raw = (args.run / name).read_bytes()
        require(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "Run file differs")
    require(set(terminal["files"]) == {"analyze.py", "protocol.json", "report.json"},
            "Incomplete run inventory")
    require(report["implementation_sha256"] == sha((args.run / "analyze.py").read_bytes())
            and report["protocol_sha256"] == sha(protocol_raw)
            and report["input_commitments"] == terminal["input_commitments"] == protocol["inputs"],
            "Report/terminal bindings differ")
    require(report["provider_calls"] == terminal["provider_calls"] == 0
            and report["human_targets_opened"] is False
            and terminal["human_targets_opened"] is False
            and report["historical_source_executed"] is False
            and report["native_admission_replayed"] is False, "Scope differs")
    states = protocol["states"]
    summaries = []
    for row, saved in zip(parent["rows"], report["rows"]):
        m = row["metrics"]
        table = m["label_cross_tab"]
        pairs = sum(sum(r) for r in table)
        endpoints = [sum(table[i]) + sum(r[i] for r in table) for i in range(4)]
        prevalence = [Fraction(e, 2 * pairs) for e in endpoints]
        retention = [Fraction(2 * table[i][i], endpoints[i]) for i in range(4)]
        agreement = Fraction(sum(table[i][i] for i in range(4)), pairs)
        require(agreement == sum(p * r for p, r in zip(prevalence, retention)), "Identity differs")
        s = saved["cohort_summary"]
        require(agreement == rational(s["observed_agreement"]), "Agreement differs")
        require(all(prevalence[i] == rational(s["prevalence"][state])
                    and retention[i] == rational(s["state_retention"][state])
                    for i, state in enumerate(states)), "State summary differs")
        summaries.append((agreement, prevalence, retention))
    require(len(summaries) == len(parent["rows"]) == len(report["rows"]) == 2, "Cohorts differ")
    ao, po, ro = summaries[0]
    al, pl, rl = summaries[1]
    composition = [(pl[i] - po[i]) * (rl[i] + ro[i]) / 2 for i in range(4)]
    retention = [(rl[i] - ro[i]) * (pl[i] + po[i]) / 2 for i in range(4)]
    comparison = report["comparison"]
    require(comparison["status"] == "defined" and comparison["orientation"] == "later_minus_original",
            "Comparison scope differs")
    require(sum(composition) + sum(retention) == al - ao == rational(comparison["observed_difference"])
            and sum(composition) == rational(comparison["composition_total"])
            and sum(retention) == rational(comparison["retention_total"]), "Decomposition differs")
    require([r["state"] for r in comparison["by_state"]] == states, "State order differs")
    require(all(composition[i] == rational(r["composition"])
                and retention[i] == rational(r["retention"])
                for i, r in enumerate(comparison["by_state"])), "State contribution differs")
    print(json.dumps({"status": "verified_public_aggregate", "report_sha256": sha(report_raw),
                      "agreement_original": str(ao), "agreement_later": str(al),
                      "difference": str(al - ao), "composition": str(sum(composition)),
                      "retention": str(sum(retention)), "provider_calls": 0}))


if __name__ == "__main__":
    main()
