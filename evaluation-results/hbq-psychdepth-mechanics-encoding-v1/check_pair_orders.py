"""Compare rounded-domain and full-scorer orders on every saved pair."""
from pathlib import Path
import hashlib

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'hbq-psychdepth-domain-sensitivity-v1/recount.py'
raw = SOURCE.read_bytes()
if hashlib.sha256(raw).hexdigest() != '8f7336dfdd12814945a57037df50fd1226d3318e5d4875ff13eac54aed96ed2d':
    raise ValueError('Original scorer replay differs')
source = raw.decode('utf-8')
replacements = [
    ('    for domain, points in expected:\n        alternative = deepcopy(bundle)',
     "    for domain, points in expected:\n        if domain != 'mechanics': continue\n        alternative = deepcopy(bundle)"),
    ("        groups[queue[n]['premise_id']].append({'scores': values, 'reader': human})",
     "        saved_domains = {d['domain_id']: d for d in saved['domains']}\n"
     "        if len(saved_domains) != 9 or saved['active_nominal_points'] != 100 or any(not d['active'] for d in saved_domains.values()): raise ValueError('Unexpected domains')\n"
     "        rounded = {k:Fraction(str(d['score']['observed'])) for k,d in saved_domains.items()}\n"
     "        approx = max(Fraction(), sum((v for k,v in rounded.items() if k != 'mechanics'), Fraction()) * Fraction(100,95) - Fraction(str(saved['penalty_deduction']['observed'])))\n"
     "        groups[queue[n]['premise_id']].append({'scores': values, 'reader': human, 'approx':approx})"),
    ("                counts['pairs'] += 1\n                counts['strict_reversals'] += int(old * new == -1)",
     "                counts['pairs'] += 1\n"
     "                approx = sign(a['approx'] - b['approx'])\n"
     "                if new != approx: raise ValueError('Rounded and full scorer orders differ')\n"
     "                counts['strict_reversals'] += int(old * new == -1)"),
]
for before, after in replacements:
    if source.count(before) != 1: raise ValueError('Unexpected original source shape')
    source = source.replace(before, after, 1)
start = source.index("    result = {'policy': 'psychdepth_all_domain_omissions_retrospective_v1',")
end = source.index('    payload = (json.dumps(result,', start)
source = source[:start] + '''    if counts['pairs'] != 110 or counts['strict_reversals'] != 12: raise ValueError('Prior pair accounting differs')
    result = {'policy':'psychdepth_mechanics_full_scorer_pair_check_v1', 'cases':51, 'pairs':110,
      'matching_alternative_order_pairs':110, 'matching_reversal_pairs':12,
      'limits':['Saved verdicts and score reports were replayed; this does not authenticate the historical provider or identify intended encoding.',
        'This compares orders, not unrounded score values or evidence correctness.']}
''' + source[end:]
source = source.replace("print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'domains': summaries}, sort_keys=True))",
                        "print(json.dumps({'sha256': hashlib.sha256(payload).hexdigest(), 'result': result}, sort_keys=True))")
exec(compile(source, str(SOURCE), 'exec'), {'__name__':'__main__', '__file__':str(SOURCE)})
