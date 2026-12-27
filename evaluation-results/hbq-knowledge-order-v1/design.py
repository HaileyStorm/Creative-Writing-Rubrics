"""Render original disordered fragments with controlled access to one fact."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = "craft.narrative.continuity_and_canon_integrity.knowledge"

# Focus, acquisition and use positions (one-based before swapping), time alternatives,
# acquisition, use, and unrelated fragments in fixed relative order.
CASES = [
    ("Nell's knowledge of the draw", (1,5), ("April 4", "April 8", "April, day illegible"),
     "{}. Nell first learned the result when the secretary unfolded the slip for her. "
     "Of the fifty names in the drum, the one drawn in private was Finch.",
     "April 6. At the microphone Nell already knew it was Finch. She let the audience "
     "wait through the whole of the little overture.",
     ["A single feather from the drum major's hat went sailing past the footlights.",
      "The girl selling programmes worked a pencil down to the paint.",
      "Finch had never liked the overture. It promised the sea and delivered a municipal pond.",
      "After the concert the men took the drum apart to get it through the door."]),
    ("Basil's knowledge of the anonymous artist", (2,6), ("before", "after", "at some point in the same year as"),
     "The studio visit took place {} the midsummer auction. It was on that visit that "
     "the painter of the unsigned orchard finally ceased to be a mystery to Basil: his uncle Leo.",
     "At the midsummer auction Basil was already privy to the painter's identity: Leo. He bid for the frame, "
     "he told himself, for the narrow gilt lip of it.",
     ["The first tree in the painting had its own small patch of shade.",
      "Leo knew the night watchman by name and painted only when the gate was safely chained.",
      "None of the auction catalogues named the artist. They did give the dimensions, twice.",
      "The auctioneer took his lunch standing up, as if the room might go without him."]),
    ("Ida's knowledge of the substituted track", (1,4), ("second", "fourth", "unmarked"),
     "Diary of a five-night festival, {} night. A note under the door gave Ida "
     "her first knowledge of the substitution: the engineer had replaced the applause with rain.",
     "On the third night of the festival Ida was already aware that rain had replaced the applause. "
     "She kept a finger on the fader until the credits ran out.",
     ["In the foyer someone was trying to teach a dog to take a ticket.",
      "The engineer knew the score by heart and had made the change alone before the festival began.",
      "Rain rattled in the metal ashtrays outside the cinema.",
      "The diary had a lock no bigger than a pea and no key."]),
    ("Rafi's knowledge of the missing page number", (2,5), ("one hour before", "one hour after", "the same day as"),
     "The call came {} the library inspection. Until the caller told him, Rafi had no way of knowing "
     "which page had been cut from the sealed volume: page ninety.",
     "During the ten-minute library inspection Rafi knew exactly which page was gone. "
     "He wrote ninety on the back of his hand and kept his fist closed.",
     ["The volume stayed sealed throughout the inspection.",
      "The caller had a voice like paper being pulled from under a door.",
      "On page ninety of a different book, a much younger Rafi had once drawn a ship.",
      "The inspector carried a ruler in a leather case lined with green felt."]),
]

STATES = ("YES","NO","CANNOT_ASSESS")
LOCATOR = dict(type="integer", minimum=0, maximum=6)
SCHEMA = dict(type="object", additionalProperties=False, required=["first","second","verdict"],
              properties=dict(first=LOCATOR, second=LOCATOR, verdict=dict(type="string", enum=list(STATES))))
TASKS = {
    "general": "Identify the two passages most relevant to your decision.",
    "linked": "Identify where the character first learns the fact and where the character "
              "uses or knows it. Compare event times, not the order of disclosure.",
}
SCHEMAS = dict.fromkeys(TASKS, SCHEMA)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(text):
    return sha256(text.encode()).hexdigest()


def packets():
    modules = json.loads((HERE.parents[1]/"registry/all_modules.json").read_bytes())
    question, = [q["text"] for m in modules for g in m["tree"] for q in g["children"]
                 if q.get("id")==KEY and q["pass_answer"]=="YES"]
    out = []
    for n,(focus,positions,times,learn,use,rest) in enumerate(CASES):
        context = ("These are six fragments from one fictional narrative. Fragment numbers "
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
                          " Return their distinct fragment numbers in first and second, using 0 "
                          "for an unavailable citation. Use YES for consistent knowledge, NO for "
                          "a contradiction, CANNOT_ASSESS if the fragments do not settle it. "
                          "Return only JSON.")
                for t in range(2):
                    job = dict(slot=[t,n,state,swap,arm], source_sha256=digest(text),
                               context_sha256=digest(context), prompt_sha256=digest(prompt))
                    out.append((job,prompt,text))
    out.sort(key=lambda x:(x[0]["slot"][0],x[0]["prompt_sha256"]))
    if len(out)!=96 or len({job["prompt_sha256"] for job,_,_ in out})!=48:
        raise ValueError("Schedule differs")
    return out


def plan():
    return dict(schema=SCHEMAS, schedule=[r for r,_,_ in packets()],
                positions=[list(c[1]) for c in CASES], states=list(STATES),
                model="gpt-6.1-sol", effort="high", tools=False,
                protocol=digest((HERE/"PROTOCOL.md").read_text(encoding="utf8")))


if __name__=="__main__":
    print(digest(canonical(plan())))
