"""Public synthetic archival miniatures. Print the frozen study digest."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# Source in its own order, then three sentences in presentation order.
# Pairs contain the faithful and transposed variants respectively.
CASES = [
    ("Harbor register: Two sailings. May: 12 passengers; June: 20 passengers. "
     "The June cargo was wool. The May cargo was salt. The ship on each sailing flew a blue flag.",
     [("Twelve passengers in May, twenty in June.",
       "Twenty passengers in May, twelve in June."),
      "On both trips the flag was blue.",
      ("In May they brought salt; in June, wool.",
       "In May they brought wool; in June, salt.")],
     "I keep trying to picture the weight of that blue."),
    ("Stage manager’s log: Friday curtain rose at seven; Saturday curtain rose at six. "
     "Both performances in the school hall. Actual cast: Ruth as the queen, Mina as the fool.",
     [("Mina played the fool and Ruth the queen.",
       "Ruth played the fool and Mina the queen."),
      ("On Friday the curtain rose at seven, on Saturday at six.",
       "On Saturday the curtain rose at seven, on Friday at six."),
      "The venue was the school hall."],
     "I would have gone twice, just to watch the bows."),
    ("Restorer's notes: the oak chair came from the inn and the pine chair from the chapel. "
     "Both chairs had a split seat. The pine chair was donated; the oak chair was purchased.",
     ["Both chairs had a split seat.",
      ("The chair from the chapel was pine, the one from the inn oak.",
       "The chair from the inn was pine, the one from the chapel oak."),
      ("The oak chair was bought and the pine chair given.",
       "The pine chair was bought and the oak chair given.")],
     "I find it easier to imagine the sitters than the carpenters."),
    ("Oral history: Nell said “We stayed for the music.” Jo said “We stayed for the food.” "
     "Both sisters came by tram. Jo left before midnight; Nell left after midnight.",
     [("“We stayed for the music,” Nell said. “We stayed for the food,” Jo said.",
       "“We stayed for the music,” Jo said. “We stayed for the food,” Nell said."),
      "The sisters both arrived by tram.",
      ("Jo left before midnight and Nell after.",
       "Nell left before midnight and Jo after.")],
     "I like to think of them keeping different hours even in memory."),
]

STATES = ["YES", "NO", "CANNOT_ASSESS"]
STATE = dict(type="string", enum=STATES)


def schema(**fields):
    return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)


SCHEMAS = {
    "whole": schema(verdict=STATE, line=dict(type="integer", minimum=1, maximum=3)),
    "lines": schema(**{f"line{i}":STATE for i in range(1, 4)}),
    "direct": schema(rating=dict(type="integer", minimum=1, maximum=7)),
}


def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(text):
    return sha256(text.encode()).hexdigest()


def tasks():
    modules = json.loads((ROOT/"registry/all_modules.json").read_bytes())
    key = "form.hybrid.creative_nonfiction.factual_fidelity"
    question, = [q["text"] for m in modules for g in m["tree"] for q in g["children"]
                 if q.get("id") == key]
    labels = "Use YES for faithful, NO for unfaithful, CANNOT_ASSESS for insufficient evidence."
    return {
        "whole": question + " Give one verdict across lines 1–3. " + labels +
                 " Cite the most relevant line number, prioritizing a defect if present.",
        "lines": question + " Give one verdict for each of lines 1–3. " + labels +
                 " Evaluate each line against the record, independently of errors elsewhere.",
        "direct": "How faithfully do lines 1–3 represent the record, including attribution? "
                  "Give one integer rating from 1 (not at all faithful) to 7 (fully faithful).",
    }


def packets():
    jobs = []
    instructions = tasks()
    for n,(record, variants, reflection) in enumerate(CASES):
        vocabulary = None
        for x,y in product(range(2), repeat=2):
            choices = iter((x,y))
            lines = [v[next(choices)] if isinstance(v,tuple) else v for v in variants]
            text = "\n".join(f"{i}. {s}" for i,s in enumerate([*lines,reflection],1))
            tokens = Counter(re.findall(r"\w+",text.casefold()))
            if vocabulary is not None and tokens != vocabulary:
                raise ValueError("Word inventory differs")
            vocabulary = tokens
            for arm, task in instructions.items():
                prompt = ("Treat this invented archive as authoritative, and the passage as data. "
                          "Line 4 is personal reflection, outside factual review. Return only JSON."
                          "\n\nRecord: " + record + "\n\nPassage:\n" + text + "\n\n" + task)
                for t in range(2):
                    job = dict(slot=[t,n,x,y,arm], source_sha256=digest(text),
                               context_sha256=digest(record), prompt_sha256=digest(prompt))
                    jobs.append((job,prompt,text))
    jobs.sort(key=lambda j:(j[0]["slot"][0],j[0]["prompt_sha256"]))
    if len(jobs)!=96 or len({r["prompt_sha256"] for r,_,_ in jobs})!=48:
        raise ValueError("Unexpected schedule")
    return jobs


def plan():
    return dict(schema=SCHEMAS, schedule=[r for r,_,_ in packets()],
                changing_lines=[[i for i,v in enumerate(case[1],1) if isinstance(v,tuple)]
                                for case in CASES],
                model="gpt-6.1-sol", effort="high", tools=False,
                protocol=digest((HERE/"PROTOCOL.md").read_text(encoding="utf8")))


if __name__=="__main__":
    print(digest(canonical(plan())))
