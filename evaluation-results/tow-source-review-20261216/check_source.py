"""Provider-free source check of the released ToW implementation.

This executes the pinned upstream modules with invented provider responses;
it does not execute the upstream CLI or send requests.
"""
import ast
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parent
PINS = {
    "weight.py": "e606c822c0c68793caa65d6fe9f185ba767767ac",
    "aggregator.py": "ea59fc50448aa199b6ba767555fba59fc1fe5e6e",
    "content.py": "1932f3b1e8b7c2d02079f0bfa1bafec45e4526a9",
    "impression.py": "57397e2df2236311e92afca547ef7154ea21f041",
    "api.py": "46892e360e7fe670d18446665a1ade560f662dfa",
}
for name, pin in PINS.items():
    body = (ROOT / name).read_bytes()
    git_hash = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
    if git_hash != pin:
        raise ValueError(f"Upstream source mismatch: {name}")

api = types.ModuleType("tow.api")
config = types.ModuleType("tow.config")
fmt = types.ModuleType("tow.evaluation.format_node")
sys.modules.update({"tow": types.ModuleType("tow"), "tow.api": api,
                    "tow.config": config, "tow.evaluation": types.ModuleType("tow.evaluation"),
                    "tow.evaluation.format_node": fmt})
api.chat_completion = lambda prompt, settings: settings["response"]
tree = ast.parse((ROOT / "api.py").read_text(encoding="utf-8"))
extract = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "extract_score")
namespace = {"re": re}
exec(compile(ast.Module(body=[extract], type_ignores=[]), "api.py", "exec"), namespace)
api.extract_score = namespace["extract_score"]
config.load_prompts = lambda: {"edge_weighting": "test", "opening_ending": "test"}
config.render_prompt = lambda *args, **kwargs: "fixture"
fmt.FORMAT_TRAITS = ["plots_structure", "formatting", "paragraphing"]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


weight = load("tow.evaluation.weight", "weight.py")
aggregate = load("tow.evaluation.aggregator", "aggregator.py")
content = load("tow.evaluation.content", "content.py")
weights = weight.plan_content_weights("fixture", {"response": '{"weights":[5,-4,0,0]}'})
trait_scores = dict(zip(weight.CONTENT_TRAITS, [10, 1, 1, 1, 1]))
weighted = aggregate.aggregate_content_score(trait_scores, weights)
missing = content.score_content_trait("opening_ending", "fixture", "fixture", "fixture", {"response": "unparseable"})
out_of_range = content.score_content_trait("opening_ending", "fixture", "fixture", "fixture", {"response": "[[999]]"})
result = {"policy": "upstream_source_fixture_only", "input_weights": [5, -4, 0, 0],
          "returned_weights": weights, "fixture_trait_scores": [10, 1, 1, 1, 1],
          "content_score": weighted, "missing_score_fallback": missing, "out_of_range_leaf": out_of_range,
          "upstream_git_blobs": PINS, "provider_contact": False}
if abs(weighted - 37.0) > 1e-9 or missing != 5 or out_of_range != 999:
    raise RuntimeError("Unexpected source behavior")
print(json.dumps(result, sort_keys=True, allow_nan=False))
