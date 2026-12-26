"""Cross opening question, sensory image and final action independently."""
from itertools import product
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
prior = runpy.run_path(str(HERE.parent / "hbq-imagery-bridge-v1" / "design.py"))
canonical, digest = prior["canonical"], prior["digest"]
if digest(canonical(prior["plan"]())) != "b71bd73ec4e5a593086ddb20b55fd8f4170b173afc5d0a0f28d1aeebdb6a3ba8":
    raise ValueError("Feature prompt source changed")

BLOCKS = [
    ("In the hour before dawn",
     ["is the baby awake?", "is the water boiling?"],
     ["A small fist drums against the cot rails.",
      "Steam rattles the lid of the copper pot."],
     ["I wind the little mobile above the crib.",
      "I pour a slow circle over the grounds."]),
    ("At the edge of town",
     ["has the frost come?", "has the bus arrived?"],
     ["White crystals fur the handle of my gate.",
      "Pneumatic doors sigh beneath a glowing route number."],
     ["I spread old sheets over the tender beans.",
      "I fish my fare from my coat pocket."]),
]

TWO = prior["BRIDGE"].split("role:")[0].replace("two separate", "three separate") + """Check two connections separately. For each, consider the actual sensory feature, not just the object named. Imagine the other connection is unavailable.
answer: With line 4 hidden, does line 3 give evidence for an answer to the opening question? Either yes or no can be supported.
action: With the question hidden, does line 3 supply a specific motive or occasion for the action in line 4?
For each: 0 no supported link; 1 atmosphere or loose association only; 2 a specific plausible link; 3 a decisive clue or motive. Do not invent missing events or assume either link exists. A link to one end need not be a link to the other.
Copy line 3 exactly as quote. Explain both scores in one sentence. Return only JSON with vivid, answer, action, quote and reason."""
TASKS = {"bridge": prior["BRIDGE"], "two": TWO}
schema = prior["SCHEMAS"]["bridge"]
props = schema["properties"]
fields = {k: props["role"] if k in ("answer", "action") else props[k]
          for k in ("vivid", "answer", "action", "quote", "reason")}
SCHEMAS = {"bridge": schema, "two": dict(schema, properties=fields, required=list(fields))}


def packets():
    jobs = []
    for b, (opening, questions, images, actions) in enumerate(BLOCKS):
        for options in (questions, images, actions):
            if len({len(s.split()) for s in options}) != 1:
                raise ValueError("Word counts changed")
        for q, i, a in product(range(2), repeat=3):
            poem = "\n".join((opening, questions[q], images[i], actions[a]))
            for arm, task in TASKS.items():
                prompt = task + "\n\nPoem:\n" + poem
                for t in (0, 1):
                    row = dict(slot=[t, b, q, i, a, arm], prompt_sha256=digest(prompt),
                               source_sha256=digest(poem))
                    jobs.append((row, prompt, poem))
    return sorted(jobs, key=lambda j: (j[0]["slot"][0], j[0]["prompt_sha256"]))


def plan():
    return dict(schema=SCHEMAS, schedule=[r for r, _, _ in packets()],
                model="gpt-6.1-sol", effort="high", tools=False,
                protocol=digest((HERE / "PROTOCOL.md").read_text(encoding="utf8")))


if __name__ == "__main__":
    print(digest(canonical(plan())))
