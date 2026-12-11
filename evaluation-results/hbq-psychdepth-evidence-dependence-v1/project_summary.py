"""Project retained private quotation analyses to anonymous aggregate counts."""
import hashlib
import json
from pathlib import Path
import sys

REUSE_SHA = 'fbb0bce7513ccb533f8af04ee527af90b50f9c890ee75532c2f12c59ff8a3d2b'
DOMAINS_SHA = '055158075e1ddf124d413a42daa6620956b288e39fb7cfb65d186c34530a59d3'


def read(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('input aggregate differs')
    return json.loads(raw)


def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: project_summary.py REUSE DOMAINS OUTPUT')
    reuse, domains = read(sys.argv[1], REUSE_SHA), read(sys.argv[2], DOMAINS_SHA)
    if len(reuse['cases']) != 51 or domains['cases'] != 51 or domains['prior_reuse_sha256'] != REUSE_SHA:
        raise ValueError('case inventory differs')
    out = {'policy': 'psychdepth_evidence_dependence_public_v1', 'cases': 51,
           'private_reuse_sha256': REUSE_SHA, 'private_domain_sha256': DOMAINS_SHA,
           'quote_totals': reuse['totals'], 'domain_reuse_totals': domains['totals'],
           'reused_quote_string_length_bins': domains['reused_quote_string_length_bins'],
           'most_shared_quote_criteria_domains_words_characters': domains['most_shared_quote_criteria_domains_words_characters'],
           'limitations': ['Selected previously exposed development cohort; stories and premises recur.',
                           'Quote occurrence does not prove relevance, entailment, evidence independence or semantic correctness.',
                           'Exact-string reuse may be legitimate; overlapping or paraphrased quotations are not counted.',
                           'Summary-only evidence and original response/provider authenticity were not rechecked.',
                           'Public projection does not independently reconstruct the private verdicts or original inputs.']}
    raw = (json.dumps(out, sort_keys=True, indent=2) + '\n').encode()
    with Path(sys.argv[3]).open('xb') as stream:
        stream.write(raw)
    print(hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
