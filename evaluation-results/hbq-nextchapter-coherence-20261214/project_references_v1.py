"""Project only selected, source-bound coherence targets after the original prediction join."""
import argparse
import hashlib
import importlib.util
import json
import os
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
import re
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BLIND = ROOT.parent / 'nextchapter-holdout-20261214'
PINS = {
    ROOT / 'freeze_predictions_v1.py': '6935574033e0f32e74beefbd15e3b095264de220a2838f83e514eb93552d3b1f',
    ROOT / 'PROTOCOL.md': '0dc6e88d6d42d7b0e66ad7b5a7ec102e65108cc7942a871129cbca62736ffbb2',
    ROOT / 'AMENDMENT-RELEASED-SCALAR-v1.md': 'efbbb1af71df52395957159ac40210a27739000dc62c87caed368bb31c2d8c9d',
    ROOT / 'inputs-private-v1' / 'manifest.json': '8c14178a334b5dd00c8f875575a66036142b0b44a4f5a706f4699e872a9dfea2',
    BLIND / 'inventory.py': '71a81936aaec78978a140213ad9ca454fa330fca31f12b8f3ccae50c44cae0f6',
    BLIND / 'inventory-v1.private.json': '7880e074f1ba39ebb9357ec5eeede3bf75bf48b4f6820bf5b3a972935f6965d7',
}
ORIGINAL = 'three_individual_ratings_v1'
SCALAR = 'released_scalar_coherence_v1'
POLICIES = (ORIGINAL, SCALAR)
NUMERIC = re.compile(rb'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?')
INTEGER_RATING = re.compile(rb'[1-5]')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path):
    data = path.read_bytes()
    require(sha(data) == PINS[path], 'Pinned study source changed')
    return data


def checked_freeze(freeze_sha):
    # Execute the exact verifier bytes supplied by the owning implementation.
    path = ROOT / 'freeze_predictions_v1.py'
    data = pinned(path)
    spec = importlib.util.spec_from_file_location('nextchapter_frozen_prediction_gate', path)
    gate = importlib.util.module_from_spec(spec)
    exec(compile(data, str(path), 'exec'), gate.__dict__)
    return gate.load_freeze(freeze_sha)


def selected_rows(manifest, freeze):
    rows = []
    for panel in manifest['panels']:
        for context in panel['selected_contexts']:
            for case in context['cases']:
                rows.append((panel, context, case))
    require(len(rows) == 96 and len(freeze['cases']) == 96, 'Wrong selected cohort size')
    for n, (joined, pred) in enumerate(zip(rows, freeze['cases'], strict=True), 1):
        panel, context, case = joined
        expected = {
            'ordinal': n, 'population': panel['population'], 'context_ordinal': context['context_ordinal'],
            'condition_sha256': context['condition_sha256'], 'case_id': case['case_id'],
            'story_sha256': case['story_sha256'], 'words': case['story_words'],
        }
        require(all(pred[k] == v for k, v in expected.items()), 'Frozen prediction/input join differs')
    return rows


def coherence_tokens(raw, blind):
    """Index by context/generation position. Decode keys only; leave every score a token span."""
    tokens = [m.group() for m in blind['TOKEN'].finditer(raw)]
    size = len(tokens)

    def eof(i):
        require(i < size, 'Truncated source')
        return tokens[i]

    def tail(i):
        start = eof(i)
        if start not in blind['LEFT']:
            require(start not in (b'}', b']', b',', b':'), 'Invalid value span')
            return i + 1
        ends = [blind['LEFT'][start]]
        i += 1
        while ends:
            token = eof(i)
            if token in blind['LEFT']:
                ends.append(blind['LEFT'][token])
            elif token in blind['RIGHT']:
                require(token == ends.pop(), 'Mismatched value span')
            i += 1
        return i

    def parts(i, opening, closing, keyed=False):
        require(eof(i) == opening, 'Invalid collection')
        i += 1
        if eof(i) == closing:
            return
        seen = set()
        while True:
            key = None
            if keyed:
                require(eof(i).startswith(b'"') and eof(i+1) == b':', 'Invalid source key')
                key = json.loads(eof(i))
                require(key not in seen, 'Duplicate source key')
                seen.add(key)
                i += 2
            end = tail(i)
            yield key, i, end
            sep = eof(end)
            if sep == closing:
                return
            require(sep == b',', 'Invalid source separator')
            i = end + 1

    def object_(i):
        return {key: (begin, end) for key, begin, end in parts(i, b'{', b'}', True)}

    require(tail(0) == size, 'Unexpected trailing source')
    result = {}
    for ci, (_, begin, _) in enumerate(parts(0, b'[', b']'), 1):
        generations, _ = object_(begin)['generations']
        for gi, (_, gen, _) in enumerate(parts(generations, b'[', b']'), 1):
            score, _ = object_(gen)['scores']
            co = object_(score).get('coherence')
            result[(ci, gi)] = [] if co is None else tokens[co[0]:co[1]]
    return result


def target(parts, policy):
    if policy == ORIGINAL:
        if not parts or parts[0] != b'[':
            return None, 'individual_ratings_unavailable'
        if (len(parts) != 7 or parts[-1] != b']' or parts[2:6:2] != [b',', b',']
                or not all(INTEGER_RATING.fullmatch(x) for x in parts[1:6:2])):
            return None, 'invalid_individual_ratings'
        return Fraction(sum(int(x) for x in parts[1:6:2]), 3), 'accepted'
    require(policy == SCALAR, 'Unknown reference contract')
    if len(parts) != 1 or not NUMERIC.fullmatch(parts[0]):
        return None, 'missing_or_invalid_released_scalar'
    try:
        value = Decimal(parts[0].decode('ascii'))
        if not value.is_finite() or not 1 <= value <= 5:
            return None, 'missing_or_invalid_released_scalar'
        return Fraction(value), 'accepted'
    except (InvalidOperation, OverflowError):
        return None, 'missing_or_invalid_released_scalar'


def project(freeze_sha, policy):
    require(policy in POLICIES, 'Unknown reference contract')
    freeze = checked_freeze(freeze_sha)
    pinned(ROOT / 'PROTOCOL.md')
    if policy == SCALAR:
        pinned(ROOT / 'AMENDMENT-RELEASED-SCALAR-v1.md')
    manifest = json.loads(pinned(ROOT / 'inputs-private-v1' / 'manifest.json'))
    inventory = json.loads(pinned(BLIND / 'inventory-v1.private.json'))
    rows = selected_rows(manifest, freeze)
    blind = {'__file__': str(BLIND / 'inventory.py'), '__name__': 'pinned_blind_inventory'}
    path = BLIND / 'inventory.py'
    exec(compile(pinned(path), str(path), 'exec'), blind)
    table, sources = {}, {}
    for panel in manifest['panels']:
        pop, source = panel['population'], panel['source']
        expected = next(item for item in inventory['panels'] if item['population'] == pop and item['corpus'] == 'wp')
        require(source == {k: expected[k] for k in source}, 'Source differs from retained blind inventory')
        with urlopen(source['url'], timeout=25) as response:
            require(response.geturl() == source['url'], 'Unexpected source redirect')
            data = response.read(source['bytes'] + 1)
        require(len(data) == source['bytes'] and sha(data) == source['sha256']
                and hashlib.sha1(f"blob {source['bytes']}\0".encode('ascii') + data).hexdigest() == source['blob_sha1'],
                'Pinned source bytes changed')
        inputs = blind['inputs'](data, 4)
        require(inputs == expected['contexts'], 'Decoded source identities changed')
        parts = coherence_tokens(data, blind)
        require(len(parts) == 80, 'Unexpected number of source score containers')
        eligible = {c['context_ordinal']: c for c in inputs}
        for context in panel['selected_contexts']:
            ci = context['context_ordinal']
            matched = eligible[ci]
            require(context['condition_sha256'] == matched['condition_sha256'], 'Selected condition differs')
            for case in context['cases']:
                gi = case['source_generation_ordinal']
                actual = matched['generations'][gi-1]
                require(actual == {'generation_ordinal': gi, 'model_sha256': case['model_sha256'],
                                   'story_sha256': case['story_sha256']}, 'Selected generation differs')
                value, state = target(parts[(ci, gi)], policy)
                table[(pop, ci, case['case_id'])] = (value, state)
        sources[pop] = source
    output = []
    for n, (panel, context, case) in enumerate(rows, 1):
        pop, ci, case_id = panel['population'], context['context_ordinal'], case['case_id']
        value, state = table[(pop, ci, case_id)]
        output.append({'ordinal': n, 'population': pop, 'context_ordinal': ci, 'case_id': case_id,
                       'condition_sha256': context['condition_sha256'], 'story_sha256': case['story_sha256'],
                       'model_sha256': case['model_sha256'], 'target': None if value is None else str(value),
                       'state': state})
    return {'policy': policy, 'prediction_freeze_sha256': freeze_sha, 'selection_sha256': freeze['selection_sha256'],
            'protocol_sha256': PINS[ROOT / 'PROTOCOL.md'],
            'amendment_sha256': PINS[ROOT / 'AMENDMENT-RELEASED-SCALAR-v1.md'] if policy == SCALAR else None,
            'projector_sha256': sha(Path(__file__).read_bytes()), 'sources': sources, 'cases': output}


def write_new(path, result):
    data = (json.dumps(result, ensure_ascii=True, allow_nan=False, sort_keys=True, indent=2)+'\n').encode('ascii')
    with path.open('xb') as fp:
        fp.write(data)
        fp.flush()
        os.fsync(fp.fileno())
    return sha(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prediction-freeze-sha256', required=True)
    parser.add_argument('--policy', choices=POLICIES, required=True)
    args = parser.parse_args()
    output = ROOT / f'references-{args.policy}.private.json'
    require(not output.exists(), 'Reference projection already exists')
    result = project(args.prediction_freeze_sha256, args.policy)
    print(json.dumps({'sha256': write_new(output, result), 'policy': args.policy,
                      'accepted': sum(c['state'] == 'accepted' for c in result['cases'])}))


if __name__ == '__main__':
    main()
