"""Mechanical fixtures only. No model judgments or provider calls."""
import json
from measure import analyze, describe, VERSIONS
from prepare import audit, canonical, digest, HERE, inventory


def check():
    if audit() != json.loads((HERE/"preparation.json").read_bytes()):
        raise ValueError("Changed preparation")
    slots, sources, _ = inventory()
    conditions = digest("mechanical fixture")
    presets = {
        "static": (3, 3, 3, 3, 3, 3),
        "offline": (0, 1, 2, 0, 2, 1),
        "brief": (0, 0, 1, 0, 1, 1),
        "visible": (0, 1, 2, 0, 1, 2),
    }
    records = []
    for key, prompt in slots.items():
        root, arm, version, cycle = key
        value = presets[arm][VERSIONS.index(version)+3*(cycle-1)]
        quote = sources[root][1][version][:40]
        raw = canonical(dict(level=value, quote=quote, reason="Synthetic parser control."))
        records.append((key, prompt, digest(canonical(key)), conditions, raw))
    result = analyze(records)
    for root in result["roots"].values():
        a = root["arms"]
        assert a["static"]["ceiling"] == 6 and a["static"]["ranks"] == ["persistent_tie"]*3
        assert a["offline"]["ranks"] == ["stable_strict", "stable_strict", "reversed"]
        assert a["offline"]["winners"]["generic/cwr"] == ["cwr", "generic"]
        assert a["offline"]["absolute_drift_sum"] == 2 and a["offline"]["floor"] == 2
        assert a["brief"]["ranks"] == ["tie_broken", "stable_strict", "became_tied"]
        assert root["versus_static"]["visible"]["all_three_stable_delta_bounds"] == [3, 3]

    keyed = {r[0]: r for r in records}
    def set_raw(arm, version, cycle, raw):
        k = ("r01", arm, version, cycle)
        keyed[k] = (*keyed[k][:-1], raw)

    del keyed["r01", "offline", "generic", 1]
    set_raw("brief", "original", 1, None)
    for t, state in enumerate(("CANNOT_ASSESS", "NOT_APPLICABLE"), 1):
        set_raw("visible", "cwr", t, canonical(dict(level=state, quote=None, reason="Control.")))
    for version, field in (("original", '"level":true'), ("generic", '"level":0,"level":2')):
        quote = canonical(sources["r01"][1][version][:40])
        set_raw("static", version, 1, '{'+field+',"reason":"Control","quote":'+quote+'}')
    set_raw("static", "cwr", 1, '{"level":3,"reason":"Control","quote":"UNSUPPORTED-QUOTE-849"}')
    row = analyze(keyed.values())["roots"]["r01"]
    assert row["arms"]["static"]["unscored"] == {"INVALID_RESPONSE": 3}
    assert row["arms"]["static"]["stable_count_bounds"] == [0, 0]
    assert row["arms"]["offline"]["unscored"] == {"MISSING": 1}
    assert row["arms"]["offline"]["winners"]["generic/cwr"] == ["unavailable", "generic"]
    assert row["arms"]["brief"]["unscored"] == {"NO_RESPONSE": 1}
    assert row["arms"]["visible"]["unscored"] == {"NOT_APPLICABLE": 1, "CANNOT_ASSESS": 1}
    assert row["versus_static"]["offline"]["shared"] == 0
    assert describe([0, 1, 2, 2, None, 0])["stable_count_bounds"] == [0, 1]

    first, second = records[0], records[1]
    for bad in (first, (second[0], digest("wrong"), *second[2:]),
                (*second[:2], first[2], *second[3:]), (*second[:3], digest("other"), second[4])):
        try:
            analyze([first, bad])
        except ValueError:
            continue
        raise AssertionError("Accepted duplicate, substituted or mixed reading")
    print("Mechanical controls passed on 288 positions; zero grades collected.")


if __name__ == "__main__":
    check()
