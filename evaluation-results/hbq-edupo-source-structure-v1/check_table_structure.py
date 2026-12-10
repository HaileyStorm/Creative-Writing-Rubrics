"""Check public EduPo TSV membership and numeric-presence structure without emitting values."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys

PINS = {'all.tsv':'140f2eb4cddc5b105e31f936c58c1613781eed8e',
        'all5.tsv':'a196f9124590f9dbf144ed86746045b80713b22a'}

def git_blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def assess(path, expected, poem_names):
    raw = path.read_bytes()
    if git_blob(raw) != expected:
        raise ValueError('Table bytes differ from pinned Git blob')
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t'))
    header, records = rows[0], rows[1:]
    if len(set(header)) != len(header) or header[:2] != ['filename', 'system'] or any(len(r) != len(header) for r in records):
        raise ValueError('Table structure differs')
    names = [r[0].replace('\\','/').rsplit('/',1)[-1] for r in records]
    masks = [[] for _ in header[2:]]
    nonfinite = 0
    for i, row in enumerate(records):
        for j, val in enumerate(row[2:]):
            try:
                number = float(val)
            except ValueError:
                continue
            masks[j].append(i)
            if not math.isfinite(number):
                nonfinite += 1
    hazards = []
    for i, a in enumerate(masks):
        for j in range(i+1, len(masks)):
            b = masks[j]
            if len(a) == len(b):
                wrong = sum(x != y for x, y in zip(a,b))
                if wrong:
                    hazards.append({'columns':[header[i+2],header[j+2]],'mismatched_positions':wrong})
    return ({'git_blob_sha1': expected, 'rows':len(records), 'metric_columns':len(masks),
             'unique_filename_basenames':len(set(names)), 'matched_basenames':sum(n in poem_names for n in names),
             'unique_matched_basenames':len(set(names)&poem_names), 'nonfinite_metric_slots':nonfinite,
             'missing_or_non_numeric_counts':{header[i+2]:len(records)-len(v) for i,v in enumerate(masks) if len(v)!=len(records)},
             'equal_length_mismatched_mask_pairs':hazards}, names)

def main():
    if len(sys.argv) != 4:
        raise SystemExit('Usage: check_table_structure.py INVENTORY TABLE_DIRECTORY NEW_OUTPUT')
    inventory_raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(inventory_raw).hexdigest() != '26b37924d93251751ce400ed1eaaab36b28960fb707e8bbc1b330f5d9115e237':
        raise ValueError('Inventory bytes differ')
    inventory = json.loads(inventory_raw.decode('utf-8'))
    if inventory['source_tree'] != 'f012387fefb2517e127a40040a7e164b8f6aec9a':
        raise ValueError('Inventory tree differs')
    names = {row['name'] for row in inventory['poems']}
    if len(names) != 100: raise ValueError('Unexpected poem inventory')
    root = Path(sys.argv[2]); data = {}; orders = []
    for name, pin in PINS.items():
        data[name], order = assess(root/name, pin, names)
        orders.append(order)
    result = {'policy':'edupo_presence_and_basename_check_v1', 'tables':data,
              'same_filename_basename_order':orders[0] == orders[1],
              'scope':'Table bytes and numeric values were decoded in memory to test presence and finiteness; no individual ratings or poem IDs are output.',
              'limits':['Basename membership is not proof of authentic reader-facing bytes, source rights, model comparison, independence or prior nonexposure.',
                        'Complete numeric columns remove the illustrated missingness mispairing risk for within-table metric pairs, not all other analysis errors.',
                        'The source revision used for the published paper has not been established.']}
    with Path(sys.argv[3]).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, sort_keys=True, indent=2, allow_nan=False); f.write('\n')
    print(json.dumps({'tables':data, 'same_filename_basename_order':result['same_filename_basename_order']}, sort_keys=True))

if __name__ == '__main__': main()
