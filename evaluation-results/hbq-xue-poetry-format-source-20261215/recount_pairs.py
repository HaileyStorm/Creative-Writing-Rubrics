"""Independently recount paired-format metadata, without using rating values."""
import argparse, collections, hashlib, io, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as E

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source',type=Path,required=True)
args=parser.parse_args()
raw=args.source.read_bytes()
if hashlib.sha256(raw).hexdigest()!='89855eda2d06fa553cf60a975ccdd1217ef434cc85ec24af0df63f3bdd6ead2c': raise ValueError('source mismatch')
n='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    strings=[''.join(t.text or '' for t in node.iter(n+'t')) for node in E.fromstring(z.read('xl/sharedStrings.xml'))]
    document=E.fromstring(z.read('xl/worksheets/sheet1.xml'))
    seen=set()
    for row in document.iter(n+'row'):
        if row.get('r')=='1':continue
        cells={}
        for cell in row.findall(n+'c'):
            col=''.join(x for x in cell.get('r','') if x.isalpha())
            if col not in {'A','C','D','F'}:continue
            val=cell.findtext(n+'v')
            cells[col]=strings[int(val)] if cell.get('t')=='s' else val
        key=(cells['A'],cells['C'],cells['F'],cells['D'])
        if key in seen:raise ValueError('duplicate key')
        seen.add(key)
    paired=collections.Counter()
    for person,lang,poem,form in seen:
        if form=='Poem' and (person,lang,poem,'Para') in seen:paired[lang]+=1
    if len(seen)!=3541 or dict(paired)!={'CN':1033,'EN':710}:raise ValueError('pair recount mismatch')
print(json.dumps({'rows':len(seen),'paired_by_language':dict(paired),'matches_primary':True}))
