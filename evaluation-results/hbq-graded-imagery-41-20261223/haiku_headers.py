"""Check expert and novice survey metadata only. Do not read any respondent row."""
import csv
from hashlib import sha256
import io
import json
import re
from pathlib import Path
import sys

FILES = {
    "novice": ("65bad295435c45038ada7f10","f64bcd1a9d2921807834c81ce7faa460c7616724bf25b0525da27dc3fa196a67"),
    "expert": ("65bad29535be2003d6a5053e","516d81631088c2fdad8ec19c3ff7d60f584a563e349dc7eef23f278338008489"),
}


def inspect(raw):
    reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw),encoding="utf-8-sig",newline=""))
    fields,labels = next(reader),next(reader)
    if labels[0] not in ("Start Date","開始日","開始日時"):
        raise ValueError("Expected a question-label row")
    roster = {}
    for key,label in zip(fields,labels,strict=True):
        m = re.fullmatch(r"(\d+)_rating_(\d+)",key)
        if not m:
            continue
        item,axis = map(int,m.groups())
        image, = re.findall(r"Graphic\.php\?IM=(IM_\w+)",label)
        if (item,axis) in roster:
            raise ValueError("Duplicate question")
        roster[item,axis] = image,label.rsplit(" - ",1)[-1].strip()
    return roster


def analyze(exports):
    panels = {}
    for (arm,(_,pin)),raw in zip(FILES.items(),exports,strict=True):
        if sha256(raw).hexdigest()!=pin:
            raise ValueError("Survey export changed")
        panels[arm] = inspect(raw)
    ref = panels["novice"]
    if ref!=panels["expert"]:
        raise ValueError("Different image or question mapping")
    items = {i for i,_ in ref}
    axes = {k for _,k in ref}
    if len(items)!=40 or axes!=set(range(1,7)) or len(ref)!=240:
        raise ValueError("Unexpected survey layout")
    images = set()
    for i in items:
        image, = {ref[i,k][0] for k in axes}
        images.add(image)
    labels = {}
    for k in sorted(axes):
        label, = {ref[i,k][1] for i in items}
        labels[k] = sha256(label.encode()).hexdigest()
    return dict(items=len(items),unique_graphic_ids=len(images),rating_fields_per_form=len(ref),
                identical_item_axis_maps=True,question_label_sha256=labels,
                files={k:dict(osf_id=i,sha256=h) for k,(i,h) in FILES.items()})


if __name__=="__main__":
    print(json.dumps(analyze(Path(p).read_bytes() for p in sys.argv[1:]),indent=2,sort_keys=True))
