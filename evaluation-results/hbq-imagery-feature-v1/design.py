"""Cross a fixed object with two features and a plain naming control."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
previous = runpy.run_path(str(HERE.parent / "hbq-imagery-bridge-v1" / "design.py"))
if previous["digest"](previous["canonical"](previous["plan"]())) != (
    "b71bd73ec4e5a593086ddb20b55fd8f4170b173afc5d0a0f28d1aeebdb6a3ba8"
):
    raise ValueError("Original instructions or plan changed")
canonical, digest, SCHEMAS = (previous[k] for k in ("canonical", "digest", "SCHEMAS"))
BLOCKS = [
    (["How could I tell\nit had rained on your walk?\n{}\nYou never said a word.",
      "How could I tell\nyou had walked through the pines?\n{}\nYou never said a word."],
     ["Your coat dripped a dark pool onto the tiles.",
      "Your coat smelled of resin and crushed green needles.",
      "Your coat was there as it usually would be."]),
    (["My brother says\nwe have stopped keeping score.\n{}\nI let him finish.",
      "My brother says\nwe have finally stopped hiding things.\n{}\nI let him finish."],
     ["The table bears two tidy rows of knife notches.",
      "The table holds a secret drawer beneath its lip.",
      "The table is where it has been for years."]),
]


def packets():
    jobs = []
    for b, (frames, lines) in enumerate(BLOCKS):
        if {len(x.split()) for x in lines} != {9}:
            raise ValueError("Feature length differs")
        for c, template in enumerate(frames):
            for i, line in enumerate(lines):
                poem = template.format(line)
                for arm in SCHEMAS:
                    prompt = previous[arm.upper()] + "\n\nPoem:\n" + poem
                    for t in (0, 1):
                        slot = [t, b, c, i, arm]
                        jobs.append((dict(slot=slot, source_sha256=digest(poem),
                                          prompt_sha256=digest(prompt)), prompt, poem))
    return sorted(jobs, key=lambda j: (j[0]["slot"][0], j[0]["prompt_sha256"]))


def plan():
    return dict(schema=SCHEMAS, schedule=[row for row, _, _ in packets()],
                model="gpt-6.1-sol", effort="high", tools=False,
                protocol=digest((HERE / "PROTOCOL.md").read_text(encoding="utf8")))


if __name__ == "__main__":
    print(digest(canonical(plan())))
