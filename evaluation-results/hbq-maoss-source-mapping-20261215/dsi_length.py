"""Compare DSI association with text-joined and ID-joined length, without human labels."""
import argparse,collections,hashlib,io,json,math,os,re,runpy,statistics,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
def read(path,pin):
 b=path.read_bytes()
 if sha(b)!=pin:raise ValueError('pinned input changed')
 return b
def ranks(values):
 order=sorted(range(len(values)),key=values.__getitem__);r=[0.0]*len(values);i=0
 while i<len(order):
  j=i+1
  while j<len(order) and values[order[j]]==values[order[i]]:j+=1
  for k in range(i,j):r[order[k]]=(i+1+j)/2
  i=j
 return r
def pearson(x,y):
 if len(x)!=len(y) or len(x)<2:raise ValueError('invalid sample')
 a=statistics.fmean(x);b=statistics.fmean(y);xx=sum((v-a)**2 for v in x);yy=sum((v-b)**2 for v in y)
 return None if not xx or not yy else sum((v-a)*(w-b) for v,w in zip(x,y,strict=True))/math.sqrt(xx*yy)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--csv',type=Path,required=True);ap.add_argument('--workbook',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 read(R/'audit_mapping.py','5054782efc0ec03abc7dba250b2218611c78fedd157c0f9044db030f01d165a4');m=runpy.run_path(str(R/'audit_mapping.py'))
 raw=read(args.csv,'a8d79a368575e2f51b7f6da9f9b3e148e210313fa6c1fcb31242491406616e00');book=read(args.workbook,'cfa5bb5f00ebd4b425083012302e34c177ad9da69e1910714f5233c9c4625e19')
 with zipfile.ZipFile(io.BytesIO(book)) as z:xml=z.read('xl/worksheets/sheet1.xml')
 rows={}
 for x in re.finditer(rb'<c\s+r="([AB])(\d+)"[^>]*>.*?</c>',xml,re.DOTALL):
  col=x.group(1).decode();n=int(x.group(2));e=ET.fromstring(x.group(0));q=e.find('v');value=''.join(t.text or '' for t in e.findall('.//t')) if q is None else q.text or ''
  if col in rows.setdefault(n,{}):raise ValueError('duplicate workbook cell')
  rows[n][col]=value
 if rows.pop(1,None)!={'A':'ID','B':'Story'} or len(rows)!=152 or any(set(x)!={'A','B'} for x in rows.values()):raise ValueError('workbook differs')
 byid={sha(x['A'].encode()):x['B'] for x in rows.values()};bytext={sha(x['B'].encode()):x['B'] for x in rows.values()}
 if len(byid)!=152 or len(bytext)!=152:raise ValueError('duplicate input')
 r=m['records'](raw);head=next(r)
 if [m['field'](raw,x).decode('utf-8-sig') for x in head]!=['ID','Story','zmean','orig_index','DSI']:raise ValueError('source header')
 scores=[];text_words=[];id_words=[];text_chars=[];id_chars=[];excluded=collections.Counter()
 for row in r:
  if len(row)!=5:raise ValueError('source fields')
  idsha=sha(m['field'](raw,row[0]));story=m['field'](raw,row[1]).decode('utf8');textsha=sha(story.encode())
  if textsha not in bytext or idsha not in byid:excluded['unmatched_text_or_id']+=1;continue
  try:score=float(m['field'](raw,row[4]).decode('ascii'))
  except ValueError:excluded['non_numeric_dsi']+=1;continue
  if not math.isfinite(score):excluded['nonfinite_dsi']+=1;continue
  idstory=byid[idsha];scores.append(score);text_words.append(len(story.split()));id_words.append(len(idstory.split()));text_chars.append(len(story));id_chars.append(len(idstory))
 if len(scores)!=147:raise ValueError('expected exact common support differs')
 out={'policy':'maoss_dsi_length_alignment_diagnostic_v1','source_csv_sha256':'a8d79a368575e2f51b7f6da9f9b3e148e210313fa6c1fcb31242491406616e00','workbook_sha256':'cfa5bb5f00ebd4b425083012302e34c177ad9da69e1910714f5233c9c4625e19','rows':len(scores),'excluded':dict(sorted(excluded.items())),'pearson':{'dsi_vs_exact_story_words':pearson(scores,text_words),'dsi_vs_id_joined_story_words':pearson(scores,id_words),'dsi_vs_exact_story_characters':pearson(scores,text_chars),'dsi_vs_id_joined_story_characters':pearson(scores,id_chars)},'spearman':{'dsi_vs_exact_story_words':pearson(ranks(scores),ranks(text_words)),'dsi_vs_id_joined_story_words':pearson(ranks(scores),ranks(id_words)),'dsi_vs_exact_story_characters':pearson(ranks(scores),ranks(text_chars)),'dsi_vs_id_joined_story_characters':pearson(ranks(scores),ranks(id_chars))},'human_rating_fields_decoded':False,'limitations':['Association with length is indirect evidence only; it does not independently reconstruct DSI or prove that adjacent scores are correctly assigned.','This is a post-hoc diagnostic on the entire source file, not a model-versus-human evaluation or independent confirmation.','Full workbook and CSV were read as bytes, but only workbook ID/story and CSV ID/story/DSI fields were decoded.']}
 b=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with args.output.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':sha(b),'rows':len(scores),'pearson':out['pearson'],'spearman':out['spearman'],'human_rating_fields_decoded':False}))
if __name__=='__main__':main()
