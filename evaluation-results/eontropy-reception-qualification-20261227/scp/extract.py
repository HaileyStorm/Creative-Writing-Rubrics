"""Conservative source-only first pass for explicitly attributed Wikidot tales.
No network rendering/includes or images. Complex pages remain pending; no claims
about all page-specific permissions or historical split, no fitting.
"""
from pathlib import Path
import re,json,collections,hashlib,unicodedata,statistics
import pyarrow.parquet as pq
P=Path(__file__).resolve().parent.parent;O=P/'reviewed-plain';T=O/'texts';T.mkdir(exist_ok=True)
rows={r['url']:r for r in map(json.loads,(P/'tale-reception-manifest.jsonl').open()) if r['credited_authors']}
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
boxpat=re.compile(r'(?is)\[\[include\s+(?:\:scp-wiki:)?component:license-box(?=\s|\||\]\])[\s\S]*?\[\[include\s+(?:\:scp-wiki:)?component:license-box-end\s*\]\]')
# Only harmless styling which has no generated text or external source.
safe_includes=re.compile(r'(?im)^\s*\[\[include\s+(?:\:scp-wiki:)?(?:theme:[a-z0-9_-]+|component:author-label-source|component:adult-content-warning|component:toggle-sidebar(?:-bhl)?)\s*\]\]\s*$')
simple_rate=re.compile(r'(?im)^\s*\[\[module\s+Rate\s*\]\]\s*$')
# Simple formatting links only, not transclusion. Reject external and file links.
linkpat=re.compile(r'\[\[\[([^\[\]\n|]+?)(?:\|([^\[\]\n]+))?\]\]\]')
wrapped=re.compile(r'(?i)\[\[/?(?:span|size|style|div|div_)(?:\s+[^\[\]\n]*)?\]\]')
complexpat=re.compile(r'(?i)\[\[/?(?:include|module|image|table|row|hcell|cell|tabview|tab|collapsible|code|iframe|embed|html|footnote|footnoteblock|audio|video)\b')
rightsflag=re.compile(r'(?i)\b(?:lyrics?|soundtrack|song lyrics|music|copyright|third.party|creative commons|used with permission|all rights reserved|public domain|illustration|image|photograph|artwork|adapted from|written by|based on)\b')
bodyrights=re.compile(r'(?im)^\s*(?:lyrics? by|song by|music by|copyright\b|credit(?:s)?\s*:|source\s*:|image[s]?\s*:|artwork\s*:|used with permission\b)')
passed=[];rejected=[]
for x in pq.read_table(P/'pages.parquet',columns=['url','source','attributions','parent_url']).to_pylist():
 if x['url'] not in rows: continue
 r=rows[x['url']];t=x['source'];assert sha(t)==r['source_sha256_utf8']
 reasons=[]; boxes=list(boxpat.finditer(t))
 if len(boxes)!=1: reasons.append('missing_or_multiple_exact_license_blocks')
 box=boxes[0].group() if len(boxes)==1 else ''
 if rightsflag.search(box):reasons.append('license_box_external_asset_or_text_rights_review')
 # Co-author group is stable from explicit credited author names, but full canon graph must be built separately.
 if 'co-authored' in r['tags'] and len(r['credited_authors'])<2:reasons.append('coauthored_tag_incomplete_credit')
 if 'rewritable' in r['tags'] and not any(a.get('type')=='REWRITE' for a in json.loads(x['attributions'] or '[]')):reasons.append('rewrite_attribution_pending')
 if set(r['tags']) & {'illustrated','audio','audio-adaptation','translated'}:reasons.append('non_plain_text_or_translation')
 if not reasons:
  t=boxpat.sub('',t);t=simple_rate.sub('',t);t=safe_includes.sub('',t)
  if complexpat.search(t):reasons.append('complex_markup_or_transclusion')
  if re.search(r'(?i)https?://|file:|\[\[\!--|\[\[!--',t):reasons.append('external_url_or_hidden_comment')
  if bodyrights.search(t):reasons.append('body_rights_or_source_notice')
  # Preserve actual display labels, and remove only syntax of basic text display.
  if not reasons:
   t=linkpat.sub(lambda m:(m.group(2) or m.group(1).replace('-',' ')).strip(),t)
   t=wrapped.sub('',t)
   t=re.sub(r'\[\[/?[<>=]\]\]','',t)
   if re.search(r'\[\[|\]\]',t):reasons.append('unresolved_wikidot_markup')
   else:
    for pat in (r'\*\*([^*\n]+)\*\*',r'//([^/\n]+)//',r'__([^_\n]+)__',r'--([^\n-]+)--',r'\^\^([^\^\n]+)\^\^',r',,([^,\n]+),,'):
     t=re.sub(pat,r'\1',t)
    t=re.sub(r'(?m)^\+{1,6}\s+','',t)
    t=re.sub(r'(?m)^>\s?','',t)
    t=re.sub(r'(?m)^[ \t]+$','',t)
    t=re.sub(r'\n{4,}','\n\n\n',t).strip()+'\n'
    if len(t.split())<300:reasons.append('cleaned_body_below_word_floor')
    elif any(0x80<=ord(c)<=0x9f for c in t):reasons.append('control_characters')
 if reasons:
  rejected.append({'page_id':r['page_id'],'url':r['url'],'reasons':reasons});continue
 # Keep cautious status even for extractable plain narrative, all related SCP works may share characters/canon.
 out=T/f"{r['page_id']}.txt";out.write_bytes(t.encode())
 passed.append({**r,'parent_url':x['parent_url'],'license_block_sha256_utf8':sha(box),'plain_text_sha256_utf8':sha(t),'plain_text_words':len(t.split()),'plain_text_bytes':len(t.encode()),'status':'plain_source_extracted_page_rights_canon_historical_family_review_pending','train_eligible':False})
assert len(passed)+len(rejected)==len(rows)
(O/'plain-candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in passed))
(O/'deferred-markup.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in rejected))
# Merge coauthor groups across entire 226 source set, not only selected pages.
parent={}
def find(x):
 parent.setdefault(x,x)
 while parent[x]!=x:
  parent[x]=parent[parent[x]];x=parent[x]
 return x
def union(a,b):
 a,b=find(a),find(b)
 if a!=b:parent[max(a,b)]=min(a,b)
def key(a):return unicodedata.normalize('NFKC',a).casefold().strip()
for r in rows.values():
 a=[key(i) for i in r['credited_authors']]
 for b in a:union(a[0],b)
families=collections.defaultdict(list)
for r in passed:families[find(key(r['credited_authors'][0]))].append(r['page_id'])
summary={'explicitly_credited_candidates':len(rows),'plain_source_extracted':len(passed),'raw_community_votes':sum(r['vote_count'] for r in passed),'plain_source_words':sum(r['plain_text_words'] for r in passed),'author_components_partial':len(families),'largest_author_component_works':max(map(len,families.values()),default=0),'all_train_eligible':False,'deferred_reasons':dict(collections.Counter(z for r in rejected for z in r['reasons'])),'approval_median':statistics.median(r['positive_fraction'] for r in passed) if passed else None}
(O/'plain-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(O/'partial-author-components.json').write_text(json.dumps(list(families.values()),indent=2)+'\n')
print(json.dumps(summary,indent=2))
