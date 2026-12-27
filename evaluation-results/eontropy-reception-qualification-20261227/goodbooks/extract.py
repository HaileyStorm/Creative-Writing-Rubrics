"""Conservative first pass: manually inspected body opening and ending lines.
All offsets are 0-based after existing marker-bounded body strip and splitlines.
No claims of clean interior prose or training eligibility; preserve source and audit.
"""
import hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent.parent; O=P/'reviewed-bounds'; T=O/'texts';T.mkdir(exist_ok=True)
bounds={
'514':(61,None),'768':(7,None),'219':(14,None),'140':(51,None),
'145':(122,33275),'60':(42,None),'583':(43,None),'4217':(20,9866),
'2814':(31,None),'7256':(5,None),'1952':(5,None),'1450':(66,None),
'155':(90,20992),'964':(91,11143),'1063':(9,None),'1874':(36,None),
'6688':(103,None),'217':(39,22286),'78':(44,10999),'11231':(9,None),
'4240':(44,None),'708':(49,None),'2770':(76,None),'543':(17,None),
'1064':(5,None),'7469':(37,None),'375':(9,None),'125':(78,None),'95':(33,None),
}
# Include only independently identified English original literary work excerpts, not translations.
# Collection score stays at collection level, no claim about individual constituents.
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
for r in map(json.loads,(P/'source-manifest.jsonl').open()):
 i=r['pg_id']
 if i not in bounds:continue
 raw=(P/'raw-gutenberg'/f'{i}.txt').read_bytes();assert sha(raw)==r['source_sha256']
 body=raw.decode('utf-8-sig')[r['body_start_char']:r['body_end_char']].strip()
 assert sha(body.encode())==r['body_sha256_utf8']
 lines=body.splitlines();s,e=bounds[i];e=len(lines) if e is None else e;assert 0<=s<e<=len(lines)
 text='\n'.join(lines[s:e]).strip()+'\n'
 flags={'bracketed_illustration_or_picture':len(re.findall(r'(?i)\[(?:illustration|picture|image)\b',text)),
 'transcriber_editor_heading':len(re.findall(r"(?im)^\s*\[?(?:transcriber['’]s|editor['’]s|editorial)\s+notes?\b",text)),
 'gutenberg_boilerplate_fragment':len(re.findall(r'(?im)^\s*(?:\*\*\*\s*x-header|(?:end of|produced by) project gutenberg|project gutenberg e(?:book|text))\b',text)),
 'C1_control_chars':sum(0x80<=ord(c)<=0x9f for c in text)}
 out=T/f'{i}.txt';out.write_bytes(text.encode('utf-8'))
 rows.append({**r,'reviewed_body_start_line_zero_based':s,'reviewed_body_end_exclusive':e,'reviewed_body_sha256_utf8_lf':sha(text.encode()),'reviewed_body_words':len(text.split()),'reviewed_body_bytes':len(text.encode()),'reviewed_body_scope':'whole_collection' if i in {'2814'} else 'single_work','interior_markup_audit_counts':flags,'status':'manually_reviewed_opening_and_ending_interior_and_historical_family_audit_pending','train_eligible':False})
assert len(rows)==len(bounds)
(O/'reviewed-manifest.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in rows))
summary={'works':len(rows),'authors':len({r['pg_author_id'] for r in rows}),'words':sum(r['reviewed_body_words'] for r in rows),'reported_ratings':sum(r['rating_count'] for r in rows),'no_known_prior_overlap_in_partial_screen':sum(not r['prior_works_or_author_overlap_screen'] for r in rows),'interior_flags':{k:sum(r['interior_markup_audit_counts'][k] for r in rows) for k in rows[0]['interior_markup_audit_counts']},'works_with_any_interior_flags':[(r['pg_id'],r['title'],r['interior_markup_audit_counts']) for r in rows if any(r['interior_markup_audit_counts'].values())],'train_eligible':0}
(O/'reviewed-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
