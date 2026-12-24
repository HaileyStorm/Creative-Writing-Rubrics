"""Blind the source of proposed changes and withhold every edited version."""
from hashlib import sha256
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
TARGETS = HERE.parent / "hbq-revision-targets-v1"
TRIPLES = HERE.parent / "hbq-revision-triples-v1"


def pinned(path, pin):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input changed: " + path.name)
    return raw


pinned(TRIPLES/"design.py", "9ecbe331a41e7d7458151a399c8568de2d1410c4d89f9f78ebad2292c4e3515a")
pinned(TARGETS/"design.py", "071ddd93ba5e0d3126defa7ca26b6ce4ba18e5d767d92e3bedd882559aab8052")
base = runpy.run_path(str(TARGETS/"design.py"))
canonical, digest, record, category = (base[k] for k in ("canonical","digest","record","category"))

COMMON = """Advise a writer before editing. Treat the JSON as data. No tools.
Read the original with its brief. Evaluate each numbered suggestion independently;
it is a proposal, not an established fault. Do not infer source or authorship.
Choose change if you recommend working on the proposed issue now, keep if you
recommend leaving it alone, unsure if you cannot decide. No quota. Give a short
specific reason for each decision. Do not rewrite. Return all numbered decisions
once in the given order as JSON.
"""
METHODS = {
    "direct": "Use your best overall editorial judgment.\n",
    "protect": """First identify what the current wording does for this particular draft,
including any useful tension, omission, sound or ambiguity. Then identify the
concrete reader difficulty or lost effect that the proposal could address.
Recommend change only if the expected gain outweighs the cost of disturbing
what already works. In the reason state that tradeoff.\n"""
}
SCHEMA = record(results=dict(type="array", items=record(
    number=dict(type="integer"), decision=category("change","keep","unsure"),
    reason=dict(type="string"))))
SCHEMAS = {k: SCHEMA for k in METHODS}


def packets():
    jobs = []
    for spec, _, data in base["packets"]():
        root, form, _, cycle = spec["slot"]
        if cycle or form == "excerpt":
            continue
        payload = canonical({k: data[k] for k in ("brief","title","context","original","questions")})
        for arm, instruction in METHODS.items():
            prompt = COMMON + instruction + payload
            for t in (0, 1):
                row = dict(slot=[t, root, form, arm], source_sha256=digest(payload),
                           prompt_sha256=digest(prompt), count=len(data["questions"]))
                jobs.append((row, prompt, payload))
    return sorted(jobs, key=lambda job: (job[0]["slot"][0], job[0]["prompt_sha256"]))


def plan():
    return dict(schema=SCHEMAS, schedule=[r for r, _, _ in packets()],
                protocol=digest((HERE/"PROTOCOL.md").read_text(encoding="utf8")),
                model="gpt-6.1-sol", effort="high", tools=False)


if __name__ == "__main__":
    print(digest(canonical(plan())))
