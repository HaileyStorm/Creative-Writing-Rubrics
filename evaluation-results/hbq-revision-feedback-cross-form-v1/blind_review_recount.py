import collections,hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=4: raise SystemExit('usage: python blind_review_recount.py REVIEW_DIR STUDY_DIR NEW_OUTPUT.json')
root=Path(sys.argv[1]); study=Path(sys.argv[2])
pins={'mapping.private.json':'3285d89772cb15d5b6c639c6c95d64cc68d79bc3d9c07a889bba516d0c9a40f7','packet-1.json':'9debbd370dcb7fb5aaa7260fade9b21a2871c7a84b0d3569f48bc3a21052f7f2','packet-2.json':'a7f13b012ee2edf8b02a349a06c84afb2ad2cf3d8e29febe7a56dc4a3c2289b1'}
for p,h in pins.items():
 if hashlib.sha256((root/p).read_bytes()).hexdigest()!=h:raise ValueError('packet changed')
review_raw=(root/'review-transcription.private.json').read_bytes()
if hashlib.sha256(review_raw).hexdigest()!='b96026a4665b02ededb2dd3462dfd77afdd89b21b1e2863391b48909cbfc50b9': raise ValueError('review transcription changed')
map=json.loads((root/'mapping.private.json').read_bytes()); review=json.loads(review_raw.decode('utf-8-sig'))
if set(map)!=set(review) or len(review)!=6:raise ValueError('case inventory differs')
source=study/'comparison-analysis-v2.json'; raw=source.read_bytes()
if hashlib.sha256(raw).hexdigest()!='b4df4846433047846f409664315c974232102e9d69ebcea5492b94111329f268':raise ValueError('comparison changed')
prior=json.loads(raw);counts={k:collections.Counter() for k in ('overall','voice')}; outcome={k:collections.Counter() for k in ('overall','voice')}; losses=collections.Counter()
for label,r in review.items():
 m=map[label]
 for axis in counts:
  new=m[r[axis]] if r[axis] in ('A','B') else r[axis]
  old=prior['dispositions_private'][m['case']][axis]
  old={'ORIGINAL_A':'generic','ORIGINAL_B':'cwr_derived'}.get(old,old)
  counts[axis][new]+=1
  outcome[axis]['prior_'+('nondecisive' if old in ('TIE','ORDER_DISCORDANT','CANNOT_ASSESS') else 'agrees' if new==old else 'differs')]+=1
 losses['none' if r['introduced_loss']=='none' else map[label][r['introduced_loss']]]+=1
out={'policy':'revision_blind_agent_review_v1','cases':6,'reviewers':2,'review_choices':{k:dict(v) for k,v in counts.items()},'comparison_with_saved_judge':{k:dict(v) for k,v in outcome.items()},'reviewer_flagged_introduced_loss':dict(losses),'packet_sha256':pins,'review_transcription_sha256':hashlib.sha256((root/'review-transcription.private.json').read_bytes()).hexdigest(),'saved_comparison_sha256':hashlib.sha256(raw).hexdigest(),'limits':'Two agents each reviewed three selected synthetic cases; requested model/provider not independently attested. Review is local transcription, not signed transcript. No human references. Distinct judges may differ in instructions and subjective judgments; small retrospective outcome-informed selection cannot establish error rate, causal effect, generalization, or promotion.'}
with Path(sys.argv[3]).open('x',encoding='utf8',newline='\n') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(out,sort_keys=True))
