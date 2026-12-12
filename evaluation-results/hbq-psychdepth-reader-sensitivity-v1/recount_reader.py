"""Reproduce aggregate mechanics sensitivity across readers from retained inputs.

Accepts the same --visual-root, --repo-root and --output arguments as the
published domain-omission recount. Reader identities and individual values
are not emitted. The source replay does not prove historical provider use.
"""
import hashlib
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / 'hbq-psychdepth-domain-sensitivity-v1/recount.py'
raw = SOURCE.read_bytes()
if hashlib.sha256(raw).hexdigest() != '8f7336dfdd12814945a57037df50fd1226d3318e5d4875ff13eac54aed96ed2d':
    raise ValueError('Original portable recount differs')
source = raw.decode('utf-8')
replacements = [
    ('    for domain, points in expected:\n        alternative = deepcopy(bundle)',
     "    for domain, points in expected:\n        if domain != 'mechanics': continue\n        alternative = deepcopy(bundle)"),
    ('    for name in alternatives:\n        counts = Counter()',
     '    for name in alternatives:\n        reader_premises = [[] for _ in readers]\n        counts = Counter()'),
    ('        for group in groups.values():\n            before = after = Fraction()',
     '        for group in groups.values():\n            reader_before = [Fraction() for _ in readers]\n            reader_after = [Fraction() for _ in readers]\n            before = after = Fraction()'),
    ("                    h = sign(a['reader'][i] - b['reader'][i])\n                    before += credit(old, h)",
     "                    h = sign(a['reader'][i] - b['reader'][i])\n                    reader_before[i] += credit(old, h)\n                    reader_after[i] += credit(new, h)\n                    before += credit(old, h)"),
    ('            if slots:\n                per_premise.append((before / slots, after / slots))',
     '            if slots:\n                if slots % len(readers): raise ValueError("Unbalanced reader slots")\n                for i in range(len(readers)):\n                    reader_premises[i].append((reader_before[i] / (slots // len(readers)), reader_after[i] / (slots // len(readers))))\n                per_premise.append((before / slots, after / slots))'),
]
for before, after in replacements:
    if source.count(before) != 1: raise ValueError('Unexpected original recount shape')
    source = source.replace(before, after, 1)
start = source.index("    result = {'policy': 'psychdepth_all_domain_omissions_retrospective_v1',")
end = source.index('    payload = (json.dumps(result,', start)
replacement = '''    prior_raw = read(Path(__file__).with_name('aggregate.json'), 'ab453788829a204e6e76563678f4d7ac4648aa241f969cf74597085eabbf334d')
    prior = json.loads(prior_raw)['domains']['mechanics']['equal_premise_credit']
    if summaries['mechanics']['equal_premise_credit'] != prior: raise ValueError('Original aggregate does not reproduce')
    if len(reader_premises) != 5 or any(len(row) != 10 for row in reader_premises): raise ValueError('Panel coverage differs')
    means = [(sum((a for a,b in row), Fraction()) / 10, sum((b for a,b in row), Fraction()) / 10) for row in reader_premises]
    if sum((a for a,b in means), Fraction()) / 5 != before or sum((b for a,b in means), Fraction()) / 5 != after:
        raise ValueError('Reader averages do not reconcile')
    delta = [b - a for a,b in means]
    leave_one = [sum((delta[j] for j in range(5) if j != i), Fraction()) / 4 for i in range(5)]
    result = {'policy':'psychdepth_mechanics_reader_sensitivity_public_v1',
      'cases':51, 'premises':10, 'readers':5, 'pair_reader_slots':550,
      'baseline_equal_premise_credit':float(before), 'omitted_equal_premise_credit':float(after),
      'overall_difference':float(after-before), 'readers_improved':sum(x > 0 for x in delta),
      'readers_unchanged':sum(x == 0 for x in delta), 'readers_worsened':sum(x < 0 for x in delta),
      'leave_one_reader_out_difference_range':[float(min(leave_one)), float(max(leave_one))],
      'original_aggregate_sha256':'ab453788829a204e6e76563678f4d7ac4648aa241f969cf74597085eabbf334d',
      'limitations':['Post-hoc selected development sample; readers and premises are shared, not independent.',
        'Weights were selected after examining these data; no causal or prospective improvement is established.',
        'This projection retains verdicts and penalties and does not authenticate historical provider execution.']}
'''
source = source[:start] + replacement + source[end:]
before = "print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'domains': summaries}, sort_keys=True))"
if source.count(before) != 1: raise ValueError('Unexpected output source shape')
source = source.replace(before, "print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'result': result}, sort_keys=True))", 1)
exec(compile(source, str(SOURCE), 'exec'), {'__name__':'__main__', '__file__':str(SOURCE)})
