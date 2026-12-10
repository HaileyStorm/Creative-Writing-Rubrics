"""Summarize a pinned public poetry-form CSV without emitting poem rows."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '0561f52eafd63257639a0307098a3455e97799574a637f10b3c024bf45efd9dc':
        raise ValueError('Source CSV hash differs')
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline='')))
    forms = Counter(row['form'] for row in rows)
    groups = Counter(row['form_group'] for row in rows)
    text_counts = Counter(hashlib.sha256(row['poem_text'].encode('utf-8')).hexdigest() for row in rows)
    sonnet = {hashlib.sha256(row['poem_text'].encode('utf-8')).hexdigest(): row['poem_text']
              for row in rows if row['form'] == 'sonnet'}
    histogram = Counter(sum(bool(line.strip()) for line in text.splitlines()) for text in sonnet.values())
    result = {'policy': 'poetry_form_inventory_v1', 'source_sha256': hashlib.sha256(raw).hexdigest(),
              'rows': len(rows), 'empty_poem_texts': sum(not row['poem_text'].strip() for row in rows),
              'form_counts': dict(sorted(forms.items())), 'form_group_counts': dict(sorted(groups.items())),
              'unique_exact_texts': len(text_counts),
              'duplicated_exact_text_groups': sum(count > 1 for count in text_counts.values()),
              'extra_duplicate_rows': sum(count - 1 for count in text_counts.values()),
              'sonnet_labeled_rows': forms['sonnet'], 'sonnet_unique_exact_texts': len(sonnet),
              'sonnet_nonblank_line_histogram': dict(sorted(histogram.items())),
              'line_count_rule': 'Python splitlines; count lines containing non-whitespace text',
              'limitations': 'Institutional form labels are not ratings of quality or exhaustive negative labels. Counts reflect released text formatting and may include multiple versions or presentation artifacts; they do not establish actual poetic lineation, the correctness of a label or a model verdict, independent works, or unseen model inputs.'}
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
