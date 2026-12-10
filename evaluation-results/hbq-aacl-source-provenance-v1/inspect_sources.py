"""Inspect the published AACL source and survey without reading human ratings."""
import argparse
import ast
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import re

PINS = {
    'stories': '8eb6039a3d17016bcabcdb8c15cb839c41513ab18e32832d0c70ffcf67f579f9',
    'join': '5693a046cf3d56ce055b536f5bcd767a3c25d65d9a0a0e1b6ae1b9eac3100fa3',
    'survey': '70306b1832fe9e91dc62877ba79013670d90a005a424e24bc7643884c4b96b29',
}

def read(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Input does not match the published source revision')
    return raw

def literal_assignment(raw, name):
    tree = ast.parse(raw)
    values = [n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
    if len(values) != 1:
        raise ValueError('Expected one source assignment')
    return ast.literal_eval(values[0])

def decode_quoted(value):
    try:
        decoded = json.loads(value)
        return decoded if isinstance(decoded, str) else value
    except (ValueError, TypeError):
        return value

def normalized(value):
    return re.sub(r'\s+', ' ', html.unescape(value)).strip()

def inspect(stories_raw, join_raw, survey_raw):
    stories = literal_assignment(stories_raw, 'STORIES')
    topic_short = literal_assignment(join_raw, 'TOPIC_SHORT')
    if len(stories) != 12 or len(topic_short) != 3:
        raise ValueError('Unexpected story inventory')
    ids, hashes, pairs = set(), set(), set()
    for story in stories:
        if set(story) != {'id', 'topic', 'tone', 'text'} or story['topic'] not in topic_short:
            raise ValueError('Unexpected story structure')
        tone = story['tone'].lower()
        if story['id'] != topic_short[story['topic']] + '_' + tone:
            raise ValueError('Source ID does not match the authors topic/tone join')
        ids.add(story['id'])
        pairs.add((topic_short[story['topic']], tone))
        hashes.add(hashlib.sha256(story['text'].encode('utf8')).hexdigest())
    if len(ids) != 12 or len(hashes) != 12 or len(pairs) != 12:
        raise ValueError('Duplicate source story, text or topic/tone pair')
    groups = Counter(topic for topic, _ in pairs)
    if sorted(groups.values()) != [4, 4, 4]:
        raise ValueError('Unexpected topic distribution')
    survey = json.loads(survey_raw)
    questions = {x['Payload']['QuestionID']: x['Payload'] for x in survey['SurveyElements'] if x.get('Element') == 'SQ'}
    q7, q8 = questions['QID7'], questions['QID8']
    if '${e://Field/STORY}' not in q7['QuestionText']:
        raise ValueError('Survey no longer displays the piped STORY field')
    pending, embedded = [survey], []
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            if isinstance(node.get('EmbeddedData'), list):
                fields = {item.get('Field'): item.get('Value') for item in node['EmbeddedData'] if isinstance(item, dict)}
                if 'STORY' in fields:
                    embedded.append(fields)
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    if len(embedded) != 12 or any(set(x) != {'TOPIC', 'TONE', 'STORY'} for x in embedded):
        raise ValueError('Unexpected embedded survey stories')
    paired = []
    for item in embedded:
        matching = [s for s in stories if s['topic'] == decode_quoted(item['TOPIC'])
                    and s['tone'].casefold() == decode_quoted(item['TONE']).casefold()]
        if len(matching) != 1:
            raise ValueError('Survey topic/tone does not identify one source story')
        paired.append((item['STORY'], matching[0]['text']))
    if len({(decode_quoted(x['TOPIC']), decode_quoted(x['TONE']).casefold()) for x in embedded}) != 12:
        raise ValueError('Repeated survey topic/tone')
    if q8['Choices']['2']['Display'] != 'Overall, I consider this story to be creative.':
        raise ValueError('Initial creativity item differs')
    answer_ids = [str(i) for i in range(1, 8)]
    if list(q8['Answers']) != answer_ids or [q8['Answers'][i]['Display'] for i in ('1', '7')] != ['Strongly disagree', 'Strongly agree']:
        raise ValueError('Survey response labels differ')
    return {'policy': 'aacl_published_source_structure_v3', 'source_sha256': PINS,
            'literal_stories': 12, 'unique_story_ids': len(ids), 'unique_story_texts': len(hashes),
            'topic_count': len(groups), 'story_counts_per_topic': sorted(groups.values()),
            'source_ids_match_published_topic_tone_join': True,
            'survey_displays_piped_story_field': True, 'survey_initial_creativity_choice_id': 2,
            'survey_embedded_story_values': len(embedded), 'unique_topic_tone_pairs': len(paired),
            'survey_source_exact_text_matches': sum(a == b for a, b in paired),
            'survey_source_whitespace_html_normalized_matches': sum(normalized(a) == normalized(b) for a, b in paired),
            'survey_answer_id_range': [1, 7], 'survey_answer_endpoints': ['Strongly disagree', 'Strongly agree'],
            'survey_explicit_recode_values': 'RecodeValues' in q8,
            'actual_deployed_survey_or_display_verified': False, 'checker_reads_human_csv_or_raw_export': False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stories', required=True)
    p.add_argument('--join', required=True)
    p.add_argument('--survey', required=True)
    p.add_argument('--output', required=True)
    a=p.parse_args()
    result=inspect(read(a.stories,PINS['stories']),read(a.join,PINS['join']),read(a.survey,PINS['survey']))
    with Path(a.output).open('x',encoding='utf8',newline='\n') as f:
        json.dump(result,f,sort_keys=True,indent=2); f.write('\n')
    print(json.dumps({'stories':result['literal_stories'],'topic_join_matches':True,'ratings_read':False}))

if __name__ == '__main__':
    main()
