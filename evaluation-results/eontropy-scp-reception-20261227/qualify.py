import pyarrow.parquet as pq, collections, json, math, hashlib, statistics
from pathlib import Path
tag=collections.defaultdict(set)
for r in pq.read_table('page_tags.parquet').to_pylist():tag[r['page_url']].add(r['tag'])
base=pq.read_table('pages.parquet').to_pylist()
rows=[]
for x in base:
 tags=tag[x['url']]; n=x['vote_count']; r=x['rating']; source=x['source'] or ''
 if 'tale' not in tags or 'scp' in tags or '_licensebox' not in tags or not n or n<100 or r is None or int(r)!=r or abs(r)>n or (n+int(r))%2 or len(source.split())<300:continue
 attrs=json.loads(x['attributions'] or '[]')
 if 'translated' in tags or any(a.get('type')=='TRANSLATOR' for a in attrs):continue
 authors=sorted({a['user_display_name'] for a in attrs if a.get('type') in ('AUTHOR','REWRITE') and a.get('user_display_name')})
 ups=(n+int(r))//2;downs=n-ups;p=ups/n
 # Weight by observed agreement, not raw popularity. Retain exact counts and dissent.
 agree=p*p+(1-p)*(1-p)
 rows.append({'url':x['url'],'page_id':x['wikidot_id'],'title':x['title'],'rating_net':int(r),'vote_count':n,'upvotes':ups,'downvotes':downs,'positive_fraction':p,'agreement_weight_candidate':agree,'created_at_utc':str(x['created_at']),'revision_count':x['revision_count'],'tags':sorted(tags),'credited_authors':authors,'author_credit_status':'explicit_author_or_rewrite' if authors else 'verify_embedded_licensebox_not_assume_submitter','source_sha256_utf8':hashlib.sha256(source.encode()).hexdigest(),'raw_markup_words':len(source.split()),'source_snapshot':'2026-06-03','split':'candidate_pending_author_canon_content_audit','train_eligible':False})
assert len({x['url'] for x in rows})==len(rows)
assert all(x['upvotes']+x['downvotes']==x['vote_count'] and x['upvotes']-x['downvotes']==x['rating_net'] for x in rows)
Path('tale-reception-manifest.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
explicit=[x for x in rows if x['credited_authors']]
s={'snapshot':'2026-06-03','whole_dataset_pages':len(base),'eligible_metadata_candidates':len(rows),'vote_count_total':sum(x['vote_count'] for x in rows),'median_vote_count':statistics.median(x['vote_count'] for x in rows),'min_vote_count':min(x['vote_count'] for x in rows),'raw_markup_words':sum(x['raw_markup_words'] for x in rows),'explicit_credit_candidates':len(explicit),'explicit_credit_votes':sum(x['vote_count'] for x in explicit),'distinct_credited_authors':len({a for x in explicit for a in x['credited_authors']}),'vote_floor_200':sum(x['vote_count']>=200 for x in rows),'vote_floor_500':sum(x['vote_count']>=500 for x in rows),'positive_fraction_min':min(x['positive_fraction'] for x in rows),'positive_fraction_median':statistics.median(x['positive_fraction'] for x in rows),'positive_fraction_max':max(x['positive_fraction'] for x in rows),'all_fit_eligibility_pending':True,'source_url':'https://huggingface.co/datasets/ozefe/secure-contain-protect/tree/2fd8af7d7112554eff46d7cd673a31be8b6867e1','pages_sha256':'6acac2916bf8efdbee7dd46bbeb141e528e2ebccd9c91a7cdfcd41a66898f85e','tags_sha256':'7c80354154054a9a4117aad7075509ae6118cde0df7c66b29c02e4ab9f7338bf','license':'CC BY-SA 3.0; individual author attribution and page-specific licenses/third party content must be checked; keep separately licensed. No images, raw story, voter identities, or private data in the export.'}
Path('tale-reception-summary.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps(s,indent=2))
