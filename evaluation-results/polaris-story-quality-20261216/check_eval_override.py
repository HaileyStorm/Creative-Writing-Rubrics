"""Exercise the pinned upstream evaluation parser on invented schema-valid records.

This executes only the actual parser and schema-inference functions extracted
from the retained upstream source AST; it does not contact a model or run its
provider, training, or full evaluation framework.
"""
import ast
import argparse
import copy
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

import jsonschema

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-dir', type=Path, required=True, help='directory containing the three retained upstream files')
args = parser.parse_args()
HERE = args.source_dir
PINS = {
    'upstream_eval_story_quality.py': 'aaacc9f1ff2529e7590e3fd3dd7c2af921e19e9bf1ef3f73907b24b0fa3dd56c',
    'upstream_schema.json': 'fcb49983f386b6792bad929af7cfd1ff5cf782506e731dab704898d9869618df',
    'upstream_eval_config.json': '490360d08645aa53efc62e05fa6551b672f843269382544eaa51cfe6bbef3755',
}
raw = {}
for name, expected in PINS.items():
    raw[name] = (HERE / name).read_bytes()
    if sha256(raw[name]).hexdigest() != expected:
        raise ValueError(f'Upstream source changed: {name}')
schema = json.loads(raw['upstream_schema.json'])
source = ast.parse(raw['upstream_eval_story_quality.py'])
inferred_class = next(n for n in source.body if isinstance(n, ast.ClassDef) and n.name == 'InferredRubric')
infer = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == '_infer_rubric_from_json_schema')
task = next(n for n in source.body if isinstance(n, ast.ClassDef) and n.name == 'StoryQualityTask')
method = next(n for n in task.body if isinstance(n, ast.FunctionDef) and n.name == 'parse_response')
isolated = copy.deepcopy(task)
isolated.bases = []
isolated.keywords = []
isolated.decorator_list = []
isolated.body = [copy.deepcopy(method)]
module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0),
                          copy.deepcopy(inferred_class), copy.deepcopy(infer), isolated], type_ignores=[])
ast.fix_missing_locations(module)
scope = {'dataclass': dataclass, 'json': json}
exec(compile(module, str(HERE / 'upstream_eval_story_quality.py'), 'exec'), scope)
inferred = scope['_infer_rubric_from_json_schema'](schema)
task_instance = scope['StoryQualityTask']()
task_instance._get_schema_and_inferred = lambda config: (schema, inferred)
example = SimpleNamespace(id='invented', data={'prompt': 'invented', 'story': 'An invented story.'})
config = json.loads(raw['upstream_eval_config.json'])
if config['task_params']['override_overall_from_totals'] is not True:
    raise ValueError('Upstream evaluation configuration changed')

properties = schema['schema']['properties']
def make_record(pos, neg, penalty):
    record = {}
    for name, spec in properties.items():
        kind = spec['type']
        record[name] = (spec['enum'][0] if 'enum' in spec else 0 if kind == 'integer'
                        else [] if kind == 'array' else 'invented explanation')
    # Nonzero components are within declared ranges and add up to reported totals.
    record['positive_prompt_fulfillment_premise_integration_score'] = 10
    record['positive_narrative_arc_pacing_score'] = pos - 10
    record['negative_prompt_violation_constraint_breach_score'] = neg
    record['positive_total'], record['negative_total'] = pos, neg
    record['bonus_score'] = record['bonus_total'] = 0
    record['penalty_score'] = record['penalty_total'] = penalty
    record['overall_score'] = pos - neg - penalty
    record['overall_label'] = 'very_poor' if record['overall_score'] <= 14 else 'poor'
    if penalty:
        record['penalty_evidence'] = ['invented story']
    jsonschema.validate(record, schema['schema'])
    return record

a, b = make_record(30, 10, 8), make_record(20, 1, 0)
parsed_a = task_instance.parse_response(example, a, config)
parsed_b = task_instance.parse_response(example, b, config)
if (a['overall_score'], b['overall_score'], parsed_a['overall_score'], parsed_b['overall_score']) != (12, 19, 20, 19):
    raise ValueError('Expected upstream parser behavior not reproduced')
print(json.dumps({'upstream_commit': '50177c1854d83ef9d93339ba7d87e95583e73340',
                  'method': 'actual upstream parser and inference AST with invented schema-valid records',
                  'model_reported_scores': [a['overall_score'], b['overall_score']],
                  'evaluation_override_scores': [parsed_a['overall_score'], parsed_b['overall_score']],
                  'penalty_totals': [a['penalty_total'], b['penalty_total']],
                  'order_reversed': True,
                  'limits': 'Synthetic code-path witness; no observed provider result or historical study impact established.'},
                 sort_keys=True, indent=2))
