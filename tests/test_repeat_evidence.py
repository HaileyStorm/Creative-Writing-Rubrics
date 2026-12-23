from hashlib import sha256

from hbqrs.editorial_findings import _canonical_hash, compare_readings, format_findings


def test_primary_span_cannot_resolve_another_readings_ambiguous_quote():
    source = b"fog and fog"
    digest = sha256(source).hexdigest()
    bundle = {"bundle_id": "b", "bundle_version": "1",
              "domain_questions": [{"question": {"id": "q", "text": "Is the image clear?"}}]}
    config = {"bundle_id": "b", "bundle_version": "1", "compiled_bundle_sha256": _canonical_hash(bundle),
              "question_ids": ["q"], "judge_id": "j", "artifact_id": "a", "contexts": [],
              "artifact": {"name": "poem", "bytes": len(source), "sha256": digest}}

    def reading(run, state):
        return ({"run_id": run, "configuration": config, "config_sha256": _canonical_hash(config)},
                [{"run_id": run, "question_id": "q", "judge_id": "j", "artifact_id": "a",
                  "bundle_id": "b", "verdict": state, "evidence": [{"exact_quote": "fog"}]}])

    runs = [reading("first", "YES"), reading("second", "NO")]
    claim = {"question_id": "q", "evidence_index": 0, "source_id": "artifact",
             "source_sha256": digest, "start_byte": 0, "end_byte": 3}
    options = {"source_bytes": {"artifact": source}, "evidence_claims": [claim]}
    assert "repeat_no_evidence" not in compare_readings(bundle, runs, **options)["findings"][0]
    result = compare_readings(bundle, runs, repeat_evidence=True, **options)
    text = format_findings(result)
    assert "Primary Location: Caller claim verified" in text
    assert "Reading 2 (NO) Location: Multiple exact occurrences" in text
