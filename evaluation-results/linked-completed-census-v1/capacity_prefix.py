"""Provider-free census of a pinned local reservation prefix and recent outputs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

PREFIX = "fe2c9e7b8fb95c95d99a863362e47459ecb7b25a1ffa7ad293d5d0efc391efb5"
HOLDS = "3dc6dfd6b56648520722df679dacdfa90e08ad628fbf061c2a90648c2ae62d85"
IMAGES = {
    5012: ("predictions-v1.private.json", "6abc45d89e6d8dc1cfbc3832422b88265c49ddae1ef36209012f950750b6d46d"),
    5135: ("repeat-v1.private.json", "00cf04559aae67e37b86de10e4f2718d23eeb1769837a6d1f054bca22b90fbb9"),
}
STUDIES = {
    4916: ("poetry_probe", 96, "67425a844aec464ba004c0e229e77a1910535dec90c3e2a9cb4309eea260e94c"),
    5012: ("imagery", 123, "83173af35a1739ff06ecec7b48e52a88fc3be2985696a05d0a56c452724db7bb"),
    5135: ("imagery_repeat", 123, "75c44ec5f3e6d35011fea2c1f008bed5bd1956428567cde0bc019dba3f357337"),
    5258: ("context_cross", 24, "693c8208d1d9637e91896b12461e06f2753644690fe0ad8b7666888ca1413231"),
    5282: ("detail_cross", 48, "2aafeaac62c00add18087d6c7d5820a7daf9426af8308f72d559a0a8773f834e"),
    5330: ("revision_triples", 48, "47f48f55f9b37cda0619348a91d4b542549528d768b85a8fc5ebf7f4457a68eb"),
    5378: ("revision_targets", 24, "26ca3e3c0624b46178a6575fb2bb3bf8647eb413ad60c14ef54548bb409b4b83"),
    5402: ("imagery_swap", 16, "62b28f0c13f8692bd20ee786fc5f4919f92d533d5faa751a864d652631e35440"),
    5418: ("imagery_bridge", 40, "1fecee1d254716d447ca8d2fb5c3fb3f6676d6d60a26636c45a57244cb2f8957"),
    5458: ("imagery_feature", 48, "9f3110b81e1ca8a972514eb352c51bd360308807100a2d66e6e390740705b6cb"),
    5506: ("metaphor_context", 176, "ca0851e5860366986a3bda9531d06d25687a371f4d94e2503f64c4ddb6039780"),
    5682: ("revision_triage", 32, "9ae7047ae8bd1dc90f924bb36b96a6e78f21888f9a3393face4cd1e78d4c6e07"),
    5714: ("imagery_increment", 32, "c3ae89b0626c75004ca49a52405e3249b394f5e2f9776c2ee701434b8daa054c"),
    5746: ("control_imagery", 162, "fd84bd5a03d32b9d91d30143b7cece2117ef67a736ffead9e74ae8a21620bef5"),
    5908: ("script_nonfiction", 192, "74aeaf6c580eab2ba99fe7a6ffcb51bf525aeda90dfc6031e25a286efa240c67"),
    6100: ("imagery_two_links", 64, "810ffc99a05c7115e57bc7de45b1f0f563f48a989ffd7d2394cb495d34356ff7"),
    6164: ("nonfiction_repair", 96, "8b50a465e83057ccf14fda2e1cfc2e468b9235d8606bf76b2fb8ed970adcd1ea"),
    6260: ("knowledge_order", 96, "7639a2b65fbd454c66f71dab3921142d356755291076e22ed15f6efc2558debb"),
    6356: ("knowledge_transfer", 96, "499cc5aa7714d1d1bcf80467d68be1b3f36e381c0c22d8929177ca983f7a7deb"),
    6452: ("knowledge_distance", 96, "496aa2f6a3d409bf4a9aa58cf5c9d5fd54fd5772ebf0fb45a48ffbd5f8489cb7"),
    6548: ("voice_preservation", 96, "16ad38bf012384cdb661e58bfa27df27fdfaa3b2eb19d94f9ff438b876aa9fe3"),
    6644: ("voice_crossover", 96, "cda1b2934a96a40720495a2ce4d99d879c58d15d2d14f959f2d6e32f37bb9b65"),
}
LAST = max(first+n-1 for first, (_,n,_) in STUDIES.items())


def need(ok, label):
    if not ok:
        raise ValueError(label)


def digest(b):
    return sha256(b).hexdigest()


def read(path, pin):
    raw = path.read_bytes()
    need(digest(raw) == pin, "Changed " + path.name)
    return json.loads(raw)


def inventory(root):
    records = {}
    for d in root.iterdir():
        if not d.is_dir() or "fixture" in d.name.lower():
            continue
        for p in d.glob("capacity*.json"):
            match = re.fullmatch(r"capacity(\d+)-.*\.json", p.name)
            if not match or not 35 <= (i := int(match[1])) <= LAST:
                continue
            need(i not in records, "Duplicate reservation")
            raw = p.read_bytes()
            records[i] = (p, digest(raw), len(raw), json.loads(raw))
    need(sorted(records) == list(range(35,LAST+1)), "Incomplete prefix")
    links = Counter()
    lines = []
    for i,(path,h,size,r) in sorted(records.items()):
        lines.append(f"{i} {path.parent.name} {h}\n")
        need(r["position"] == r["limit"] == i == r["retained_prior_positions"]+1, "Position mismatch")
        if i > 35:
            _,previous,length,_ = records[i-1]
            key, = [k for k in ("prior_sha256","prior_position_sha256","prior_commit_sha256","prior") if k in r]
            expected = dict(bytes=length,sha256=previous) if key=="prior" else previous
            need(r[key] == expected, "Broken predecessor")
            links[key] += 1
    need(digest("".join(lines[:5401-35+1]).encode()) == PREFIX, "Historical reservation snapshot changed")
    snapshot = digest("".join(lines).encode())
    need(digest("".join(lines[:5505-35+1]).encode()) ==
         "48f29aa1d9ec1a177ca7161e69fb8923c7ad359cf8aa8e2114b8675825ec3be6",
         "Imagery reservation snapshot changed")
    need(digest("".join(lines[:5681-35+1]).encode()) ==
         "8f46e28000b9203ff17bf9782a05e2e6282f23e4f7013045c606559f269dde46",
         "Metaphor reservation snapshot changed")
    need(digest("".join(lines[:5713-35+1]).encode()) ==
         "1fac9cef0be4eee83e1f4d5fec9bf45040145a7b3e3037578ea86d8be72631d0",
         "Revision reservation snapshot changed")
    need(digest("".join(lines[:5745-35+1]).encode()) ==
         "7199678906a857bb60411f00f7225cc71c7c5772fa616ce20a6d6b69b4bd6687",
         "Sensory increment reservation snapshot changed")
    need(digest("".join(lines[:5907-35+1]).encode()) ==
         "514ebeb3c55f0222b2d815b0389f7bbc295f02696066fb17e1b703378524c441",
         "Control reservation snapshot changed")
    need(digest("".join(lines[:6099-35+1]).encode()) ==
         "fbae388701168d41a21a9f4507e7bfb8df4c6e88df5a5060ecd627ab3618b1af",
         "Script and nonfiction reservation snapshot changed")
    need(digest("".join(lines[:6163-35+1]).encode()) ==
         "6fc61dfc2b72335f46bd5b1742b8e17bb818ffa5fe4f5f99bd92be5d8ed85856",
         "Two-link reservation snapshot changed")
    need(digest("".join(lines[:6259-35+1]).encode()) ==
         "9d85625e2d582b0d340816fc6fa41c612431829026aacef48621b0a9de151b40",
         "Repair reservation snapshot changed")
    need(digest("".join(lines[:6355-35+1]).encode()) ==
         "9452b40d6ed8df45b79335d099420a457556e98fe2d030e7fd1fdce0db5fa6e5",
         "Knowledge order reservation snapshot changed")
    need(digest("".join(lines[:6451-35+1]).encode()) ==
         "961a195fd7815a8063261b44f150df725aa1c0b1d9b597cce26837968083e5d1",
         "Knowledge transfer reservation snapshot changed")
    need(digest("".join(lines[:6547-35+1]).encode()) ==
         "638335647fe61636b3d49505d0385522ced41ff262d27587b06919aedd1ee497",
         "Distant knowledge reservation snapshot changed")
    need(digest("".join(lines[:6643-35+1]).encode()) ==
         "0eb9ae8c755744bb269a9fd39c63733f755eafeb3b2750d182518f42f4a55b38",
         "Voice preservation reservation snapshot changed")
    need(snapshot == "0de47e2763d346e996c73d05a8cbc6118e3d0cbf9cd22323eeb5a76ee44ae17b",
         "Extended reservation snapshot changed")
    anchor = root/"psychdepth-after-two-stops-20261204/cases005-061-v1/capacity34/allocation"
    commit = read(anchor/"commit.json", records[35][3]["prior_commit_sha256"])
    intent = read(anchor/"intent.json", commit["intent_sha256"])
    need(commit["position"] == intent["position"] == 34 and commit["retained"] == 33 and
         commit["scope_sha256"] == intent["scope_sha256"], "Predecessor differs")
    folders = {v[0].parent for v in records.values()}
    held = sorted((p.relative_to(root).as_posix(),digest(p.read_bytes()))
                  for d in folders for p in d.glob("*/held.json"))
    need(digest("".join(f"{k} {h}\n" for k,h in held).encode()) == HOLDS, "Hold inventory changed")
    linked = 0
    for name,h in held:
        r = read(root/name,h)
        need(r["automatic_resend"] is False and
             r.get("old_positions_released",r.get("capacity_released")) is False, "Hold flags")
        if r.get("latest_allocated_position"):
            tail = r["latest_allocated_position"]
            need(records[tail["position"]][1] == tail["sha256"], "Hold tail mismatch")
            linked += 1
    return records, dict(snapshot=snapshot, first=35, last=LAST, reservations=len(records),
                         directories=len(folders), links=links, holds=len(held), hold_snapshot=HOLDS,
                         holds_with_latest_link=linked, holds_without_latest_link=len(held)-linked,
                         predecessor_position=34, predecessor_state=commit["state"],
                         historical_not_adjudicated=4916-35)


def image(case, r, h, states, projection):
    arm = r["arm"]
    mark = read(case/(arm+".admitted.json"), projection[arm]["admission_sha256"])
    need(mark["case"] == r["case"] and mark["arm"] == arm and mark["last_position"]["sha256"] == h,
         "Image allocation mismatch")
    seal = mark["seal"]
    need(json.loads((case/"completed.json").read_bytes())[arm] == seal, "Case differs")
    cwd = case/arm
    if arm == "cwr":
        entry = read(cwd/"responses/batch-0001.json", seal["checkpoint_sha256"])
        need(entry["accepted_attempt"] == 1 and entry["rejected_chain"] == {"count":0,"head_sha256":None} and
             entry["effective_prompt_sha256"] == r["prompt_sha256"], "Unexpected checkpoint")
        raw = (cwd/"verdicts.jsonl").read_bytes()
        need(digest(raw) == seal["verdicts_sha256"], "Changed leaves")
        leaves = list(map(json.loads, raw.splitlines()))
        need(len(leaves) == 6 and leaves == entry["normalized_verdicts"] and
             [v["question_id"] for v in leaves] == entry["question_ids"], "Leaf membership differs")
        states.update(v["verdict"] for v in leaves)
        return cwd,entry["provider"],entry["response_sha256"],None
    start = json.loads((cwd/"started.json").read_bytes())
    need(start == dict(attempt=1,prompt_sha256=r["prompt_sha256"]), "Changed image start")
    return cwd,read(cwd/"provider.json",seal["provider_sha256"]),seal["response_sha256"],None


def public_scores(name, pin, count):
    study = "hbq-" + name.replace("_","-") + "-v1"
    path = Path(__file__).resolve().parents[1]/study/"results.json"
    data = json.loads(path.read_bytes())
    need(data["terminal_sha256"] == pin and len(data["rows"]) == count, "Public run differs")
    return data


def recent(records, projections, metaphor_path, controls_path):
    sessions, prompts, messages, output = set(), Counter(), Counter(), {}
    for first,(name,n,pin) in STUDIES.items():
        folder = records[first][0].parent
        live = folder/"live-v1"
        terminal = read(live/"terminal.json",pin)
        need(not (live/"held.json").exists() and terminal["automatic_resend"] is False
             and terminal["old_positions_released"] is False, "Unexpected terminal state")
        end = records[first+n-1][1]
        is_image = first in IMAGES
        if name == "control_imagery":
            scores = read(controls_path, "4aced721846d716ac72511040d6e49850a8c991cc587836a0d44d3ce8e58e62d")
            need(scores["terminal_sha256"] == pin and len(scores["rows"]) == n, "Control replay differs")
        elif name == "metaphor_context":
            scores = read(metaphor_path, "62a83e7d4e11fe08a6a3f5ea7b9cc2c7d233122f5b5e785899875b127b471cba")
            need(scores["terminal_sha256"] == pin and len(scores["rows"]) == n, "Different metaphor replay")
        else:
            public = (5402, 5418, 5458, 5682, 5714, 5908, 6100, 6164, 6260, 6356, 6452, 6548, 6644)
            scores = public_scores(name,pin,n) if first in public else None
        if is_image:
            file, commitment = IMAGES[first]
            projection = read(projections/file,commitment)
            need(projection["outcome_sha256"] == pin and projection["replayed_native_receipts"] == n,
                 "Different image replay")
            need(terminal["completed_arms"] == n and terminal["completed_cases"] == 41 and
                 terminal["status"] == "completed" and terminal["latest_allocated_position"]["sha256"] == end,
                 "Incomplete image panel")
        else:
            start = read(live/"started.json",terminal["start"])
            need(start["first"] == first and start["planned"] == n == len(terminal["completed"])
                 and terminal["last"] == end and start["prior"] == records[first-1][1], "Incomplete run")
        states, local, arms = Counter(), Counter(), Counter()
        for offset in range(n):
            p,h,_,r = records[first+offset]
            need(p.parent == folder and r["automatic_resend"] is False and
                 r["old_positions_released"] is False, "Study or flags differ")
            if is_image:
                item = projection["rows"][r["case"]-1]
                need(item["ordinal"] == r["case"], "Case order differs")
                cwd,provider,response,sid = image(live/f"case-{r['case']:03d}",r,h,states,item)
                arms[r["arm"]] += 1
            else:
                cwd = live/f"reading-{offset+1:03d}"
                mark = read(cwd/"completed.json",terminal["completed"][offset])
                begin = json.loads((cwd/"started.json").read_bytes())
                need(mark["capacity_sha256"] == h and begin == dict(attempt=1,capacity_sha256=h,
                     prompt_sha256=r["prompt_sha256"]), "Reading allocation mismatch")
                provider = read(cwd/"provider.json",mark["provider_sha256"])
                response,sid = mark["response_sha256"],mark["session_sha256"]
            schema = "responses/schemas/batch-0001.json" if r.get("arm") == "cwr" else "schema.json"
            need(digest((cwd/schema).read_bytes()) == r["schema_sha256"], "Schema mismatch")
            meta = provider["reported"]
            session = meta["session_id"]
            need(isinstance(session,str) and session.strip() and session not in sessions and
                 (sid is None or digest(session.encode()) == sid), "Session identity mismatch")
            need((meta["model"],meta["reasoning_effort"]) == ("gpt-6.1-sol","high"), "Model mismatch")
            a = provider["provider_artifacts"]["codex_message"]
            path = cwd/"responses/batch-0001.attempt-0001.message.json"
            need((cwd/a["path"]).resolve() == path.resolve() and path.stat().st_size == a["bytes"]
                 and digest(path.read_bytes()) == response == a["sha256"], "Response mismatch")
            if scores:
                row = scores["rows"][offset]
                value = json.loads(path.read_bytes())
                value.pop("reason",None)
                if name == "revision_triage":
                    for decision in value["results"]:
                        del decision["reason"]
                if name == "imagery_two_links":
                    value.pop("quote")
                if name == "control_imagery":
                    value.pop("quote", None)
                    need(row["session_sha256"] == sid and row["response_sha256"] == response
                         and row["source_sha256"] == r["source_sha256"]
                         and row["presented_sha256"] == r["presented_sha256"], "Control binding differs")
                need(scores["plan"] == r["plan_sha256"] and row["slot"] == r["slot"]
                     and row["prompt_sha256"] == r["prompt_sha256"]
                     and row["scores" if first>=5746 else "result"] == value,
                     "Projected score does not match receipt")
                arms[r["slot"][-1]] += 1
            sessions.add(session)
            messages[response] += 1
            local[r["prompt_sha256"]] += 1
        prompts.update(local)
        output[name] = dict(first=first,last=first+n-1,completed=n,distinct_prompts=len(local),
                            terminal=pin,arms=arms,binary_states=states)
    return dict(completed=sum(prompts.values()), distinct_sessions=len(sessions),
                distinct_messages=len(messages), distinct_prompts=len(prompts),
                prompt_multiplicity=Counter(prompts.values()), studies=output)


if __name__ == "__main__":
    rows, summary = inventory(Path(sys.argv[1]))
    print(json.dumps(dict(prefix=summary,recent=recent(rows,*map(Path, sys.argv[2:]))),
                     indent=2,sort_keys=True))
