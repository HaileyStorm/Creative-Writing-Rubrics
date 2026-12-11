"""Fixed exploratory baselines on story-matched human-rated feedback pairs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import math
import re
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE_SHA = '2f4bba59a6bd85a26607f33a855a7d1aaedff1db6901e09b73712c4e9e2fbcfd'
PLAN_SHA = 'a65662ad356cb2aff3e15445eb5d8e814cc2ab2afafc4c7cb7ea6ba4cae0b58f'
TOKEN = re.compile(r'[a-z0-9]+')

def digest(b): return sha256(b).hexdigest()
def words(s): return TOKEN.findall(s.casefold())
def trigrams(tokens): return set(zip(tokens, tokens[1:], tokens[2:]))
def sign(a, b): return (a > b) - (a < b)

def main():
    raw = (ROOT/'matched-feedback-plan-v1.json').read_bytes()
    if digest(raw) != PLAN_SHA: raise ValueError('plan mismatch')
    plan = json.loads(raw)
    archive = ROOT/'data.zip'
    if digest(archive.read_bytes()) != ARCHIVE_SHA: raise ValueError('archive mismatch')
    wanted = {x['example_id']: x for p in plan['pairs'] for x in p['records']}
    if len(wanted)!=42 or len(plan['pairs'])!=21: raise ValueError('unexpected plan')
    rows = {}
    with zipfile.ZipFile(archive) as z, z.open('data/human_ratings.jsonl') as f:
        for line in f:
            item = json.loads(line)
            key = item['example_id']
            if key not in wanted: continue
            if key in rows: raise ValueError('duplicate source row')
            expected = wanted[key]
            if any(item[k] != v for k, v in expected['metadata'].items()): raise ValueError('metadata mismatch')
            if any(digest(item[k].encode('utf-8')) != v for k, v in expected['field_sha256'].items()): raise ValueError('field mismatch')
            score = item['specificity']
            if isinstance(score, bool) or not isinstance(score, (int,float)): raise ValueError('invalid rating type')
            if math.isfinite(score) and not 0 <= score <= 1: raise ValueError('invalid rating range')
            feedback = words(item['feedback'])
            story = words(item['story'])
            ft = trigrams(feedback)
            overlap = len(ft & trigrams(story)) / len(ft) if ft else None
            rows[key] = (score if math.isfinite(score) else None, len(feedback), overlap)
    if set(rows) != set(wanted): raise ValueError('source rows missing')
    metrics = {}
    for name, index in [('feedback_token_count',1),('fraction_feedback_unique_trigrams_in_story',2)]:
        counts = Counter()
        for pair in plan['pairs']:
            a,b = (rows[x['example_id']] for x in pair['records'])
            if a[0] is None or b[0] is None:
                counts['human_missing'] += 1
                continue
            hs = sign(a[0],b[0])
            if not hs:
                counts['human_tie'] += 1
                continue
            if a[index] is None or b[index] is None:
                counts['baseline_undefined'] += 1
                continue
            bs = sign(a[index],b[index])
            counts['concordant' if hs == bs else 'baseline_tie' if bs == 0 else 'discordant'] += 1
        n = counts['concordant'] + counts['baseline_tie'] + counts['discordant']
        metrics[name] = {k:counts[k] for k in ('human_missing','human_tie','baseline_undefined','concordant','baseline_tie','discordant')}
        metrics[name]['comparable_non_tied_human_pairs'] = n
        metrics[name]['pair_credit_half_for_baseline_ties'] = (counts['concordant']+.5*counts['baseline_tie'])/n if n else None
    result = {'analysis':'storyfeedback_specificity_baselines_v1','archive_sha256':ARCHIVE_SHA,'plan_sha256':PLAN_SHA,
      'selected_pairs':21, 'metrics':metrics,
      'definition':'Human specificity is the released 0–1 aggregate. Baselines favor longer feedback or higher fraction of its unique ASCII-casefolded word trigrams found in the matching story; fewer than three tokens makes the trigram baseline undefined.',
      'limitations':['Exploratory development only with 21 selected stories and prior dataset exposure; no uncertainty estimate or population inference.',
       'Human ties and missing values are excluded; paired results are not independent annotators or qualified-expert validation.',
       'Lexical overlap is a crude proxy, not the paper\'s original metric, semantic correctness, CWR output or grounding validation.',
       'Both values of a pair refer to the same story, prompt and shot condition but different feedback; counts are not independent human votes.',
       'No CWR prediction, new human label, or provider request is used.']}
    out = (json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
    with (ROOT/'specificity-baselines-v1.json').open('xb') as f:f.write(out)
    print(json.dumps({'sha256':digest(out),**result},sort_keys=True))

if __name__ == '__main__': main()
