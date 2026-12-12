"""Relate the 12 mechanics-omission reversals to the existing length control.

Reuses exact same retained source-bound replay, previously opened ratings and
word-count convention. Outputs aggregate directions and credits only.
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'hbq-psychdepth-domain-sensitivity-v1/recount.py'
raw = SOURCE.read_bytes()
if hashlib.sha256(raw).hexdigest() != '8f7336dfdd12814945a57037df50fd1226d3318e5d4875ff13eac54aed96ed2d':
    raise ValueError('Original source differs')
source = raw.decode('utf-8')
replacements = [
    ('import os\nfrom pathlib import Path', 'import os\nimport re\nfrom pathlib import Path'),
    ('    for domain, points in expected:\n        alternative = deepcopy(bundle)',
     "    for domain, points in expected:\n        if domain != 'mechanics': continue\n        alternative = deepcopy(bundle)"),
    ('    groups = defaultdict(list)\n    statuses =',
     "    input_root = VISUAL / 'psychdepth-input-extractor-20261203/inputs-v1'\n"
     "    input_manifest = json.loads(read(input_root / 'manifest.json', 'ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))\n"
     "    fields = {r['ordinal']: r['fields']['text'] for r in input_manifest['entries']}\n"
     "    groups = defaultdict(list)\n    statuses ="),
    ("        groups[queue[n]['premise_id']].append({'scores': values, 'reader': human})",
     "        field = fields[n]\n        text_raw = (input_root / field['relative_path']).read_bytes()\n"
     "        if {'bytes': len(text_raw), 'sha256': hashlib.sha256(text_raw).hexdigest()} != field['UTF8_file']: raise ValueError('Input binding differs')\n"
     "        words = len(re.findall(r'\\w+', text_raw.decode('utf-8').casefold()))\n"
     "        if not words: raise ValueError('Empty text')\n"
     "        groups[queue[n]['premise_id']].append({'scores': values, 'reader': human, 'words': words})"),
    ('        counts = Counter()\n        per_premise = []',
     '        counts = Counter()\n        direction_counts = Counter()\n        reversal_credit = {"old": Fraction(), "new": Fraction(), "slots": 0}\n        per_premise = []'),
    ("                counts['pairs'] += 1\n                counts['strict_reversals'] += int(old * new == -1)",
     "                counts['pairs'] += 1\n                word = sign(a['words'] - b['words'])\n"
     "                direction_counts['baseline_length_same'] += int(old == word and word != 0)\n"
     "                direction_counts['baseline_length_opposite'] += int(old == -word and word != 0)\n"
     "                direction_counts['length_tied'] += int(word == 0)\n"
     "                if old * new == -1:\n"
     "                    direction_counts['reversal_toward_length'] += int(word != 0 and new == word)\n"
     "                    direction_counts['reversal_away_from_length'] += int(word != 0 and old == word)\n"
     "                    direction_counts['reversal_length_tied'] += int(word == 0)\n"
     "                counts['strict_reversals'] += int(old * new == -1)"),
    ("                    h = sign(a['reader'][i] - b['reader'][i])\n                    before += credit(old, h)",
     "                    h = sign(a['reader'][i] - b['reader'][i])\n"
     "                    if old * new == -1:\n"
     "                        reversal_credit['old'] += credit(old, h)\n"
     "                        reversal_credit['new'] += credit(new, h)\n"
     "                        reversal_credit['slots'] += 1\n"
     "                    before += credit(old, h)"),
]
for before, after in replacements:
    if source.count(before) != 1: raise ValueError('Unexpected source shape')
    source = source.replace(before, after, 1)
start = source.index("    result = {'policy': 'psychdepth_all_domain_omissions_retrospective_v1',")
end = source.index('    payload = (json.dumps(result,', start)
replacement = '''    prior = json.loads(read(Path(__file__).with_name('aggregate.json'), 'ab453788829a204e6e76563678f4d7ac4648aa241f969cf74597085eabbf334d'))['domains']['mechanics']
    if summaries['mechanics'] != prior or counts['strict_reversals'] != 12:
        raise ValueError('Prior mechanics analysis differs')
    if (direction_counts['baseline_length_same'], direction_counts['baseline_length_opposite'], direction_counts['length_tied']) != (57, 53, 0):
        raise ValueError('Prior baseline-versus-length accounting differs')
    if sum(direction_counts[k] for k in ('reversal_toward_length', 'reversal_away_from_length', 'reversal_length_tied')) != 12 or reversal_credit['slots'] != 60:
        raise ValueError('Reversal accounting differs')
    result = {'policy':'psychdepth_mechanics_length_direction_v1', 'cases':51, 'premises':10,
      'within_premise_pairs':110, 'mechanics_omission_reversed_pairs':12,
      'reversal_toward_length':direction_counts['reversal_toward_length'],
      'reversal_away_from_length':direction_counts['reversal_away_from_length'],
      'reversal_length_tied':direction_counts['reversal_length_tied'],
      'reversed_pair_reader_slots':reversal_credit['slots'],
      'reversed_pair_original_pooled_credit':float(reversal_credit['old'] / reversal_credit['slots']),
      'reversed_pair_omitted_pooled_credit':float(reversal_credit['new'] / reversal_credit['slots']),
      'limitations':['Post-hoc reversed-pair subgroup, selected by the same observed scoring change.',
        'Pair-reader slots share stories, premises and readers and are not independent trials.',
        'Length agreement is a descriptive direction, not an explanation, causal effect or quality measure.',
        'The alternative was selected on these same development data; no prospective improvement follows.']}
'''
source = source[:start] + replacement + source[end:]
old = "print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'domains': summaries}, sort_keys=True))"
if source.count(old) != 1: raise ValueError('Unexpected output source shape')
source = source.replace(old, "print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'result': result}, sort_keys=True))", 1)
exec(compile(source, str(SOURCE), 'exec'), {'__name__':'__main__', '__file__':str(SOURCE)})
