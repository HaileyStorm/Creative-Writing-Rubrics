"""Project a fixed private PsychDepth aggregate into a data-free public summary."""
import hashlib
import json
import os
from pathlib import Path


def main():
    source = Path(os.environ['CWR_PRIVATE_STUDY']) / 'psychdepth-reader-aggregate-final-v1.json'
    raw = source.read_bytes()
    source_sha = hashlib.sha256(raw).hexdigest()
    if source_sha != '179325e9388bc9b745d6945bb83779e436beb91dee05f4f81d0ff9f26f03541d':
        raise ValueError('Retained aggregate differs')
    data = json.loads(raw)
    primary = data['primary']['primary']
    counts = {k: sum(item[k] for item in primary['counts']) for k in ('common_known', 'not_common_known', 'planned')}
    if counts != {'common_known': 600, 'not_common_known': 190, 'planned': 790}:
        raise ValueError('Primary denominator differs')
    result = {'schema': 'psychdepth_public_primary_summary_v1', 'source_aggregate_sha256': source_sha,
              'denominators': data['denominators'], 'slot_counts': counts,
              'conditional_equal_premise_pds_minus_cwr': primary['conditional_equal_group_point'],
              'planned_full_panel_point': primary['full_point'],
              'missing_data_completion_lower': primary['lower'],
              'missing_data_completion_upper': primary['upper'],
              'premises_represented': primary['represented_common_groups'],
              'secondary_majority': data['secondary_majority'],
              'limitations': 'A fixed selected nonexpert panel with shared readers and premises; completion bounds are not confidence intervals. The source aggregate and local prediction/reference records are not included, and this projection does not authenticate their provenance or establish superiority.'}
    output = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    target = Path.cwd() / 'public-primary-v1.json'
    with target.open('xb') as handle:
        handle.write(output)
        handle.flush()
        os.fsync(handle.fileno())
    print(json.dumps({'sha256': hashlib.sha256(output).hexdigest(), 'slots': counts}))


if __name__ == '__main__':
    main()
