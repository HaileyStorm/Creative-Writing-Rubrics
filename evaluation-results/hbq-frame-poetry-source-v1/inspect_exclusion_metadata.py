"""Summarize exclusion-field encodings without exposing IDs or ratings."""
import argparse, collections, hashlib, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as E

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
p=args.source
raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='e9197d58e9f806cccc994f7db12b5de087f02e38bb1bb941c49f2ae0231df348': raise ValueError('workbook changed')
n='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
with zipfile.ZipFile(p) as z:
 strings=[''.join(t.text or '' for t in x.iter(n+'t')) for x in E.fromstring(z.read('xl/sharedStrings.xml'))]
 root=E.fromstring(z.read('xl/worksheets/sheet2.xml'))
 counters={k:collections.Counter() for k in ('Lang','Recog','Condition')}
 columns={'E':'Lang','F':'Recog','G':'Condition'}
 for row in root.findall('.//'+n+'row')[1:]:
  values={''.join(c for c in cell.get('r','') if c.isalpha()):cell for cell in row.findall(n+'c')}
  for col,label in columns.items():
   cell=values.get(col);v=None if cell is None else cell.findtext(n+'v')
   if v is not None and cell.get('t')=='s':v=strings[int(v)]
   normalized='' if v is None else v.strip().casefold()
   known={'','yes','no','english','non-english','native','non-native','text','audio','combined','1','0','true','false'}
   counters[label][normalized if normalized in known else '<other>']+=1
result={'source_sha256':hashlib.sha256(raw).hexdigest(),'field_value_counts':{k:dict(v) for k,v in counters.items()},
        'individual_identifiers_or_ratings_output':False,
        'limitations':['Unknown values suppressed; labels do not establish manuscript exclusion rules.']}
out=args.output
b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
with out.open('xb') as f:f.write(b)
print(json.dumps(result,sort_keys=True))
print('sha256',hashlib.sha256(b).hexdigest())
