"""Print the plan digest for a synthetic feature-to-inference test."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent / "hbq-imagery-swap-v1" / "design.py"))
canonical, digest = base["canonical"], base["digest"]
REMOVE = base["SPLIT"]
BRIDGE = REMOVE.split("Copy line 3")[0] + """Before scoring role, identify one precise feature of line 3 and what a different line asks, asserts or makes us feel. Explain HOW that feature supports, changes or pointedly resists that particular claim. If it answers a question, what answer follows and why? Merely occupying the place of an answer does not establish one. If the link needs a fact not supplied or reasonably implied, or only the mood fits, use role 0 or 1. A specific metaphor or tension can earn 2 or 3 without literal agreement. Do not assume a link exists.
Copy line 3 exactly as quote. Give the connection or missing step in one sentence citing another line by number. Return only JSON with vivid, role, quote and reason."""
SCHEMAS = {arm: base["SCHEMAS"]["split"] for arm in ("remove", "bridge")}
FRESH = [
    (["You asked me at the door\nwhether the tide was rising.\n{}\nI nodded.",
      "You asked me at the door\nwhether the loaf was burning.\n{}\nI nodded."],
     ["Foam climbed another rung of the ladder.",
      "Black smoke curled from the oven seam."]),
    (["I keep telling my sister\nI can be trusted with secrets.\n{}\nShe looks away.",
      "I keep telling my sister\nI am quite over my grief.\n{}\nShe looks away."],
     ["Steam whistles through a pinhole in brass.",
      "Salt stiffens the sleeves of my dress."]),
]


def packets():
    jobs = []
    for block, (frames, lines) in enumerate(base["BLOCKS"] + FRESH):
        if len(set(len(s.split()) for s in lines)) != 1:
            raise ValueError("Word counts differ")
        for frame, template in enumerate(frames):
            for image, line in enumerate(lines):
                poem = template.format(line)
                for arm, task in (("remove", REMOVE), ("bridge", BRIDGE)):
                    if block < 2 and arm == "remove":
                        continue  # Already observed; never dispatch it again.
                    prompt = task + "\n\nPoem:\n" + poem
                    for reading in range(1 if block < 2 else 2):
                        slot = [reading, block, frame, image, arm]
                        jobs.append((dict(slot=slot, source_sha256=digest(poem),
                                          prompt_sha256=digest(prompt)), prompt, poem))
    return sorted(jobs, key=lambda j: (j[0]["slot"][0], j[0]["prompt_sha256"]))


def plan():
    return dict(schema=SCHEMAS, schedule=[row for row, _, _ in packets()],
                model="gpt-6.1-sol", effort="high", tools=False,
                protocol=digest((HERE / "PROTOCOL.md").read_text(encoding="utf8")))


if __name__ == "__main__":
    print(digest(canonical(plan())))
