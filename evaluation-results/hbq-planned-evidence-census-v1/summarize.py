"""Project two retained, planned-study inventories to aggregate counts."""
import argparse
import hashlib
import json
from pathlib import Path

PINS = {
    'literarytaste': 'cba0e66c3855ed8d5094df23dffbab9c45ca2eb336efa5031228b6e5a794c059',
    'storyfeedback': 'e934c696ed643ffa642099192c0d7f86b96e999c50762050936b2c1bed7bcd0c',
}


def load(path, name):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Unexpected ' + name + ' inventory bytes')
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--literarytaste', required=True, type=Path)
    parser.add_argument('--storyfeedback', required=True, type=Path)
    args = parser.parse_args()
    literary = load(args.literarytaste, 'literarytaste')
    feedback = load(args.storyfeedback, 'storyfeedback')
    result = {
        'policy': 'planned_research_inventory_aggregate_v1',
        'source_sha256': PINS,
        'literarytaste': literary['scope'],
        'storyfeedback': {name: feedback[name] for name in (
            'case_positions', 'condition_request_positions',
            'original_criterion_positions', 'specificity_criterion_positions',
            'same_artifact_and_context_cases', 'exact_prompt_overlap')},
        'limitations': [
            'Frozen plans are not executions, contacts or admitted judgments.',
            'StoryFeedback original criterion positions overlap its preceding plan and must not be counted twice.',
            'Different prompt hashes do not prove semantic independence or never-sent status.',
            'The historical census and source-overlap accounting remain incomplete.',
        ],
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
