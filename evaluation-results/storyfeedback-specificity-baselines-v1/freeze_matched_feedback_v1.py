"""Freeze matched StoryFeedback development pairs without selecting rating fields."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = '2f4bba59a6bd85a26607f33a855a7d1aaedff1db6901e09b73712c4e9e2fbcfd'
META = ('story_id', 'noise', 'prompt', 'nshot', 'model')
FIELDS = ('story', 'gold_story', 'feedback')

def digest(value):
    return sha256(value).hexdigest()

def main():
    path = ROOT / 'data.zip'
    if digest(path.read_bytes()) != ARCHIVE:
        raise ValueError('source archive mismatch')
    groups = defaultdict(list)
    with zipfile.ZipFile(path) as z:
        with z.open('data/human_ratings.jsonl') as stream:
            for line in stream:
                item = json.loads(line)  # rating values also decoded, not accessed
                if str(item['story_id']) == '209' or item['prompt'] != 'one_sentence' or item['nshot'] != 'zeroshot':
                    continue
                key = (str(item['story_id']), item['noise'], item['prompt'], item['nshot'])
                groups[key].append({'example_id': item['example_id'], 'metadata': {k:item[k] for k in META},
                    'field_sha256': {k:digest(item[k].encode('utf-8')) for k in FIELDS}})
        matched = []
        for key, rows in groups.items():
            if len(rows) < 2:
                continue
            if len(rows) != 2 or len({r['metadata']['model'] for r in rows}) != 2:
                raise ValueError('unexpected pair structure')
            if len({r['field_sha256']['story'] for r in rows}) != 1:
                raise ValueError('story mismatch')
            matched.append((key, sorted(rows, key=lambda r:str(r['example_id']))))
        matched.sort(key=lambda x:digest(json.dumps(x[0],separators=(',',':'),ensure_ascii=False).encode('utf-8')))
        chosen = []
        seen = set()
        for key, rows in matched:
            if key[0] not in seen:
                chosen.append((key, rows))
                seen.add(key[0])
        wanted = {r['example_id']:r for _, rows in chosen for r in rows}
        if len(chosen) != 21 or len(wanted) != 42:
            raise ValueError('source coverage changed')
        found = set()
        with z.open('data/generated_feedback.jsonl') as stream:
            for line in stream:
                item = json.loads(line)
                if item['example_id'] not in wanted:
                    continue
                prior = wanted[item['example_id']]
                if item['example_id'] in found or {k:item[k] for k in META} != prior['metadata'] or {k:digest(item[k].encode('utf-8')) for k in FIELDS} != prior['field_sha256']:
                    raise ValueError('source field mismatch or duplicate')
                found.add(item['example_id'])
        if found != set(wanted):
            raise ValueError('source record missing')
    output = {'policy':'storyfeedback_matched_development_inputs_v1','source_archive_sha256':ARCHIVE,
        'selection':'one_sentence + zeroshot; exclude README story 209; retain groups with two distinct model labels; one group per story using lowest sha256 of compact UTF-8 JSON group key; retain both records',
        'eligible_groups':len(matched),'selected_pairs':len(chosen),'distinct_story_ids':len(seen),
        'pairs':[{'group':list(key),'records':rows} for key,rows in chosen],
        'limitations':['Development only: public examples and aggregate results were previously exposed, and all rating JSON fields were decoded in memory.','Scores were not selected, retained, or used for selection.','Human ratings are for the existing feedback, not stories or newly generated feedback.','Identical source text does not establish the original annotation display or qualified experts.','The plan is input inventory only, not execution authority or proof of annotation completeness.']}
    raw=(json.dumps(output,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode('utf-8')
    with (ROOT/'matched-feedback-plan-v1.json').open('xb') as f:
        f.write(raw)
    print(json.dumps({'sha256':digest(raw),'eligible_groups':len(matched),'selected_pairs':len(chosen),'matched_source_rows':len(found)}))

if __name__ == '__main__':
    main()
