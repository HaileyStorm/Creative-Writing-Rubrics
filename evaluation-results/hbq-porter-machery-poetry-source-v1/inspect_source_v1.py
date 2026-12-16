"""Inspect input/reference identity structure without interpreting ratings."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

PINS = {
    'qsf': 'ce46f10ef87723414d6962cfd1c402c067a6c24bf1cf8ef9648e54c7cf0b0c02',
    'poems': '1744de5d8e380f0987de74ddad8f54858cc3bdabbe3680c0fac88881acac83b6',
    'data': '4c0442ace467845c06633d36e9b7f1afc55a6985e3e978d59005b902521d70de',
}


def read(path, key):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[key]:
        raise ValueError('Source bytes changed: ' + key)
    return raw


class SurveyText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag != 'br' or attrs:
            raise ValueError('Unexpected poem markup')
        self.parts.append('\n')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_data(self, data):
        self.parts.append(data)


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().casefold()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--qsf', type=Path, required=True)
    p.add_argument('--poems', type=Path, required=True)
    p.add_argument('--data', type=Path, required=True)
    args = p.parse_args()
    survey = json.loads(read(args.qsf, 'qsf'))
    with zipfile.ZipFile(io.BytesIO(read(args.poems, 'poems'))) as z:
        document = ET.fromstring(z.read('word/document.xml'))
    ns = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    body = norm(' '.join(''.join(t.text or '' for t in p.iter(ns + 't'))
                         for p in document.iter(ns + 'p')))
    # csv.DictReader decodes complete rows, including scores. Only identity and
    # condition keys are accessed; no rating is interpreted or emitted.
    data = read(args.data, 'data').decode('utf-8-sig')
    readers, reader_conditions, pair_counts = set(), defaultdict(set), Counter()
    rows_by_condition, ids_to_poets, poets_to_ids = Counter(), defaultdict(set), defaultdict(set)
    for row in csv.DictReader(io.StringIO(data, newline='')):
        reader, item, poet, condition = (row['ResponseId'], row['poem_ID'].strip(),
                                         row['Poet'].strip().casefold(), row['condition'].strip())
        readers.add(reader)
        reader_conditions[reader].add(condition)
        pair_counts[(reader, item)] += 1
        rows_by_condition[condition] += 1
        ids_to_poets[item].add(poet)
        poets_to_ids[poet].add(item)
    active = {'QID' + str(i) for i in range(103, 113)}
    exact_document_matches = exact_id_matches = loop_index_matches = 0
    found = []
    for e in survey['SurveyElements']:
        x = e.get('Payload', {})
        if e.get('Element') != 'SQ' or x.get('QuestionID') not in active:
            continue
        found.append(x['QuestionID'])
        m = re.fullmatch(r'(.+?)\s+(\d+)\s+-\s+(?:AI|real)', x['DataExportTag'], re.I)
        if not m:
            raise ValueError('Unexpected survey identity')
        surname, item = m.group(1).casefold(), m.group(2)
        candidates = [next(iter(v)) for k, v in poets_to_ids.items()
                      if len(v) == 1 and (surname in k or k in surname)]
        if len(candidates) == 1:
            exact_id_matches += candidates[0] == item
            loop_index_matches += candidates[0] == x['DisplayLogic']['0']['0']['LeftOperand'].split(',')[-1]
        parser = SurveyText()
        parser.feed(x['QuestionText'])
        parser.close()
        text = norm(''.join(parser.parts))
        exact_document_matches += bool(text) and body.count(text) == 1
    result = {
        'policy': 'porter_machery_identity_inspection_v1', 'source_sha256': PINS,
        'data_rows': sum(rows_by_condition.values()), 'reader_count': len(readers),
        'condition_rows': dict(sorted(rows_by_condition.items())),
        'reader_mixed_condition_count': sum(len(x) != 1 for x in reader_conditions.values()),
        'duplicate_reader_poem_keys': sum(x > 1 for x in pair_counts.values()),
        'reader_poem_count_distribution': dict(sorted(Counter(sum(1 for r, _ in pair_counts if r == reader)
                                                                  for reader in readers).items())),
        'distinct_poem_ids': len(ids_to_poets), 'distinct_poet_labels': len(poets_to_ids),
        'id_to_single_poet': sum(len(v) == 1 for v in ids_to_poets.values()),
        'poet_to_single_id': sum(len(v) == 1 for v in poets_to_ids.values()),
        'survey_poem_questions': len(found), 'survey_to_data_export_id_matches': exact_id_matches,
        'survey_loop_index_matches': loop_index_matches, 'survey_text_unique_document_matches': exact_document_matches,
        'ratings_interpreted': False,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
