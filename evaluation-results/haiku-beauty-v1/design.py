"""Bind the public survey labels to current PNGs without parsing respondent rows."""
import csv
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hbq-graded-imagery-41-20261223"))
from haiku_headers import analyze, FILES


def graphic_urls(raw):
    reader = csv.reader(TextIOWrapper(BytesIO(raw),encoding="utf-8-sig",newline=""))
    fields,labels = next(reader),next(reader)
    urls = {}
    for field,label in zip(fields,labels,strict=True):
        m = re.fullmatch(r"(\d+)_rating_[1-6]",field)
        if m:
            i = int(m[1])
            u, = re.findall(r'https://kyotoeducation\.au1\.qualtrics\.com/ControlPanel/Graphic\.php\?IM=IM_\w+',label)
            if urls.setdefault(i,u)!=u:
                raise ValueError("Graphic differs between axes")
    return urls


def inspect(raw):
    with Image.open(BytesIO(raw),formats=["PNG"]) as image:
        if image.width*image.height>4_000_000 or image.n_frames!=1:
            raise ValueError("Unexpected dimensions or animation")
        white = Image.new("RGBA",image.size,"white")
        white.alpha_composite(image.convert("RGBA"))
        gray = white.convert("L")
        mask = gray.point(lambda v: 255 if v<128 else 0)
        box = mask.getbbox()
        if not box or not mask.histogram()[0]:
            raise ValueError("No contrast")
        x,y,u,v = box
        return dict(size=image.size,ink_width=u-x,ink_height=v-y,ink_pixels=mask.histogram()[255],
                    png=sha256(raw).hexdigest(),gray=sha256(gray.tobytes()).hexdigest())


def roster(exports):
    analyze(exports)
    a,b = map(graphic_urls,exports)
    if a!=b or set(a)!=set(range(1,41)) or len(set(a.values()))!=40:
        raise ValueError("Inconsistent items")
    return a


def inventory(exports):
    rows = []
    for i,url in sorted(roster(exports).items()):
        with urlopen(url,timeout=15) as f:
            if f.headers.get_content_type()!="image/png":
                raise ValueError("Expected a PNG")
            rows.append(dict(item=i,**inspect(f.read(2_000_001))))
    return rows


if __name__=="__main__":
    print(json.dumps(inventory([Path(p).read_bytes() for p in sys.argv[1:]]),sort_keys=True,indent=2))
