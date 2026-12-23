"""Offline HTML renderers for strict HBQ-RS long-form reports.

The rendered document is a view over a report JSON object.  Its browser-only
weighting editor creates an explicitly non-canonical profile preview; it never
writes back to the report or sends data anywhere.
"""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re
import stat
from typing import Any, Mapping, Sequence

from .core import HBQError
from .longform import (
    _legacy_pre_scope_compatible,
    _reported_score_label,
    _validate_workflow_score_details,
)


def _text(value: Any) -> str:
    return escape(str(value), quote=True)


def _score_text(score: Mapping[str, Any] | None) -> str:
    if not isinstance(score, Mapping):
        return "Not observed"
    return f"{float(score['observed']):.1f}"


def _bounds_text(score: Mapping[str, Any] | None) -> str:
    if not isinstance(score, Mapping):
        return "Not available"
    return f"{float(score['lower']):.1f}\u2013{float(score['upper']):.1f}"


def _result_bounds_text(result: Mapping[str, Any] | None) -> str:
    return _bounds_text(result.get("score") or result.get("unobserved_bounds")) if isinstance(result, Mapping) else "Not available"


def _result_score(result: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    return result.get("score") if isinstance(result, Mapping) else None


def _percent(value: Any) -> str:
    return f"{float(value):.1%}"


def _domain_coverage(value: Any) -> str:
    return "Not scored" if value is None else _percent(value)


def _completion_label(report: Mapping[str, Any]) -> str:
    status = str(report["completion_contract"]["completion_status"])
    return "Work in progress" if status == "work_in_progress" else status.replace("_", " ").title()


def _safe_json(value: Mapping[str, Any]) -> str:
    """Serialize data for a script element without allowing tag termination."""

    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace(
        "<", "\\u003c"
    ).replace(">", "\\u003e").replace("&", "\\u0026")


def _scorecard_css() -> str:
    return """
.hbqrs-scorecard{--hbq-ink:#172033;--hbq-muted:#536176;--hbq-line:#c9d3df;--hbq-panel:#f5f8fb;--hbq-panel-strong:#eaf2f7;--hbq-accent:#116b83;--hbq-accent-strong:#084d63;--hbq-good:#176343;--hbq-focus:#9a3412;color:var(--hbq-ink);background:#fff;border:1px solid var(--hbq-line);border-radius:16px;padding:1rem;font:16px/1.42 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;max-width:58rem;box-shadow:0 8px 22px rgba(23,32,51,.08)}.hbqrs-scorecard *{box-sizing:border-box}.hbqrs-scorecard h2,.hbqrs-scorecard h3,.hbqrs-scorecard p{margin:0}.hbqrs-scorecard a{color:var(--hbq-accent-strong);text-underline-offset:.15em}.hbqrs-scorecard__header{display:flex;align-items:start;justify-content:space-between;gap:.75rem}.hbqrs-scorecard__eyebrow{color:var(--hbq-muted);font-size:.76rem;font-weight:750;letter-spacing:.08em;text-transform:uppercase}.hbqrs-scorecard__title{font-size:1.12rem;line-height:1.2;margin-top:.16rem}.hbqrs-scorecard__chips{display:flex;flex-wrap:wrap;gap:.35rem;margin:.7rem 0}.hbqrs-scorecard__chip{display:inline-flex;align-items:center;min-height:1.72rem;max-width:100%;padding:.15rem .48rem;border:1px solid var(--hbq-line);border-radius:999px;background:#fff;color:var(--hbq-ink);font-size:.78rem;font-weight:680;line-height:1.16;overflow-wrap:anywhere}.hbqrs-scorecard__chip--state{border-color:var(--hbq-accent);background:var(--hbq-panel-strong);color:var(--hbq-accent-strong)}.hbqrs-scorecard__hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(12rem,.8fr);gap:1rem;align-items:center;background:linear-gradient(135deg,var(--hbq-panel-strong),#fff);border:1px solid var(--hbq-line);border-radius:12px;padding:.85rem}.hbqrs-scorecard__label{color:var(--hbq-muted);font-size:.78rem;font-weight:750;letter-spacing:.05em;text-transform:uppercase}.hbqrs-scorecard__hero-value{font-size:3rem;font-weight:800;letter-spacing:-.06em;line-height:1;margin:.14rem 0}.hbqrs-scorecard__bounds{color:var(--hbq-muted);font-size:.9rem}.hbqrs-scorecard__interval{margin-top:.65rem}.hbqrs-scorecard__interval-track{position:relative;height:.62rem;border-radius:999px;background:var(--hbq-line);overflow:hidden}.hbqrs-scorecard__interval-range{position:absolute;left:var(--hbq-lower);right:calc(100% - var(--hbq-upper));top:0;bottom:0;background:var(--hbq-accent)}.hbqrs-scorecard__interval-observed{position:absolute;left:calc(var(--hbq-observed) - .32rem);top:-.17rem;width:.96rem;height:.96rem;border:2px solid #fff;border-radius:50%;background:var(--hbq-accent-strong);box-shadow:0 0 0 1px var(--hbq-accent-strong)}.hbqrs-scorecard__interval-text{display:block;margin-top:.28rem;color:var(--hbq-muted);font-size:.78rem}.hbqrs-scorecard__coverage{display:flex;align-items:center;gap:.5rem;margin-top:.75rem;font-size:.84rem}.hbqrs-scorecard__coverage-track{flex:1;min-width:4rem;height:.48rem;overflow:hidden;border-radius:999px;background:var(--hbq-line)}.hbqrs-scorecard__coverage-fill{display:block;width:var(--hbq-coverage);height:100%;background:var(--hbq-good)}.hbqrs-scorecard__coverage-text{white-space:nowrap;font-weight:700}.hbqrs-scorecard__custom{display:grid;grid-template-columns:auto minmax(0,1fr);gap:.2rem .7rem;align-items:center;margin-top:.7rem;padding:.65rem .75rem;border:1px solid var(--hbq-line);border-radius:10px;background:var(--hbq-panel);min-width:0}.hbqrs-scorecard__custom-value{font-size:1.35rem;font-weight:780;letter-spacing:-.03em;line-height:1.1}.hbqrs-scorecard__custom-copy{min-width:0}.hbqrs-scorecard__note{color:var(--hbq-muted);font-size:.83rem;overflow-wrap:anywhere}.hbqrs-scorecard ul{margin:.35rem 0;padding-left:1.15rem}.hbqrs-scorecard details{border-top:1px solid var(--hbq-line);margin-top:.65rem;padding-top:.55rem}.hbqrs-scorecard summary{cursor:pointer;font-weight:720}.hbqrs-scorecard summary:focus-visible,.hbqrs-scorecard a:focus-visible{outline:3px solid var(--hbq-focus);outline-offset:2px}.hbqrs-scorecard__footer{border-top:1px solid var(--hbq-line);margin-top:.75rem!important;padding-top:.55rem}@media (prefers-color-scheme:dark){.hbqrs-scorecard{--hbq-ink:#e9f0f8;--hbq-muted:#b8c4d1;--hbq-line:#40516a;--hbq-panel:#172334;--hbq-panel-strong:#1b3444;--hbq-accent:#65c9e5;--hbq-accent-strong:#b8ecfa;--hbq-good:#87d9a7;--hbq-focus:#ffcf70;background:#101923;box-shadow:none}.hbqrs-scorecard__chip{background:#101923}.hbqrs-scorecard__hero{background:linear-gradient(135deg,var(--hbq-panel-strong),#101923)}.hbqrs-scorecard__interval-observed{border-color:#101923}}@media (forced-colors:active){.hbqrs-scorecard{forced-color-adjust:auto;box-shadow:none}.hbqrs-scorecard__interval-range,.hbqrs-scorecard__coverage-fill{background:Highlight}.hbqrs-scorecard__interval-observed{background:CanvasText;border-color:Canvas;box-shadow:0 0 0 1px CanvasText}.hbqrs-scorecard__chip--state{color:HighlightText;background:Highlight;border-color:Highlight}}@media (max-width:24.5rem){.hbqrs-scorecard{padding:.75rem;border-radius:12px}.hbqrs-scorecard__header,.hbqrs-scorecard__hero{display:block}.hbqrs-scorecard__hero-value{font-size:2.55rem}.hbqrs-scorecard__hero>div+div{margin-top:.7rem}.hbqrs-scorecard__chips{gap:.28rem}.hbqrs-scorecard__chip{font-size:.74rem}.hbqrs-scorecard__custom{grid-template-columns:1fr}}@media print{@page{size:auto;margin:.4in}.hbqrs-scorecard{max-width:none;box-shadow:none;break-inside:avoid-page;page-break-inside:avoid;color:#000;background:#fff}.hbqrs-scorecard__hero{background:#fff}.hbqrs-scorecard__chip{color:#000;background:#fff}.hbqrs-scorecard details{break-inside:avoid-page;page-break-inside:avoid}}
""".strip()


def _hierarchy_card(
    hierarchy: Mapping[str, Any] | None, *, unit_labels: Mapping[str, str]
) -> str:
    if not isinstance(hierarchy, Mapping):
        return ""
    global_component = hierarchy["global_component"]
    local_component = hierarchy["local_component"]
    assignments = local_component["unit_weight_assignments"]
    modifiers = [assignment for assignment in assignments if assignment["weight_class"] != "ordinary"]
    weights = ""
    if modifiers:
        items = "".join(
            "<li>{}: <code>{}</code>; modifier {}, effective {}</li>".format(
                _text(str(assignment["weight_class"]).replace("_", " ")),
                _text(unit_labels.get(str(assignment["unit_id"]), str(assignment["unit_id"]))),
                _text(f"{float(assignment['class_modifier']):.6g}"),
                _text(_percent(assignment["effective_weight"])),
            )
            for assignment in modifiers
        )
        weights = (
            "<details><summary>Active local-unit modifiers ({})</summary><ul>{}</ul></details>".format(
                len(modifiers), items
            )
        )
    weakest = local_component.get("selected_weakest_unit_id")
    weakest_text = ""
    if weakest is not None:
        weakest_label = unit_labels.get(str(weakest), str(weakest))
        weakest_text = f" Weakest selected unit: <code>{_text(weakest_label)}</code>."
    trimmed_tail = local_component.get("trimmed_tail")
    trimmed_text = ""
    if isinstance(trimmed_tail, Mapping):
        excluded = {
            str(item["role"]): unit_labels.get(str(item["unit_id"]), str(item["unit_id"]))
            for item in trimmed_tail["excluded_units"]
        }
        trimmed_text = " Tail trim: {} eligible, {} retained; low <code>{}</code>, high <code>{}</code>.".format(
            _text(trimmed_tail["eligible_unit_count"]),
            _text(trimmed_tail["retained_unit_count"]),
            _text(excluded["lowest_tail"]),
            _text(excluded["highest_tail"]),
        )
    return """
<aside class="hbqrs-scorecard__custom" aria-label="Noncanonical custom composite">
  <div><p class="hbqrs-scorecard__label">Custom-weighted composite · noncanonical</p><div class="hbqrs-scorecard__custom-value">{score}</div><p class="hbqrs-scorecard__note">Bounds {bounds}</p></div>
  <div class="hbqrs-scorecard__custom-copy"><p class="hbqrs-scorecard__note">Profile <code>{profile}</code> · global {global_weight} · local {local_weight} · <code>{reducer}</code>.{weakest}{trimmed}</p>{weights}</div>
</aside>
""".format(
        score=_text(_score_text(hierarchy["score"])),
        bounds=_text(_bounds_text(hierarchy["score"])),
        profile=_text(hierarchy["profile_id"]),
        global_weight=_text(_percent(global_component["effective_weight"])),
        local_weight=_text(_percent(local_component["effective_weight"])),
        reducer=_text(hierarchy["local_reducer"]),
        weakest=weakest_text,
        trimmed=trimmed_text,
        weights=weights,
    )


CARD_LAYOUTS = ("summary", "compact", "minimal")


def _interval_markup(score: Mapping[str, Any] | None, *, label: str) -> str:
    if not isinstance(score, Mapping):
        return f'<p class="hbqrs-scorecard__interval-text">{_text(label)} not observed.</p>'
    lower = float(score["lower"])
    upper = float(score["upper"])
    observed = float(score["observed"])
    return """
<div class="hbqrs-scorecard__interval" role="img" aria-label="{label}: observed {observed:.1f}; bounds {lower:.1f} to {upper:.1f}">
  <div class="hbqrs-scorecard__interval-track" aria-hidden="true"><span class="hbqrs-scorecard__interval-range" style="--hbq-lower:{lower:.4f}%;--hbq-upper:{upper:.4f}%"></span><span class="hbqrs-scorecard__interval-observed" style="--hbq-observed:{observed:.4f}%"></span></div>
  <span class="hbqrs-scorecard__interval-text">Observed {observed:.1f} · bounds {lower:.1f}–{upper:.1f}</span>
</div>
""".format(label=_text(label), observed=observed, lower=lower, upper=upper)


def _coverage_markup(result: Mapping[str, Any] | None) -> str:
    if not isinstance(result, Mapping):
        return '<p class="hbqrs-scorecard__note">Coverage not observed.</p>'
    coverage = float(result["coverage"])
    return """
<div class="hbqrs-scorecard__coverage"><span class="hbqrs-scorecard__coverage-track" role="progressbar" aria-label="Whole-work coverage" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{percent:.1f}"><span class="hbqrs-scorecard__coverage-fill" style="--hbq-coverage:{percent:.4f}%"></span></span><span class="hbqrs-scorecard__coverage-text">Coverage {percent:.1f}%</span></div>
""".format(percent=coverage * 100)


def _confidence_diagnostics_markup(result: Mapping[str, Any] | None) -> str:
    if not isinstance(result, Mapping):
        return ""
    diagnostics = result.get("confidence_diagnostics")
    if not isinstance(diagnostics, Mapping):
        return ""
    rows = "".join(
        "<li><strong>{}</strong>: raw mean {}; lower weighted median {}; assessed-effective-weight share at 75% {}; mass {}</li>".format(
            _text(role.replace("_", " ")),
            _text(
                "Not observed"
                if aggregate["assessed_raw_confidence_weighted_mean"] is None
                else _percent(aggregate["assessed_raw_confidence_weighted_mean"])
            ),
            _text(
                "Not observed"
                if aggregate["assessed_raw_confidence_weighted_median"] is None
                else _percent(aggregate["assessed_raw_confidence_weighted_median"])
            ),
            _text(
                "Not observed"
                if aggregate["assessed_effective_weight_threshold_shares"]["gte_0_75"] is None
                else _percent(aggregate["assessed_effective_weight_threshold_shares"]["gte_0_75"])
            ),
            _text(
                "Not observed"
                if aggregate["effective_confidence_mass"]["value"] is None
                else _percent(aggregate["effective_confidence_mass"]["value"])
            ),
        )
        for role, aggregate in diagnostics["roles"].items()
    )
    calibration = diagnostics["calibration"]
    return """
  <details class="hbqrs-scorecard__diagnostics">
    <summary>Secondary confidence diagnostics (uncalibrated)</summary>
    <p class="hbqrs-scorecard__note">Raw evaluator-confidence descriptives only: not score, coverage, or probability of correctness.</p>
    <ul>{rows}</ul>
    <p class="hbqrs-scorecard__note">Threshold shares are assessed-effective-weight shares; the lower weighted median selects the lower confidence at an exact-half tie. Effective confidence mass is confidence-weighted applicable question weight, not coverage. Calibration: {status}; {reason}</p>
  </details>
""".format(
        rows=rows,
        status=_text(calibration["status"].lower()),
        reason=_text(calibration["reason"]),
    )


def _scorecard_markup(
    report: Mapping[str, Any], *, layout: str = "summary", _legacy_pre_scope_note: bool = False,
    _legacy_pre_sample_note: bool = False,
) -> str:
    if layout not in CARD_LAYOUTS:
        raise ValueError(f"layout must be one of: {', '.join(CARD_LAYOUTS)}")
    global_result = report["global_result"]
    local_results = report["local_results"]
    hierarchy = report["hierarchical_score"]
    unit_labels = {str(result["scope_id"]): str(result["label"]) for result in local_results}
    domains = global_result["domains"] if isinstance(global_result, Mapping) else []
    domain_rows = "".join(
        "<li>{}: {} ({}, bounds {})</li>".format(
            _text(domain["title"]),
            _text(_score_text(domain["score"])),
            _text(_domain_coverage(domain["coverage"])),
            _text(_result_bounds_text(domain)),
        )
        for domain in domains
    ) or "<li>No whole-work domain scores were observed.</li>"
    local_summary = "No local unit scores were observed."
    observed_local = [result for result in local_results if isinstance(result.get("score"), Mapping)]
    if observed_local:
        weakest = min(enumerate(observed_local), key=lambda pair: (pair[1]["score"]["observed"], pair[0]))[1]
        local_summary = "{} local units; lowest observed local score: {} ({}, bounds {}).".format(
            len(local_results),
            _score_text(weakest["score"]),
            _text(weakest["label"]),
            _bounds_text(weakest["score"]),
        )
    state = global_result["control_state"] if isinstance(global_result, Mapping) else "Not available"
    coverage = _percent(global_result["coverage"]) if isinstance(global_result, Mapping) else "Not available"
    status = global_result.get("score_status") if isinstance(global_result, Mapping) else None
    bundle_id = str(report["route"]["global_bundle_id"])
    evaluated_format = bundle_id.split(".", 1)[0].replace("_", " ").title()
    local_coverage = (
        "{} across {} unit(s)".format(_text(report["route"]["local_coverage_mode"]), len(local_results))
        if local_results
        else "No local units or scores were observed."
    )
    chips = "".join(
        '<span class="hbqrs-scorecard__chip{}">{}</span>'.format(
            modifier, _text(text)
        )
        for text, modifier in (
            (f"Control: {state}", " hbqrs-scorecard__chip--state"),
            *(((f"Score status: {status}", ""),) if status is not None else ()),
            (_completion_label(report), ""),
            (f"Coverage: {coverage}", ""),
            (f"Format: {evaluated_format}", ""),
            (f"Scope: {report['orientation']['evaluated_scope']}", ""),
            (f"Bundle: {bundle_id}", ""),
            *(((f"Selected modules: {len(report['route']['module_ids'])}", ""),) if not _legacy_pre_scope_note else ()),
            (f"Source: {report['artifact']['artifact_id']}", ""),
        )
    )
    breakdown = "" if layout != "summary" else """
  <details open>
    <summary>Whole-work domains ({domain_count})</summary>
    <ul>{domains}</ul>
  </details>
  <details open>
    <summary>Local trajectory</summary>
    <p>{local_summary}</p>
  </details>
""".format(domain_count=len(domains), domains=domain_rows, local_summary=local_summary)
    local_readout = "" if layout == "minimal" else """
  <details>
    <summary>Local readout</summary>
    <p class="hbqrs-scorecard__note">{local_coverage}. {local_summary}</p>
  </details>
""".format(local_coverage=local_coverage, local_summary=local_summary)
    score_label = "Canonical whole-work score" if _legacy_pre_scope_note else "Whole-work score for selected modules"
    scope_note = "" if _legacy_pre_scope_note else (
        '<p class="hbqrs-scorecard__note">Whole-work scores and coverage apply to the selected criteria; '
        'scores from different module selections are not automatically comparable.</p>\n  '
    )
    if (local_results and report["route"]["local_coverage_mode"] == "sampled"
            and not (_legacy_pre_scope_note or _legacy_pre_sample_note)):
        eligible = report["artifact"]["unit_count"] - len(report["route"]["non_substantive_unit_ids"])
        scope_note += (
            f'<p class="hbqrs-scorecard__note">Local sample: {len(local_results)} of {eligible} eligible units. '
            'Bounds do not account for omitted units.</p>\n  '
        )
    return """
<section class="hbqrs-scorecard">
  <header class="hbqrs-scorecard__header"><div><p class="hbqrs-scorecard__eyebrow">HBQ-RS · long-form</p><h2 class="hbqrs-scorecard__title">Scorecard</h2></div></header>
  <div class="hbqrs-scorecard__chips" aria-label="Evaluation context">{chips}</div>
  <section class="hbqrs-scorecard__hero" aria-label="{score_label}"><div><p class="hbqrs-scorecard__label">{score_label}</p><div class="hbqrs-scorecard__hero-value">{global_score}</div><p class="hbqrs-scorecard__bounds">Bounds {global_bounds}</p>{interval}</div><div>{coverage_bar}</div></section>
  {scope_note}<p class="hbqrs-scorecard__bounds">Bounds describe sensitivity to unassessed criteria, not a confidence interval. Historical ladder handling can make an upper bound too low when an unassessed lower threshold suppresses a higher YES.</p>
  {hierarchy}
  {local_readout}
  {breakdown}
  {confidence_diagnostics}
  <p class="hbqrs-scorecard__note hbqrs-scorecard__footer"><a href="https://github.com/HaileyStorm/Creative-Writing-Rubrics">Creative-Writing-Rubrics</a> · <a href="https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/main/docs/DONATIONS.md">Support this project</a></p>
</section>
""".format(
        hierarchy=_hierarchy_card(hierarchy, unit_labels=unit_labels),
        global_score=_text(_score_text(_result_score(global_result))),
        global_bounds=_text(_result_bounds_text(global_result)),
        chips=chips,
        score_label=_text(score_label),
        scope_note=scope_note,
        interval=_interval_markup(_result_score(global_result), label=score_label),
        coverage_bar=_coverage_markup(global_result),
        local_readout=local_readout,
        breakdown=breakdown,
        confidence_diagnostics=_confidence_diagnostics_markup(global_result),
    )


def render_html_scorecard(
    report: Mapping[str, Any], *, layout: str = "summary", _legacy_pre_scope_note: bool = False,
    _legacy_pre_sample_note: bool = False,
) -> str:
    """Render an embeddable no-script scorecard with scoped styling.

    The charset declaration also makes the fragment safe to open directly as
    a standalone ``.html`` file without changing how it embeds in a document.
    """

    _validate_workflow_score_details(report)
    card = _scorecard_markup(report, layout=layout, _legacy_pre_scope_note=_legacy_pre_scope_note,
                             _legacy_pre_sample_note=_legacy_pre_sample_note)
    return f'<meta charset="utf-8"><style>{_scorecard_css()}</style>\n{card}'


def _table_rows(results: Sequence[Mapping[str, Any]]) -> str:
    return "".join(
        "<tr><th scope=\"row\">{}</th><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            _text(_reported_score_label(result)),
            _text(result["control_state"]),
            _text(_percent(result["coverage"])),
            _text(_score_text(result["score"])),
            _text(_result_bounds_text(result)),
        )
        for result in results
    )


def _domain_rows(result: Mapping[str, Any] | None) -> str:
    if not isinstance(result, Mapping):
        return "<tr><td colspan=\"4\">No whole-work result was observed.</td></tr>"
    return "".join(
        "<tr><th scope=\"row\">{}</th><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            _text(domain["title"]),
            _text(_domain_coverage(domain["coverage"])),
            _text(_score_text(domain["score"])),
            _text(_result_bounds_text(domain)),
        )
        for domain in result["domains"]
    ) or "<tr><td colspan=\"4\">No whole-work domain scores were observed.</td></tr>"


def _finding_markup(findings: Sequence[Mapping[str, Any]]) -> str:
    if not findings:
        return "<p>No synthesis findings were recorded.</p>"
    chunks: list[str] = []
    for finding in findings:
        evidence = ", ".join(f"<code>{_text(item)}</code>" for item in finding["evidence_refs"])
        criteria = ", ".join(f"<code>{_text(item)}</code>" for item in finding["criterion_ids"])
        chunks.append(
            "<article class=\"hbqrs-finding\"><h3>{}: {}</h3><p>{}</p>"
            "<p><strong>Evidence references:</strong> {}<br><strong>Criteria:</strong> {}</p></article>".format(
                _text(str(finding["kind"]).replace("_", " ").title()),
                _text(finding["finding"]),
                _text(finding["why_it_matters"]),
                evidence,
                criteria,
            )
        )
    return "\n".join(chunks)


def _warning_markup(warnings: Sequence[Any]) -> str:
    if not warnings:
        return "<p>No warnings were recorded.</p>"
    return "<ul>" + "".join(f"<li>{_text(warning)}</li>" for warning in warnings) + "</ul>"


def _document_css() -> str:
    return _scorecard_css() + """
body{margin:0;background:#eef2f7;color:#172033;font:16px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:72rem;margin:0 auto;padding:1.5rem}.hbqrs-report-header{margin-bottom:1.25rem}.hbqrs-report-header h1{margin:.1rem 0}.hbqrs-report-header p{max-width:70ch;color:#546177}section{background:#fff;border:1px solid #cad2de;border-radius:12px;padding:1rem;margin:1rem 0}h2{margin-top:.1rem}h3{margin-bottom:.35rem}table{border-collapse:collapse;width:100%;overflow-wrap:anywhere}th,td{border-bottom:1px solid #cad2de;padding:.45rem;text-align:left;vertical-align:top}th{background:#f7f9fc}th[scope=row]{font-weight:650}caption{text-align:left;font-weight:700;margin:.3rem 0}.hbqrs-finding{border-left:4px solid #176b87;padding:.1rem .8rem;margin:.75rem 0;background:#f7f9fc}.hbqrs-editor-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.75rem}.hbqrs-editor-grid label{display:block;font-weight:650}.hbqrs-editor-grid input,.hbqrs-editor-grid select{font:inherit;max-width:100%;padding:.35rem;border:1px solid #64748b;border-radius:5px}.hbqrs-editor-actions{display:flex;gap:.75rem;flex-wrap:wrap;margin-top:.75rem}button{font:inherit;font-weight:650;padding:.45rem .7rem;border:1px solid #176b87;background:#176b87;color:#fff;border-radius:5px;cursor:pointer}button:hover{background:#0f5068}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #f59e0b;outline-offset:2px}.hbqrs-preview{margin-top:1rem;padding:.75rem;background:#f7f9fc;border-left:4px solid #176b87}.hbqrs-error{color:#9f1239;font-weight:650}.hbqrs-muted{color:#546177}.hbqrs-screen-only{display:block}@media (prefers-color-scheme:dark){.hbqrs-error{color:#ffb4ab}}@media (max-width:40rem){main{padding:.75rem}section{padding:.75rem;overflow-x:auto}}@media print{body{background:#fff}main{max-width:none;padding:0}.hbqrs-report-intro{break-inside:avoid-page;page-break-inside:avoid}.hbqrs-report-header{break-after:avoid-page;page-break-after:avoid}.hbqrs-scorecard{border-color:#777;break-before:avoid-page;page-break-before:avoid}.hbqrs-warnings{break-inside:avoid-page;page-break-inside:avoid}.hbqrs-screen-only{display:none!important}button{display:none}}
"""


def _editor_script(*, legacy: bool = False) -> str:
    """Return static JS. Dynamic report strings are only assigned with textContent."""

    profile_checks = "" if legacy else """
    write('hbqrs-preview-components', '');
    write('hbqrs-preview-weights', '');
    if (!Number.isFinite(value.global_weight + value.local_weight) ||
        (value.local_reducer !== 'weighted_mean' && value.local_weight === 0)) {
      write('hbqrs-preview-value', 'Not available');
      write('hbqrs-preview-status', 'Use a finite combined weight and a positive local weight for weakest unit or tail trim.');
      $('hbqrs-preview-status').className = 'hbqrs-error';
      return null;
    }"""
    return (r"""
(() => {
  'use strict';
  const report = JSON.parse(document.getElementById('hbqrs-report-data').textContent);
  const global = report.global_result;
  const locals = report.local_results || [];
  const $ = (id) => document.getElementById(id);
  const interval = (result) => result && result.score && Number.isFinite(Number(result.score.observed)) ? result.score : null;
  const number = (id) => Number($(id).value);
  const validWeight = (value) => Number.isFinite(value) && value >= 0;
  const fmt = (value) => Number(value).toFixed(1);
  const pct = (value) => `${(Number(value) * 100).toFixed(1)}%`;
  const weighted = (items, weights) => {
    const total = weights.reduce((sum, value) => sum + value, 0);
    if (!(total > 0)) return null;
    return ['observed', 'lower', 'upper'].reduce((output, key) => {
      output[key] = items.reduce((sum, item, index) => sum + Number(item[key]) * weights[index], 0) / total;
      return output;
    }, {});
  };
  const write = (id, value) => { $(id).textContent = value; };
  const profile = () => {
    const selected = new Set(Array.from($('hbqrs-unfinished-units').selectedOptions).map((option) => option.value));
    const modifier = number('hbqrs-unfinished-modifier');
    const value = {
      profile_version: 1,
      profile_id: $('hbqrs-profile-id').value.trim() || 'browser-preview',
      global_weight: number('hbqrs-global-weight'),
      local_weight: number('hbqrs-local-weight'),
      local_reducer: $('hbqrs-local-reducer').value,
    };
    if (selected.size) { value.unfinished_unit_ids = Array.from(selected); value.unfinished_unit_weight = modifier; }
    if (number('hbqrs-prologue-epilogue-modifier') !== 1) value.prologue_epilogue_weight = number('hbqrs-prologue-epilogue-modifier');
    return value;
  };
  const update = () => {
    const value = profile();""" + profile_checks + r"""
    const values = [value.global_weight, value.local_weight, number('hbqrs-unfinished-modifier'), number('hbqrs-prologue-epilogue-modifier')];
    if (!/^[a-z0-9_.-]+$/.test(value.profile_id) || !values.every(validWeight) || !(value.global_weight + value.local_weight > 0)) {
      write('hbqrs-preview-status', 'Use a lowercase profile ID and finite, non-negative weights with a positive global/local total.');
      $('hbqrs-preview-status').className = 'hbqrs-error';
      write('hbqrs-preview-value', 'Not available');
      return null;
    }
    const globalScore = interval(global);
    if (value.global_weight > 0 && !globalScore) {
      write('hbqrs-preview-status', 'A positive global weight requires a whole-work score interval.');
      $('hbqrs-preview-status').className = 'hbqrs-error';
      write('hbqrs-preview-value', 'Not available');
      return null;
    }
    const selectedUnfinished = new Set(value.unfinished_unit_ids || []);
    const modifierFor = (result) => selectedUnfinished.has(result.scope_id) ? value.unfinished_unit_weight : /^(prologue|epilogue)\b/i.test(result.label) ? (value.prologue_epilogue_weight === undefined ? 1 : value.prologue_epilogue_weight) : 1;
    const positive = locals.map((result, index) => [result, modifierFor(result), index]).filter((entry) => entry[1] > 0);
    if (value.local_weight > 0 && (!positive.length || positive.some((entry) => !interval(entry[0])))) {
      write('hbqrs-preview-status', 'A positive local weight requires at least one positive-weight local score interval.');
      $('hbqrs-preview-status').className = 'hbqrs-error';
      write('hbqrs-preview-value', 'Not available');
      return null;
    }
    let localScore = null;
    let weakest = null;
    let trimmed = null;
    let retained = positive;
    let normalized = positive.reduce((sum, entry) => sum + entry[1], 0);
    if (value.local_weight > 0) {
      if (value.local_reducer === 'weakest_unit') {
        const selected = positive.reduce((best, entry) => !best || Number(interval(entry[0]).observed) < Number(interval(best[0]).observed) ? entry : best, null);
        localScore = interval(selected[0]);
        weakest = selected[0].scope_id;
      } else if (value.local_reducer === 'trim_one_per_tail') {
        if (positive.length < 3) {
          write('hbqrs-preview-status', 'Trim one per tail requires at least three positive-weight local score intervals.');
          $('hbqrs-preview-status').className = 'hbqrs-error';
          write('hbqrs-preview-value', 'Not available');
          return null;
        }
        const lowest = positive.reduce((best, entry) => !best || Number(interval(entry[0]).observed) < Number(interval(best[0]).observed) ? entry : best, null);
        const highest = positive.reduce((best, entry) => !best || Number(interval(entry[0]).observed) >= Number(interval(best[0]).observed) ? entry : best, null);
        retained = positive.filter((entry) => entry[2] !== lowest[2] && entry[2] !== highest[2]);
        normalized = retained.reduce((sum, entry) => sum + entry[1], 0);
        localScore = weighted(retained.map((entry) => interval(entry[0])), retained.map((entry) => entry[1]));
        trimmed = {lowest, highest};
      } else {
        localScore = weighted(positive.map((entry) => interval(entry[0])), positive.map((entry) => entry[1]));
      }
    }
    const components = [];
    const componentWeights = [];
    if (value.global_weight > 0) { components.push(globalScore); componentWeights.push(value.global_weight); }
    if (value.local_weight > 0) { components.push(localScore); componentWeights.push(value.local_weight); }
    const score = weighted(components, componentWeights);
    const total = value.global_weight + value.local_weight;
    write('hbqrs-preview-value', `${fmt(score.observed)} (bounds ${fmt(score.lower)}–${fmt(score.upper)})`);
    write('hbqrs-preview-components', `Effective global ${pct(value.global_weight / total)}; effective local ${pct(value.local_weight / total)}; reducer ${value.local_reducer}${weakest ? `; weakest ${weakest}` : ''}${trimmed ? `; trimmed low ${trimmed.lowest[0].scope_id}, high ${trimmed.highest[0].scope_id}` : ''}.`);
    const selectedLabels = Array.from($('hbqrs-unfinished-units').selectedOptions).map((option) => option.textContent).join(', ');
    const prologue = value.prologue_epilogue_weight === undefined ? '' : ` Shared prologue/epilogue modifier ${value.prologue_epilogue_weight.toFixed(3)}.`;
    const retainedIndices = new Set(retained.map((entry) => entry[2]));
    const effectiveWeight = (result, index) => retainedIndices.has(index) && normalized > 0 ? pct(modifierFor(result) / normalized) : '0.0%';
    write('hbqrs-preview-weights', `${selectedLabels ? `Shared unfinished-unit modifier ${value.unfinished_unit_weight.toFixed(3)} for ${selectedLabels}.` : 'All ordinary local units retain equal requested weight.'}${prologue} Effective local weights: ${locals.map((result, index) => `${result.label}: ${effectiveWeight(result, index)}`).join(' · ')}`);
    write('hbqrs-preview-status', 'Preview calculated from existing intervals only. It is not the canonical whole-work score.');
    $('hbqrs-preview-status').className = 'hbqrs-muted';
    return value;
  };
  const addUnfinishedChoices = () => {
    const holder = $('hbqrs-unfinished-units');
    locals.forEach((result) => {
      const option = document.createElement('option'); option.value = result.scope_id; option.textContent = result.label; holder.append(option);
    });
  };
  $('hbqrs-global-weight').addEventListener('input', update);
  $('hbqrs-local-weight').addEventListener('input', update);
  $('hbqrs-local-reducer').addEventListener('change', update);
  $('hbqrs-profile-id').addEventListener('input', update);
  $('hbqrs-unfinished-modifier').addEventListener('input', update);
  $('hbqrs-unfinished-units').addEventListener('change', update);
  $('hbqrs-prologue-epilogue-modifier').addEventListener('input', update);
  $('hbqrs-download-profile').addEventListener('click', () => {
    const value = update(); if (!value) return;
    const blob = new Blob([JSON.stringify(value, null, 2) + '\n'], {type: 'application/json'});
    const anchor = document.createElement('a'); anchor.href = URL.createObjectURL(blob);
    anchor.download = `${value.profile_id}.json`; document.body.append(anchor); anchor.click(); anchor.remove(); URL.revokeObjectURL(anchor.href);
  });
  const embeds = JSON.parse(document.getElementById('hbqrs-embed-data').textContent);
  const updateEmbed = () => { $('hbqrs-embed-code').value = embeds[$('hbqrs-card-layout').value]; };
  $('hbqrs-card-layout').addEventListener('change', updateEmbed);
  $('hbqrs-select-embed').addEventListener('click', () => { $('hbqrs-embed-code').focus(); $('hbqrs-embed-code').select(); });
  updateEmbed();
  addUnfinishedChoices(); update();
})();
""").strip()


def render_html_report(
    report: Mapping[str, Any], *, title: str = "HBQ-RS long-form evaluation",
    _legacy_pre_scope_note: bool = False, _legacy_editor: bool = False,
    _legacy_pre_sample_note: bool = False,
) -> str:
    """Render a self-contained, offline interactive HTML report.

    The browser editor is an optional preview/export aid.  It derives a strict
    hierarchical-profile JSON object from the report's existing intervals and
    leaves the supplied report untouched.
    """

    _validate_workflow_score_details(report)
    if not isinstance(title, str) or not title:
        raise ValueError("title must be a non-empty string")
    orientation = report["orientation"]
    document = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title><style>__CSS__</style></head><body><main>
<div class="hbqrs-report-intro"><header class="hbqrs-report-header"><h1>__TITLE__</h1><p>__PREMISE__</p><p><strong>Evaluated scope:</strong> __SCOPE__</p></header>
__SCORECARD__</div>
<section aria-labelledby="hbqrs-domains-title"><h2 id="hbqrs-domains-title">Whole-work domain breakdown</h2>
<table><caption>Domain scores and uncertainty bounds</caption><thead><tr><th scope="col">Domain</th><th scope="col">Coverage</th><th scope="col">Observed</th><th scope="col">Bounds</th></tr></thead><tbody>__DOMAIN_ROWS__</tbody></table></section>
<section aria-labelledby="hbqrs-locals-title"><h2 id="hbqrs-locals-title">Local trajectory</h2>
<table><caption>Independent local diagnostics</caption><thead><tr><th scope="col">Unit</th><th scope="col">Control state</th><th scope="col">Coverage</th><th scope="col">Observed</th><th scope="col">Bounds</th></tr></thead><tbody>__LOCAL_ROWS__</tbody></table>
<p class="hbqrs-muted">Local diagnostics do not overwrite or average into the canonical whole-work score. They show where the profile is strong, weak, or uneven.</p></section>
<section aria-labelledby="hbqrs-findings-title"><h2 id="hbqrs-findings-title">Findings and evidence references</h2>__FINDINGS__</section>
<section class="hbqrs-warnings" aria-labelledby="hbqrs-warnings-title"><h2 id="hbqrs-warnings-title">Warnings</h2>__WARNINGS__</section>
<section class="hbqrs-screen-only" aria-labelledby="hbqrs-editor-title"><h2 id="hbqrs-editor-title">Custom composite preview</h2>
<p>Use this optional view to combine existing global and local intervals under an explicit profile. It does not change the report, its control states, or the canonical whole-work score.</p>
<div class="hbqrs-editor-grid"><label for="hbqrs-profile-id">Profile ID<input id="hbqrs-profile-id" value="browser-preview" pattern="[a-z0-9_.-]+"></label><label for="hbqrs-global-weight">Global requested weight<input id="hbqrs-global-weight" type="number" min="0" step="0.1" value="1"></label><label for="hbqrs-local-weight">Local requested weight<input id="hbqrs-local-weight" type="number" min="0" step="0.1" value="1"></label><label for="hbqrs-local-reducer">Local reducer<select id="hbqrs-local-reducer"><option value="weighted_mean">Weighted mean</option><option value="weakest_unit">Weakest unit</option><option value="trim_one_per_tail">Trim one low and one high local result (3+ units)</option></select></label></div>
<div class="hbqrs-editor-grid"><label for="hbqrs-unfinished-modifier">Shared unfinished-unit modifier<input id="hbqrs-unfinished-modifier" type="number" min="0" step="0.1" value="1"></label><label for="hbqrs-unfinished-units">Units carrying that modifier<select id="hbqrs-unfinished-units" multiple size="4" aria-describedby="hbqrs-unfinished-help"></select></label><label for="hbqrs-prologue-epilogue-modifier">Shared prologue/epilogue modifier<input id="hbqrs-prologue-epilogue-modifier" type="number" min="0" step="0.1" value="1"></label></div><p id="hbqrs-unfinished-help" class="hbqrs-muted">Ordinary local chapters stay equal-weight. Select only units that are genuinely unfinished, then apply one shared modifier. The prologue/epilogue modifier applies only to deterministically recognized headings. Neither control enables arbitrary per-chapter tuning.</p>
<div class="hbqrs-preview" aria-live="polite"><h3>Non-canonical preview</h3><p id="hbqrs-preview-value">Not calculated</p><p id="hbqrs-preview-components"></p><p id="hbqrs-preview-weights"></p><p id="hbqrs-preview-status" class="hbqrs-muted"></p></div><div class="hbqrs-editor-actions"><button id="hbqrs-download-profile" type="button">Download strict profile JSON</button></div>
<p class="hbqrs-muted">Formula: reduce selected local intervals by the chosen local reducer, then take the requested global/local weighted mean. Unit weights are normalized inside the local component. Zero-weight units are excluded; weakest-unit selection breaks lowest-score ties by source order. Tail trim removes the earliest lowest and latest highest observed local results, then requires at least three eligible units.</p></section>
<section class="hbqrs-screen-only" aria-labelledby="hbqrs-embed-title"><h2 id="hbqrs-embed-title">Embeddable scorecard</h2><p>Choose a fixed layout, then copy the complete self-contained fragment. No remote asset loads when the card renders; its repository and support links open only when selected.</p><label for="hbqrs-card-layout">Card layout<select id="hbqrs-card-layout"><option value="summary">Summary: scores, domains, and local trajectory</option><option value="compact">Compact: scores, control, and coverage</option><option value="minimal">Minimal: scores and disclosed weights</option></select></label><label for="hbqrs-embed-code">Embed code<textarea id="hbqrs-embed-code" readonly rows="10"></textarea></label><div class="hbqrs-editor-actions"><button id="hbqrs-select-embed" type="button">Select embed code for copying</button></div></section>
</main><script id="hbqrs-report-data" type="application/json">__DATA__</script><script id="hbqrs-embed-data" type="application/json">__EMBEDS__</script><script>__SCRIPT__</script></body></html>"""
    card_options = dict(_legacy_pre_scope_note=_legacy_pre_scope_note,
                        _legacy_pre_sample_note=_legacy_pre_sample_note or _legacy_editor)
    embeds = {layout: render_html_scorecard(report, layout=layout, **card_options) for layout in CARD_LAYOUTS}
    replacements = {
        "__TITLE__": _text(title),
        "__CSS__": _document_css(),
        "__PREMISE__": _text(orientation["premise"]),
        "__SCOPE__": _text(orientation["evaluated_scope"]),
        "__SCORECARD__": _scorecard_markup(report, **card_options),
        "__DOMAIN_ROWS__": _domain_rows(report["global_result"]),
        "__LOCAL_ROWS__": _table_rows(report["local_results"]),
        "__FINDINGS__": _finding_markup(report["findings"]),
        "__WARNINGS__": _warning_markup(report["warnings"]),
        "__DATA__": _safe_json(report),
        "__EMBEDS__": _safe_json(embeds),
        "__SCRIPT__": _editor_script(legacy=_legacy_editor or _legacy_pre_scope_note),
    }
    if _legacy_editor or _legacy_pre_scope_note:
        # Only for exact verification of existing exports, never new writes.
        for marker, replacement in replacements.items():
            document = document.replace(marker, replacement)
        return document
    return re.sub(r"__[A-Z_]+__", lambda match: replacements[match[0]], document)


def write_workflow_html_exports(report: Mapping[str, Any], output_dir: Path) -> None:
    """Create missing automatic exports without changing verified saved renders."""
    current = {
        "report.html": render_html_report(report),
        "scorecard.html": render_html_scorecard(report),
    }
    legacy = {}
    if _legacy_pre_scope_compatible(report):
        legacy = {
            "report.html": render_html_report(report, _legacy_pre_scope_note=True),
            "scorecard.html": render_html_scorecard(report, _legacy_pre_scope_note=True),
        }
    missing = []
    for name, content in current.items():
        path = output_dir / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            missing.append((path, content))
            continue
        if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise HBQError(f"Persisted workflow artifact is not a regular file: {path}")
        candidates = [content]
        if report["local_results"] and report["route"]["local_coverage_mode"] == "sampled":
            renderer = render_html_report if name == "report.html" else render_html_scorecard
            candidates.append(renderer(report, _legacy_pre_sample_note=True))
        if name == "report.html":
            candidates.append(render_html_report(report, _legacy_editor=True))
        if name in legacy:
            candidates.append(legacy[name])
        allowed = {
            encoded
            for candidate in candidates
            for encoded in (candidate.encode("utf-8"), candidate.replace("\n", "\r\n").encode("utf-8"))
        }
        if path.read_bytes() not in allowed:
            raise HBQError(f"Persisted workflow artifact changed: {path}")
    for path, content in missing:
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content)
