"""Check exact story and prompt overlap against the external stated training split."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--study-dir', type=Path, default=Path(__file__).resolve().parent)
args = parser.parse_args()
root = args.study_dir.resolve(strict=True)
base = root.parent/'hanna-sol61-serial-20261130'
sha = lambda x: hashlib.sha256(x).hexdigest()
plan_raw = (base/'hanna-reserve-balanced24-continuation-v2-20261201/plan.json').read_bytes()
input_raw = (base/'hanna-reserve50-input-stage-20261201/input-run-01/reserve50-inputs.json').read_bytes()
assert sha(plan_raw) == '31c8981378bdcbf5b3de846b98194e1e02355add241cd0090d2f7b53258649bc'
assert sha(input_raw) == '42cbd56e3f35b48957279fdfb075f25346373210909e23136740346b8f864f25'
sids = {c['story_id'] for c in json.loads(plan_raw)['cells']}
inputs = {r['story_sha256']: r['prompt_sha256'] for r in json.loads(input_raw)['inputs'] if r['story_id'] in sids}
assert len(sids) == len(inputs) == 48
decoder = json.JSONDecoder()
def inputs_only(raw):
    result=[]
    for line in raw.splitlines():
        s=line.decode('utf8'); assert s.startswith('{'); pos=1; vals=[]
        for key in ('Prompt','Story'):
            while s[pos].isspace(): pos+=1
            k,pos=decoder.raw_decode(s,pos); assert k==key
            while s[pos].isspace(): pos+=1
            assert s[pos]==':'; pos+=1
            while s[pos].isspace(): pos+=1
            v,pos=decoder.raw_decode(s,pos); assert isinstance(v,str); vals.append(sha(v.encode('utf8')))
            while s[pos].isspace(): pos+=1
            assert s[pos]==','; pos+=1
        result.append(tuple(vals))
    return result
test_raw=(root/'qwen-ft-results.jsonl').read_bytes()
declared_test_raw=(root/'test.jsonl').read_bytes()
train_raw=(root/'train.jsonl').read_bytes()
final_raw=(root/'training-final.jsonl').read_bytes()
assert sha(test_raw)=='982ec97634a2e52234389b9fd159486c67a683dbba719a3bf5a47e6563366624'
assert sha(train_raw)=='8e8d26cde7c70bcf08fe9efadd8bfd6d112f55ee874b0e4e9db2d9bf2b57a555'
assert sha(final_raw)=='550f207a8713b625d0941c8ab83eaebd89ca9c8d87ef5c1521e59c84710fb33f'
assert sha(declared_test_raw)=='ea267a315b31979004ca3c641a35fda0aa6cb34c7a046051800b20dd204ed6d7'
assert hashlib.sha1(b'blob '+str(len(train_raw)).encode()+b'\0'+train_raw).hexdigest()=='d2ae5e22336a4650e29bb8ee427c5ded7d12565b'
assert hashlib.sha1(b'blob '+str(len(final_raw)).encode()+b'\0'+final_raw).hexdigest()=='cc2b10ebaf1c5fd20c1175044a47fd44476d91be'
assert hashlib.sha1(b'blob '+str(len(declared_test_raw)).encode()+b'\0'+declared_test_raw).hexdigest()=='6679cc1b3ff7622c84e313e078ea1326edc7c430'
test=inputs_only(test_raw); declared_test=inputs_only(declared_test_raw); train=inputs_only(train_raw); final=inputs_only(final_raw)
matched=[(p,s) for p,s in test if s in inputs and inputs[s]==p]
assert len(matched)==15 and len(set(matched))==15
train_stories={s for _,s in train}; train_prompts={p for p,_ in train}
final_stories={s for _,s in final}; final_prompts={p for p,_ in final}
print(json.dumps({'training_rows':len(train),'external_test_rows':len(test),
                  'declared_test_rows':len(declared_test),'results_equal_declared_test_in_order':test==declared_test,
                  'matched_story_count':len(matched),
                  'matched_exact_story_in_training':sum(s in train_stories for p,s in matched),
                  'matched_prompt_in_training':sum(p in train_prompts for p,s in matched),
                  'matched_distinct_prompts_in_training':len({p for p,s in matched if p in train_prompts}),
                  'fine_tuning_rows':len(final),
                  'matched_exact_story_in_fine_tuning':sum(s in final_stories for p,s in matched),
                  'matched_prompt_in_fine_tuning':sum(p in final_prompts for p,s in matched),
                  'labels_interpreted':False}))
