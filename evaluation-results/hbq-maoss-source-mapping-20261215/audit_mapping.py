"""Audit IDs and story text without decoding the authors' score fields."""
import argparse,collections,csv,hashlib,io,json,os,re,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
CSV_SHA='a8d79a368575e2f51b7f6da9f9b3e148e210313fa6c1fcb31242491406616e00'
XLSX_SHA='cfa5bb5f00ebd4b425083012302e34c177ad9da69e1910714f5233c9c4625e19'
SELECTION_SHA='5ef99e46276bf92092cca3d36ea35da6e7fc97b77ab8472093172ac48b300762'
sha=lambda x:hashlib.sha256(x).hexdigest()
def read(path,pin):
 b=path.read_bytes()
 if sha(b)!=pin:raise ValueError('input checksum differs')
 return b
def records(raw):
 p=0;n=len(raw);row=[]
 while p<n:
  start=p
  if raw[p:p+1]==b'"':
   p+=1
   while p<n:
    if raw[p:p+1]==b'"':
     if raw[p+1:p+2]==b'"':p+=2;continue
     p+=1;break
    p+=1
   else:raise ValueError('unclosed quoted field')
   if p<n and raw[p:p+1] not in (b',',b'\r',b'\n'):raise ValueError('trailing field data')
  else:
   while p<n and raw[p:p+1] not in (b',',b'\r',b'\n'):
    if raw[p:p+1]==b'"':raise ValueError('unexpected quote')
    p+=1
  row.append((start,p))
  if p==n:yield row;return
  if raw[p:p+1]==b',':p+=1;continue
  if raw[p:p+2]==b'\r\n':p+=2
  elif raw[p:p+1] in (b'\r',b'\n'):p+=1
  else:raise ValueError('invalid record ending')
  yield row;row=[]
def field(raw,span):
 a,b=span;v=raw[a:b]
 if v.startswith(b'"'):
  if not v.endswith(b'"'):raise ValueError('invalid field')
  return v[1:-1].replace(b'""',b'"')
 return v
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--csv',type=Path,required=True);ap.add_argument('--workbook',type=Path,required=True);ap.add_argument('--selection',type=Path);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 raw=read(args.csv,CSV_SHA);book=read(args.workbook,XLSX_SHA)
 with zipfile.ZipFile(io.BytesIO(book)) as z:
  if 'xl/sharedStrings.xml' in z.namelist():raise ValueError('unsupported workbook string encoding')
  xml=z.read('xl/worksheets/sheet1.xml')
 workbook={}
 for m in re.finditer(rb'<c\s+r="([AB])(\d+)"[^>]*>.*?</c>',xml,re.DOTALL):
  col=m.group(1).decode('ascii');n=int(m.group(2));element=ET.fromstring(m.group(0));v=element.find('v');text=''.join(t.text or '' for t in element.findall('.//t')) if v is None else v.text or ''
  if col in workbook.setdefault(n,{}):raise ValueError('duplicate cell')
  workbook[n][col]=text
 if workbook.pop(1,None)!={'A':'ID','B':'Story'} or len(workbook)!=152 or any(set(row)!={'A','B'} for row in workbook.values()):raise ValueError('workbook differs')
 byid={sha(row['A'].encode()):(n-2,sha(row['B'].encode())) for n,row in workbook.items()}
 bytext={sha(row['B'].encode()):(n-2,sha(row['A'].encode())) for n,row in workbook.items()}
 bynorm={sha(' '.join(row['B'].split()).encode()):n-2 for n,row in workbook.items()}
 if len(byid)!=152 or len(bytext)!=152 or len(bynorm)!=152:raise ValueError('nonunique workbook keys')
 selected=None
 if args.selection:
  sel=json.loads(read(args.selection,SELECTION_SHA));selected={x['text_sha256'] for x in sel['cases']}
  if len(selected)!=48 or sel['rating_values_used'] is not False:raise ValueError('selection differs')
 spans=list(records(raw));head=spans.pop(0)
 if [field(raw,x).decode('utf-8-sig') for x in head]!=['ID','Story','zmean','orig_index','DSI']:raise ValueError('CSV header differs')
 redacted=bytearray(raw)
 for row in spans:
  if len(row)!=5:raise ValueError('CSV field count')
  for i in (2,4):
   start,end=row[i];redacted[start:end]=b' '*(end-start)
 parsed=list(csv.reader(io.StringIO(redacted.decode('utf-8-sig'),newline=''),strict=True))
 if len(parsed)!=153 or len(spans)!=152:raise ValueError('CSV row count differs')
 counts=collections.Counter();ids=set()
 for s,row in zip(spans,parsed[1:],strict=True):
  if len(row)!=5 or row[0].encode()!=field(raw,s[0]) or row[1].encode()!=field(raw,s[1]) or row[3].encode()!=field(raw,s[3]):raise ValueError('independent CSV parse disagrees')
  idsha=sha(row[0].encode());textsha=sha(row[1].encode());normsha=sha(' '.join(row[1].split()).encode())
  if idsha in ids:raise ValueError('duplicate CSV ID')
  ids.add(idsha)
  try:index=int(row[3])
  except ValueError:raise ValueError('original index invalid')
  counts['rows']+=1;counts['id_found']+=idsha in byid;counts['exact_text_found']+=textsha in bytext;counts['normalized_text_found']+=normsha in bynorm
  counts['id_and_exact_text_same']+=idsha in byid and byid[idsha][1]==textsha
  counts['exact_text_different_id']+=textsha in bytext and bytext[textsha][1]!=idsha
  counts['exact_text_and_original_index_agree']+=textsha in bytext and bytext[textsha][0]==index
  counts['normalized_text_and_original_index_agree']+=normsha in bynorm and bynorm[normsha]==index
  if selected is not None and textsha in selected:
   counts['selected_exact_text_found']+=1;counts['selected_exact_text_different_id']+=bytext[textsha][1]!=idsha;counts['selected_exact_text_and_index_agree']+=bytext[textsha][0]==index
 out={'policy':'maoss_cross_file_mapping_audit_v1','csv_sha256':CSV_SHA,'workbook_sha256':XLSX_SHA,'selection_sha256':SELECTION_SHA if selected is not None else None,'counts':dict(sorted(counts.items())),'rating_and_dsi_values_decoded':False,'notes':['Complete input bytes are read, but CSV rating and DSI fields are redacted before text decoding; workbook parsing selects only ID and story cells.','Index is interpreted as the zero-based workbook data row.','Text and index agreement do not establish DSI calculation provenance, author intent, or which ID namespace is authoritative.']}
 b=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode()
 with args.output.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':sha(b),'counts':out['counts']}))
if __name__=='__main__':main()
