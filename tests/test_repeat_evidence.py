from hashlib import sha256

from hbqrs.editorial_findings import _canonical_hash, compare_readings, format_findings, make_findings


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


def test_repeated_criticism_compares_artifact_spans_from_first_no_only():
    source, context = "霧rainfall".encode(), b"cloud"
    bundle = {"bundle_id": "b", "bundle_version": "1",
              "domain_questions": [{"question": {"id": "q", "text": "Is the image clear?"}}]}
    config = {"bundle_id": "b", "bundle_version": "1", "compiled_bundle_sha256": _canonical_hash(bundle),
              "question_ids": ["q"], "judge_id": "j", "artifact_id": "a",
              "artifact": {"name": "poem", "bytes": len(source), "sha256": sha256(source).hexdigest()},
              "contexts": [{"name": "brief", "bytes": len(context), "sha256": sha256(context).hexdigest()}]}
    runs = []
    for i, quote in enumerate(("fall", "rain", "rainfall", "fall", "cloud", "rain", "infall"), 1):
        manifest = {"run_id": str(i), "configuration": config, "config_sha256": _canonical_hash(config)}
        verdict = {"run_id": str(i), "question_id": "q", "judge_id": "j", "artifact_id": "a",
                   "bundle_id": "b", "verdict": "YES" if i == 1 else "NO", "evidence": [{"exact_quote": quote}]}
        runs.append((manifest, [verdict]))
    result = compare_readings(bundle, runs, repeat_evidence=True,
                              source_bytes={"artifact": source, "context:1": context})
    assert result["findings"][0]["no_passage_comparisons"] == [
        {"first_no": 2, "later_no": i, "relation": relation}
        for i, relation in enumerate(("overlap", "disjoint", "unavailable", "same_set", "small_overlap"), 3)
    ]
    assert "NO readings 2 and 4: Located passages are separate." in format_findings(result)


def test_conflict_evidence_shows_both_sides_without_unrelated_repeat_quotes():
    source = b"rain and fog"
    ids = ["conflict", "strength", "criticism"]
    bundle = {"bundle_id": "b", "bundle_version": "1",
              "domain_questions": [{"question": {"id": k, "text": k}} for k in ids]}
    config = {"bundle_id": "b", "bundle_version": "1", "compiled_bundle_sha256": _canonical_hash(bundle),
              "question_ids": ids, "judge_id": "j", "artifact_id": "a", "contexts": [],
              "artifact": {"name": "poem", "bytes": len(source), "sha256": sha256(source).hexdigest()}}
    runs = []
    for run, state, quote in (("a", "NO", "rain"), ("b", "YES", "fog"), ("c", "YES", "")):
        manifest = {"run_id": run, "configuration": config, "config_sha256": _canonical_hash(config)}
        runs.append((manifest, [
            {"run_id": run, "question_id": k, "judge_id": "j", "artifact_id": "a", "bundle_id": "b",
             "verdict": verdict, "evidence": [{"exact_quote": q}] if q else []}
            for k, verdict, q in zip(ids, [state, "YES", "NO"], [quote, "private-" + run, "other-" + run])
        ]))
    for readings, first_no, yes in ((runs, 1, 2), (runs[::-1], 3, 2)):
        result = compare_readings(bundle, readings, conflict_evidence=True, source_bytes={"artifact": source})
        row, strength, criticism = result["findings"]
        pairs = row["conflict_passage_comparisons"]
        assert {"first_no": first_no, "yes": yes, "relation": "disjoint"} in pairs
        assert any(p["relation"] == "unavailable" for p in pairs)
        assert "conflict_yes_evidence" not in strength and "repeat_no_evidence" not in criticism
        text = format_findings(result)
        assert 'Reading 2 (YES) Evidence: "fog"' in text and "No evidence recorded." in text
        assert "private-b" not in text and "other-b" not in text
    assert "conflict_yes_evidence" not in compare_readings(bundle, runs, repeat_evidence=True)["findings"][0]


def test_shared_passages_stay_within_one_reading_and_exclude_context():
    source, title = b"rainfall and fog", b"cloud"
    ids = ["problem", "strength", "title", "second"]
    bundle = {"bundle_id": "b", "bundle_version": "1",
              "domain_questions": [{"question": {"id": k, "text": k}} for k in ids]}
    config = {"bundle_id": "b", "bundle_version": "1", "compiled_bundle_sha256": _canonical_hash(bundle),
              "question_ids": ids, "judge_id": "j", "artifact_id": "a",
              "artifact": {"name": "poem", "bytes": len(source), "sha256": sha256(source).hexdigest()},
              "contexts": [{"name": "title", "bytes": len(title), "sha256": sha256(title).hexdigest()}]}
    readings = []
    for run, quote in (("one", "fog"), ("two", "rain")):
        manifest = {"run_id": run, "configuration": config, "config_sha256": _canonical_hash(config)}
        readings.append((manifest, [
            {"run_id": run, "question_id": k, "judge_id": "j", "artifact_id": "a", "bundle_id": "b",
             "verdict": "NO" if k in ("problem", "second") else "YES",
             "evidence": [{"exact_quote": q} for q in quotes]}
            for k, quotes in zip(ids, [["rainfall", "cloud"], [quote], ["cloud"],
                                       ["cloud", "fall"] if run == "one" else ["rainfall", "rainfall"]])
        ]))
    options = {"source_bytes": {"artifact": source, "context:1": title}}
    plain = compare_readings(bundle, readings, **options)
    assert "shared_passages" not in plain["findings"][0] and "no_passage_groups" not in plain
    result = compare_readings(bundle, readings, shared_passages=True, **options)
    assert result["no_passage_groups"] == [
        {"reading": 2, "span_bytes": [0, 8], "question_ids": ["problem", "second"]}]
    assert result["counts"] == plain["counts"]
    assert result["findings"][0]["shared_passages"] == [
        {"reading": 2, "yes_question_id": "strength", "intersections_bytes": [[0, 4]]}]
    text = format_findings(result)
    assert 'Reading 2: also cited for YES on "strength"' in text and '"rain"' not in text
    assert 'Reading 2, artifact bytes [0, 8): "problem", "second"' in text
    assert "yes_passage_comparisons" not in plain["findings"][1]
    strengths = compare_readings(bundle, readings, strength_passages=True, **options)
    assert strengths["findings"][1]["yes_passage_comparisons"] == [
        {"later_yes": 2, "relation": "disjoint", "later_spans_bytes": [[0, 4]]}]
    assert strengths["findings"][2]["yes_passage_comparisons"][0]["relation"] == "unavailable"
    assert "Later artifact bytes: [0, 4)." in format_findings(strengths, include_yes=True)
    manifest, records = readings[1]
    third = (dict(manifest, run_id="three"),
             [dict(r, run_id="three", verdict="NO") for r in records if r["question_id"] != "title"])
    mixed = compare_readings(bundle, [*readings, third], strength_passages=True, **options)
    assert not any("yes_passage_comparisons" in row for row in mixed["findings"])


def test_repeat_gaps_are_visible_without_turning_them_into_disagreements():
    states = {"absence": ["YES", "MISSING"], "context": ["YES", "CANNOT_ASSESS"],
              "scope": ["NOT_APPLICABLE", "YES"], "partial": ["NO", "MISSING"],
              "conflict": ["YES", "NO"], "strength": ["YES", "YES"]}
    result = {"artifact_id": "a", "bundle_id": "b", "counts": {"YES": 4, "NO": 1, "NOT_APPLICABLE": 1},
              "repeat_comparison": {"interpretation": "Primary first", "runs": [{}, {}]},
              "findings": [dict(question=k, question_id=k, role="review", note="", evidence=[],
                                verdict=v[0], reading_states=v) for k,v in states.items()]}
    text = format_findings(result)
    assert "Readings: YES / MISSING" in text and "Readings: YES / CANNOT_ASSESS" in text
    assert "Readings: NOT_APPLICABLE / YES" in text
    assert text.index("Conflicting judgments") < text.index("YES / NO") < text.index("NO with missing")
    assert text.index("NO with missing") < text.index("NO / MISSING")
    assert "strength" not in text
    expanded = format_findings(result, include_yes=True)
    for sequence in states.values():
        assert expanded.count(": " + " / ".join(sequence) + "\n") == 1


def test_crlf_locations_keep_original_offsets_and_never_repair_a_claim():
    source = "\ufeff🌒\r\nα\r\nβ\r\nend".encode()
    digest = sha256(source).hexdigest()
    bundle = {"bundle_id": "b", "bundle_version": "1",
              "domain_questions": [{"question": {"id": "q", "text": "Is the image clear?"}}]}
    config = {"bundle_id": "b", "bundle_version": "1", "compiled_bundle_sha256": _canonical_hash(bundle),
              "question_ids": ["q"], "artifact_id": "a", "contexts": [],
              "artifact": {"bytes": len(source), "sha256": digest}}
    manifest = {"run_id": "r", "configuration": config, "config_sha256": _canonical_hash(config)}
    verdict = {"run_id": "r", "question_id": "q", "artifact_id": "a", "bundle_id": "b",
               "verdict": "NO", "evidence": [{"exact_quote": "α β"}, {"exact_quote": "α\nβ"}]}
    claim = {"question_id": "q", "evidence_index": 0, "source_id": "artifact",
             "source_sha256": digest, "start_byte": 9, "end_byte": 15}
    options = {"source_bytes": {"artifact": source}, "evidence_claims": [claim]}
    default = make_findings(bundle, manifest, [verdict], **options)
    assert default["findings"][0]["evidence"][1]["evidence_location"]["status"] == "not_found"
    result = make_findings(bundle, manifest, [verdict], locate_crlf=True, **options)
    first, second = result["findings"][0]["evidence"]
    assert first["evidence_location"]["status"] == "claim_mismatch"
    loc = second["evidence_location"]
    assert loc["status"] == "located_crlf_unclaimed" and second["exact_quote"] == "α\nβ"
    assert (loc["start_character"], loc["end_character"]) == (3, 7)
    assert source[loc["start_byte"]:loc["end_byte"]].decode() == "α\r\nβ"
