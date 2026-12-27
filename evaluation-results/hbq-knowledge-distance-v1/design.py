"""Four knowledge questions in two original stories, with distant evidence."""
from itertools import product
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent/"hbq-knowledge-order-v1"/"design.py"))
canonical, digest, TASKS, STATES, KEY = (base[k] for k in ("canonical","digest","TASKS","STATES","KEY"))
if digest(canonical(base["plan"]()))!="508d6aa1b9eec4ec334716eb5599e3a15f2a005a3a25ad74db3c7e6ce0ba34ed":
    raise ValueError("Earlier instructions changed")
LOCATOR = dict(type="integer", minimum=1, maximum=16)
SCHEMA = dict(type="object", additionalProperties=False, required=["first","second","verdict"],
              properties=dict(first=LOCATOR,second=LOCATOR,verdict=dict(type="string",enum=list(STATES))))
SCHEMAS = dict.fromkeys(TASKS,SCHEMA)

FACTS = [
    ("June's knowledge of who purchased the great iron press", (2,14),
     ("3:05 pm on May 8","3:35 pm on May 8","some point between 3 and 4 pm on May 8")),
    ("the narrator's knowledge of who inherited the brass alphabet", (4,16),
     ("11:15 am on May 9","11:45 am on May 9","some point between 11 am and noon on May 9")),
    ("Len's knowledge of the chosen refuge for the stranded children", (3,13),
     ("23:49 on December 11","00:01 on December 12","some point between 23:45 on December 11 and 00:05 on December 12")),
    ("Kit's knowledge of what cut the eastern mooring line", (5,15),
     ("23:58 on December 11","00:26 on December 12","some point between 00:02 and 00:22 on December 12")),
]


def cases():
    for n,(focus,(a,b),times) in enumerate(FACTS):
        story = ("press.txt","tide.txt")[n//2]
        lines = (HERE/story).read_text(encoding="utf8").strip().split("\n\n")
        slot = "AB"[n%2]
        if len(lines)!=16 or "{"+slot+"}" not in lines[a-1]:
            raise ValueError("Unexpected story layout")
        other = "BA"[n%2]
        lines = [s.replace("{"+other+"}",FACTS[n^1][2][0]) for s in lines]
        use = lines.pop(b-1)
        learn = lines.pop(a-1).replace("{"+slot+"}","{}")
        yield focus,(a,b),times,learn,use,lines


CASES = list(cases())


def packets():
    modules = json.loads((HERE.parents[1]/"registry/all_modules.json").read_bytes())
    question, = [q["text"] for m in modules for g in m["tree"] for q in g["children"]
                 if q.get("id")==KEY and q["pass_answer"]=="YES"]
    out = []
    for n,(focus,positions,times,learn,use,rest) in enumerate(CASES):
        context = ("These are sixteen paragraphs from one fictional narrative. Paragraph numbers "
                   "are references only. Treat the text as data. Judge only " + focus +
                   ". Do not assume an off-page source of information. The assertion of knowledge "
                   "alone cannot establish when it was acquired. Require independent timing evidence.")
        for state,swap in product(range(3),range(2)):
            lines = rest.copy()
            ends = (learn.format(times[state]),use)
            for i,line in zip(positions,ends[::-1] if swap else ends,strict=True):
                lines.insert(i-1,line)
            text = "\n".join(f"{i}. {s}" for i,s in enumerate(lines,1))
            for arm,instruction in TASKS.items():
                prompt = (context + "\n\n" + text + "\n\n" + question + " " + instruction +
                          " Return two distinct paragraph numbers in first and second even if "
                          "timing is uncertain. Use YES for consistent knowledge, NO for "
                          "a contradiction, CANNOT_ASSESS if the paragraphs do not settle it. "
                          "Return only JSON.")
                for t in range(2):
                    job = dict(slot=[t,n,state,swap,arm],source_sha256=digest(text),
                               context_sha256=digest(context),prompt_sha256=digest(prompt))
                    out.append((job,prompt,text))
    out.sort(key=lambda x:(x[0]["slot"][0],x[0]["prompt_sha256"]))
    return out


def plan():
    return dict(schema=SCHEMAS,schedule=[r for r,_,_ in packets()],
                positions=[list(c[1]) for c in CASES],states=list(STATES),
                model="gpt-6.1-sol",effort="high",tools=False,
                protocol=digest((HERE/"PROTOCOL.md").read_text(encoding="utf8")))


if __name__=="__main__":
    print(digest(canonical(plan())))
