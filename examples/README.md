# Examples

- `verdicts_example.jsonl` — partial illustrative `prose.scene` verdicts. Scoring is provisional and reports missing verdicts; it is not a literary judgment.
- `sample_scene.md` — tiny artifact for `cwr render-judge`.
- [Declared story scope](task-contract-story-scope/README.md) — show a sectioned standalone story and its task context.
- `compiled_scene_bundle.yaml` / `compiled_strict_haiku_bundle.yaml` — bundle definitions used as worked examples.
- `dynamic_task_module_example.yaml` — sample ephemeral task module generated from a brief.
- [Experimental direct story overall](direct-story-overall/README.md) — use a separate 1–5 direct judgment; see evidence and limitations.
- [Experimental poetry vividness](poetry-vividness-direct/README.md) — render a separate direct 1–7 imagery judgment; see evidence and limitations.

```bash
cwr score prose.scene examples/verdicts_example.jsonl
cwr render-judge --bundle prose.scene --artifact examples/sample_scene.md
```
