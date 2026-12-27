"""Transfer test: competing witnesses and absent acquisition evidence."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent/"hbq-knowledge-order-v1"/"design.py"))
canonical, digest = base["canonical"], base["digest"]
if digest(canonical(base["plan"]())) != "508d6aa1b9eec4ec334716eb5599e3a15f2a005a3a25ad74db3c7e6ce0ba34ed":
    raise ValueError("Original rendering contract changed")
packets, STATES, TASKS, SCHEMAS = (base[k] for k in ("packets","STATES","TASKS","SCHEMAS"))

# Each variant replaces a whole scene. In the third, the scene belongs to
# a different witness. Keep the same renderer, including the zero option.
CASES = [
    ("Inez's knowledge of the winning ticket number", (2,6),
     ("Inez", "Inez", "Felix"), "{}",
     "At ten minutes to nine on raffle night Inez knew the winning number was 316. She wrote it in icing on a bun.",
     ["The printer knew how many tickets had been sold. She would not say how many had gone to her sisters.",
      "At six Felix first heard the name of the charity. The band drowned out the rest.",
      "At half past seven on raffle night the treasurer knew the winning ticket was 316. He sat alone in the office, polishing his glasses.",
      "Inez first learned the price of a bun from the girl at the counter. She paid in coppers."]),
    ("Bao's knowledge of the new berth for the Gull", (1,4),
     ("Bao", "Bao", "Min"), "{}",
     "On the third morning of the strike, Bao knew the Gull had been moved to berth six. He sent the van there.",
     ["At dawn on the first day of the strike the pilot knew the Gull was in berth six. He took his breakfast on deck.",
      "Min first learned of the strike when the little ferry failed to come.",
      "Bao knew the Swan was in berth six the previous winter. The sisters had painted her name over the old one.",
      "The dispatch book had a page for every ship. In the rain its blue rules came off on your fingers."]),
    ("Sal's knowledge of the combination of the archive safe", (3,6),
     ("Sal", "Sal", "Vic"), "{}",
     "At noon on April 1 Sal knew the archive safe took 0407. She dialed the four digits with her thumbnail.",
     ["Vic knew the combination of the safe downstairs. That was where they kept the good stamps.",
      "The director first learned the archive combination, 0407, in February. He rehearsed it on a dead telephone.",
      "Sal first learned the door code, 0407, in January. There were six locks in the building and some of the numbers coincided.",
      "The archive had one window facing a brick wall. A fern grew out of the mortar."]),
    ("Otis's knowledge of the destination on the sealed order", (1,5),
     ("Otis", "Otis", "May"), "{}",
     "With two hours left until departure, Otis knew the sealed order named Rye. He pencilled Rye on his cuff.",
     ["May knew Rye was the destination on last year's order. She kept the old envelope in a biscuit tin.",
      "Five hours before departure the colonel first learned that the sealed order named Rye. He locked himself in the map room.",
      "Otis first heard of Rye at school. He could still draw the river from memory.",
      "The station clock had lost its minute hand. The porter kept time by the radio."]),
]

SCENES = [
    ("{} first learned that ticket 316 had won from a private call at {} on raffle night.", "a quarter past eight", "five past nine"),
    ("{} first learned of the Gull's move to six on the {} morning of the strike, from a note under the door.", "second", "fourth"),
    ("{} first learned the archive safe took 0407 at midnight as {} began, reading a slip by torchlight.", "April 1", "April 2"),
    ("{} first learned the sealed order named Rye from a private briefing {} before departure.", "three hours", "one hour"),
]
for i, (case, (template, early, late)) in enumerate(zip(CASES, SCENES, strict=True)):
    focus, positions, people, learn, use, rest = case
    variants = tuple(template.format(who, when) for who, when in zip(people,(early,late,early),strict=True))
    CASES[i] = focus, positions, variants, learn, use, rest
base["CASES"][:] = CASES


def plan():
    return dict(base["plan"](), protocol=digest((HERE/"PROTOCOL.md").read_text(encoding="utf8")))


if __name__=="__main__":
    print(digest(canonical(plan())))
