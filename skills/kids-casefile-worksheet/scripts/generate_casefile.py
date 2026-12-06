#!/usr/bin/env python3
"""Generator for 2-page Kids STEM/AI Case File PDFs + 1-page Parent Answer Key PDF.

Usage:
    python3 generate_casefile.py --config examples/case01_science_oceans.json --output out/Case01.pdf
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

SHARED_DIR = Path(__file__).resolve().parents[3] / "shared"
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

from design_tokens import (  # noqa: E402
    GRADE_PRESETS,
    SUBJECT_ACCENTS,
    UI_ICONS_SVG,
    base_print_css,
    get_badge_svg,
    lines_html,
    normalize_theme,
    render_html_to_pdf,
)
from readability import GRADE_STYLE_MAP, check_readability  # noqa: E402


DEFAULT_LINE_COUNTS = {
    "primary": {"predict": 1, "investigate": 2, "verify": 0, "fool_me": 0},
    "standard": {"predict": 3, "investigate": 4, "verify": 1, "fool_me": 1},
    "upper": {"predict": 3, "investigate": 5, "verify": 1, "fool_me": 1},
}

_HINT_PREFIX_RE = re.compile(r"^(Hint\s*\d+(?:\s*\([^)]*\))?:)")


def _ensure_sentence(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        return ""
    if cleaned.endswith(":"):
        cleaned = cleaned[:-1].rstrip() + "."
    elif cleaned[-1] not in ".!?":
        cleaned = cleaned + "."
    return cleaned


def _extract_ai_character(cfg: dict) -> str:
    explicit = (cfg.get("ai_character") or "").strip()
    if explicit:
        return explicit
    series = (cfg.get("series_characters") or "").strip()
    if "&" in series:
        candidate = series.split("&", 1)[1].strip()
        if candidate:
            return candidate
    return "Bot-3PO"


def _format_hint_html(hint_text: str) -> str:
    escaped = escape(hint_text.strip())
    return _HINT_PREFIX_RE.sub(r"<strong>\1</strong>", escaped, count=1)


def compute_readability_report(cfg: dict) -> dict:
    """Compute Flesch-Kincaid readability across all student-facing text blocks."""
    ai_lines = cfg.get("ai_report_lines") or cfg.get("ai_output_paragraphs") or []
    hints = cfg.get("hints") or []
    parts = [
        cfg.get("title", ""),
        cfg.get("mission_brief") or cfg.get("warmup_concept", ""),
        cfg.get("predict_prompt") or cfg.get("predict_first_prompt", ""),
        cfg.get("ai_prompt_shown", ""),
        *ai_lines,
        cfg.get("investigate_prompt") or cfg.get("investigation_prompt", ""),
        cfg.get("verify_prompt", ""),
        cfg.get("fool_me_next_prompt", ""),
        cfg.get("parent_defense_prompt", ""),
        *hints,
    ]
    combined = " ".join(_ensure_sentence(str(p)) for p in parts if p and str(p).strip())
    return check_readability(combined, cfg.get("age_band", "9-11"))


def _build_predict_input_html(
    cfg: dict,
    age_band: str,
    subject: str,
    predict_lines: int,
    midline: bool,
) -> str:
    style_override = (cfg.get("predict_input_style") or "").strip().lower()
    predict_choices = cfg.get("predict_choices") or []

    if age_band == "6-8":
        if predict_choices and style_override != "sketch":
            pills = "".join(
                f'<span class="choice-pill"><span class="checkbox-box"></span>{escape(str(choice))}</span>'
                for choice in predict_choices
            )
            return (
                f'<div class="choice-pill-row">{pills}</div>'
                f'{lines_html(max(1, predict_lines), midline)}'
            )
        return (
            '<div class="sketch-box">'
            '<div class="box-micro-label">Sketch or Map Your Guess Here</div>'
            "</div>"
            f'<div style="margin-top:4px;">{lines_html(max(1, predict_lines), midline)}</div>'
        )

    use_split = (
        style_override == "split_scratchpad"
        or (style_override != "lines" and subject in ("math", "science", "systems"))
    )
    if use_split:
        body = (
            '<div class="predict-split">'
            "<div>"
            '<div class="box-micro-label">My Answer &amp; Steps:</div>'
            f"{lines_html(predict_lines, midline)}"
            "</div>"
            '<div class="dot-grid-box">'
            '<div class="box-micro-label">Sketch / Work It Out Here</div>'
            "</div>"
            "</div>"
        )
    else:
        body = lines_html(predict_lines, midline)

    if age_band == "12-14":
        cells = "".join(f'<span class="conf-cell">{n}</span>' for n in range(1, 11))
        body += (
            '<div class="confidence-bar">'
            "<span>Confidence before checking AI:</span>"
            f'<span class="conf-cells">{cells}</span>'
            '<span class="conf-scale">1=Guess &middot; 10=Proven</span>'
            "</div>"
        )
    return body


def build_student_html(cfg: dict) -> str:
    age_band = cfg.get("age_band", "9-11")
    requested_style = (cfg.get("grade_style") or "").strip().lower()
    grade_style = (
        requested_style
        if requested_style in GRADE_PRESETS
        else GRADE_STYLE_MAP.get(age_band, "standard")
    )
    preset = GRADE_PRESETS[grade_style]
    midline = bool(preset["primary_midline"])
    is_primary = age_band == "6-8"
    is_upper = age_band == "12-14"

    counts = dict(DEFAULT_LINE_COUNTS[grade_style])
    counts.update(cfg.get("line_counts", {}))

    subject = (cfg.get("subject") or "mixed").strip().lower()
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    theme = normalize_theme(cfg.get("theme", "detective"))
    badge_svg = cfg.get("custom_badge_svg") or get_badge_svg(theme)
    mini_badge_svg = get_badge_svg(theme, "stamp-mini-badge")

    case_num = int(cfg.get("case_number", 1))
    case_code = f"CASE FILE #{case_num:02d}"
    title = cfg.get("title", "AI Detective Mission")
    series = cfg.get("series_characters", "Detective Vera & Bot-3PO")
    ai_char = _extract_ai_character(cfg)
    motto = cfg.get("motto", "Predict First. Trust, But Verify!")
    warmup = cfg.get("mission_brief") or cfg.get("warmup_concept", "")
    predict_prompt = (
        cfg.get("predict_prompt")
        or cfg.get("predict_first_prompt")
        or f"Write your own prediction before reading {ai_char}!"
    )
    ai_prompt = cfg.get("ai_prompt_shown", "")
    ai_lines = cfg.get("ai_report_lines") or cfg.get("ai_output_paragraphs") or []
    investigate_prompt = (
        cfg.get("investigate_prompt")
        or cfg.get("investigation_prompt")
        or f"Check every line on Page 1! Circle suspect line numbers, pick a box below, and explain each fix (or prove {ai_char} is 100% right)."
    )
    verify_prompt = cfg.get("verify_prompt", "")
    fool_prompt = cfg.get(
        "fool_me_next_prompt",
        "What clever trick could fool me next time, and how will I catch it?",
    )
    defense_prompt = cfg.get(
        "parent_defense_prompt",
        "60-Second Parent Defense: Explain one clue or fix out loud to an adult!",
    )
    stretch_challenge = cfg.get(
        "stretch_challenge",
        "Write a sharper follow-up prompt that forces the AI to show its assumptions, sample size, or edge cases.",
    )
    badge_label = cfg.get("badge_label", "Bug Hunter")
    hints = cfg.get("hints", [])

    # Step 1 headers & warmup inset
    if is_upper:
        step1_title = "HYPOTHESIS LOCK"
        step1_tag = "Commit Before Viewing AI"
        warmup_label = "Context Brief:"
        anti_peek_text = "FOLD PAPER HERE BEFORE READING AI OUTPUT"
        step2_title = "AI OUTPUT UNDER AUDIT"
        step2_tag = "Flawed — Or 100% Accurate?"
        page2_bench_label = "AUDIT WORKBENCH"
        step3_title = "AUDIT VERDICT &amp; EVIDENCE"
        step3_tag = "Cite Line # + Proof"
        verdict_opt_1 = "Flaw(s) found (cite line # &amp; fix)"
        verdict_opt_2 = "Zero-Error Wildcard (verified accurate)"
        step4_title = "VERIFICATION METHOD"
        verify_choices = [
            "Math / Logic Proof",
            "Source / Reference",
            "Counterexample / Test",
            "Peer / Adult Check",
        ]
        step5_title = "CALIBRATION RULE"
        rule_starter = "Next time, I will verify:"
        defense_tag = "Defend Your Audit"
        sig_label_1 = "Defended To:"
        sig_label_2 = "Reviewer / Coach Initials:"
        hint_font_pt = "8.0pt"
    else:
        step1_title = "STOP! MY PREDICTION FIRST"
        step1_tag = "Brain Before AI"
        warmup_label = "Warm-Up Clue:"
        anti_peek_text = "FOLD PAPER HERE (OR COVER BELOW) BEFORE READING AI OUTPUT"
        step2_title = f"{escape(ai_char.upper())}&rsquo;S REPORT &mdash; TRUE OR TRICKY?"
        step2_tag = "Could Have Bugs — Or 0 Bugs!"
        page2_bench_label = "DETECTIVE WORKBENCH"
        step3_title = "SPOT, FIX, OR VERIFY!"
        step3_tag = "Reconcile with Evidence"
        verdict_opt_1 = "I spotted AI mistake(s)! (Write line # &amp; fix)"
        verdict_opt_2 = f"Wildcard! {escape(ai_char)} got EVERYTHING right!"
        step4_title = "HOW I CHECKED THIS"
        verify_choices = [
            "My own math / logic",
            "Book / fact check",
            "Real-world test",
            "Asked an adult",
        ]
        step5_title = "MY RULE FOR NEXT TIME"
        rule_starter = "Next time, I will always double-check:"
        defense_tag = "Explain Aloud"
        sig_label_1 = "Explained To:"
        sig_label_2 = "Coach Initials:"
        hint_font_pt = "8.5pt" if is_primary else "8.2pt"

    warmup_inset_html = (
        f'<div class="warmup-inset"><strong>{warmup_label}</strong> {escape(warmup)}</div>'
        if warmup
        else ""
    )

    predict_input_html = _build_predict_input_html(
        cfg, age_band, subject, counts["predict"], midline
    )

    if is_upper:
        ai_prompt_html = (
            f'<div class="ai-prompt-pill mono-prompt">'
            f'<span class="mono-prefix">PROMPT &gt;</span> {escape(ai_prompt)}'
            f"</div>"
        )
        ai_items_html = "".join(
            f'<div class="ai-line">'
            f'<span class="line-num mono-line-num">{idx:02d}</span>'
            f'<span class="line-text">{escape(text)}</span>'
            f"</div>"
            for idx, text in enumerate(ai_lines, start=1)
        )
    else:
        ai_prompt_html = (
            f'<div class="ai-prompt-pill"><strong>Prompt Sent:</strong> {escape(ai_prompt)}</div>'
        )
        ai_items_html = "".join(
            f'<div class="ai-line">'
            f'<span class="line-num">{idx}</span>'
            f'<span class="line-text">{escape(text)}</span>'
            f"</div>"
            for idx, text in enumerate(ai_lines, start=1)
        )

    verify_grid_html = (
        '<div class="verify-grid">'
        + "".join(
            f'<div class="verify-item"><span class="checkbox-box"></span><span>{escape(lbl)}</span></div>'
            for lbl in verify_choices
        )
        + "</div>"
    )
    verify_lines_html = (
        lines_html(counts["verify"], midline, compact=True) if counts["verify"] > 0 else ""
    )
    verify_prompt_html = (
        f'<p class="prompt compact-prompt">{escape(verify_prompt)}</p>'
        if verify_prompt and is_primary
        else ""
    )

    if is_primary:
        row2_html = f"""
  <div class="card">
    <div class="card-header teal">
      <div class="card-title"><span class="step-badge teal">4</span> {step4_title}</div>
      <div class="card-tag">Check Every Way You Tested</div>
    </div>
    <div class="card-body">
      {verify_prompt_html}
      {verify_grid_html}
      {verify_lines_html}
    </div>
  </div>"""
        defense_step_num = 5
        stretch_html = ""
    else:
        row2_html = f"""
  <div class="grid-2">
    <div class="card">
      <div class="card-header teal">
        <div class="card-title"><span class="step-badge teal">4</span> {step4_title}</div>
      </div>
      <div class="card-body">
        {verify_grid_html}
        {verify_lines_html}
      </div>
    </div>
    <div class="card">
      <div class="card-header">
        <div class="card-title"><span class="step-badge">5</span> {step5_title}</div>
      </div>
      <div class="card-body">
        <p class="prompt compact-prompt">{escape(fool_prompt)}</p>
        <div class="rule-starter">{rule_starter}</div>
        {lines_html(max(1, counts["fool_me"]), midline, compact=False)}
      </div>
    </div>
  </div>"""
        defense_step_num = 6
        if is_upper:
            stretch_html = f"""
  <div class="card stretch-card">
    <div class="card-header slate">
      <div class="card-title mono-meta">STRETCH // BOSS EXTENSION</div>
      <div class="card-tag">Optional Challenge</div>
    </div>
    <div class="card-body compact-body">
      <p class="prompt compact-prompt">{escape(stretch_challenge)}</p>
      {lines_html(2, False, compact=True)}
    </div>
  </div>"""
        else:
            stretch_html = ""

    hint_items_html = "".join(
        f'<div class="hint-item">{_format_hint_html(h)}</div>' for h in hints[:3]
    )

    stars_html = UI_ICONS_SVG["star_outline"] * 3

    extra_css = f"""
  .eyebrow {{
    font-size: 7.6pt;
    font-weight: 800;
    letter-spacing: 0.85px;
    text-transform: uppercase;
    color: {accent["primary"]};
    margin: 0 0 2px 0;
  }}
  .motto-strip {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #fffbeb;
    border: 1.4px dashed #b45309;
    border-radius: var(--card-radius);
    padding: 4px 11px;
    margin-bottom: 7px;
    font-size: 8.1pt;
  }}
  .motto-quote {{
    font-weight: 800;
    color: #78350f;
  }}
  .loop-pills {{
    display: flex;
    align-items: center;
    gap: 5px;
  }}
  .pill {{
    background: #fef3c7;
    border: 1px solid #d97706;
    color: #78350f;
    border-radius: var(--pill-radius);
    padding: 1px 7px;
    font-weight: 700;
    font-size: 7.4pt;
    white-space: nowrap;
  }}
  .arrow {{ color: #b45309; font-weight: 800; }}
  .predict-body {{
    background: #fffdf5;
  }}
  .warmup-inset {{
    background: #f8fafc;
    border: 1.2px solid #cbd5e1;
    border-left: 3.5px solid {accent["primary"]};
    border-radius: 6px;
    padding: 4px 9px;
    margin-bottom: 6px;
    font-size: 8.5pt;
    line-height: 1.36;
    color: #1e293b;
  }}
  .predict-split {{
    display: grid;
    grid-template-columns: 56fr 44fr;
    gap: 10px;
    align-items: stretch;
  }}
  .predict-split .dot-grid-box {{
    min-height: {"84px" if is_upper else "98px"};
  }}
  .dot-grid-box .box-micro-label {{
    background: rgba(255, 255, 255, 0.88);
    display: inline-block;
    padding: 0 4px;
    border-radius: 3px;
  }}
  .conf-scale {{
    font-size: 7.5pt;
    color: #475569;
    white-space: nowrap;
  }}
  .ai-prompt-pill {{
    background: #f1f5f9;
    border-left: 3px solid {accent["primary"]};
    padding: 4px 8px;
    font-size: 8.3pt;
    color: #1e293b;
    margin-bottom: 6px;
    border-radius: 0 6px 6px 0;
  }}
  .ai-prompt-pill.mono-prompt {{
    font-family: "DejaVu Sans Mono", "Liberation Mono", Consolas, monospace;
    font-size: 8pt;
    background: #f8fafc;
    border: 1.2px solid #94a3b8;
    border-left: 4px solid #0f172a;
    border-radius: 4px;
  }}
  .mono-prefix {{
    font-weight: 800;
    color: #0f172a;
  }}
  .ai-terminal {{
    background: #f8fafc;
    border: 1.3px solid #94a3b8;
    border-radius: var(--card-radius);
    padding: 5px 9px;
  }}
  .ai-line {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 4px 0;
    border-bottom: 1px dashed #cbd5e1;
    font-size: {preset["font_size"]};
    line-height: {preset["line_height"]};
  }}
  .ai-line:last-child {{ border-bottom: none; }}
  .line-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 21px;
    height: 20px;
    border-radius: 5px;
    background: #e2e8f0;
    border: 1px solid #94a3b8;
    color: #0f172a;
    font-weight: 800;
    font-size: 8pt;
    margin-top: 1px;
    flex-shrink: 0;
  }}
  .mono-line-num {{
    font-family: "DejaVu Sans Mono", "Liberation Mono", Consolas, monospace;
    border-radius: 3px;
    min-width: 24px;
    background: #0f172a;
    color: #ffffff;
    border-color: #0f172a;
  }}
  .line-text {{ flex: 1; }}
  .mini-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 2px solid {accent["primary"]};
    padding-bottom: 5px;
    margin-bottom: 7px;
  }}
  .mini-header-title {{
    font-size: 11pt;
    font-weight: 800;
    color: {accent["dark"]};
  }}
  .mini-header-page {{
    font-size: 8.2pt;
    font-weight: 700;
    color: {accent["primary"]};
    background: {accent["bg"]};
    padding: 2px 9px;
    border-radius: var(--pill-radius);
    border: 1px solid {accent["border"]};
    white-space: nowrap;
    flex-shrink: 0;
    margin-left: 10px;
  }}
  .verdict-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin: 2px 0 6px 0;
    font-size: 8.7pt;
    font-weight: 700;
    color: #0f172a;
  }}
  .verdict-opt {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
    margin-bottom: 8px;
  }}
  .grid-2 > .card {{
    margin-bottom: 0;
    display: flex;
    flex-direction: column;
  }}
  .grid-2 > .card > .card-body {{
    flex: 1;
  }}
  .verify-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px 10px;
    margin: 2px 0 4px 0;
  }}
  .verify-item {{
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 8.5pt;
    font-weight: 700;
    color: #1e293b;
  }}
  .compact-prompt {{
    margin-bottom: 4px;
    font-size: 8.4pt;
  }}
  .rule-starter {{
    font-size: 8.3pt;
    font-weight: 800;
    color: {accent["dark"]};
    margin: 3px 0 1px 0;
  }}
  .stretch-card {{
    border: 1.6px dashed #334155;
    background: #f8fafc;
  }}
  .compact-body {{
    padding: 5px 11px 7px 11px;
  }}
  .two-col {{
    display: flex;
    gap: 9px;
    align-items: stretch;
    margin-bottom: 7px;
  }}
  .two-col > .col-wide {{ flex: 1.65; display: flex; flex-direction: column; }}
  .two-col > .col-narrow {{ flex: 0.9; display: flex; flex-direction: column; }}
  .two-col .card {{ flex: 1; margin-bottom: 0; display: flex; flex-direction: column; }}
  .two-col .card-body {{ flex: 1; }}
  .sig-row {{
    gap: 10px;
    font-size: 8.2pt;
  }}
  .sig-field:last-child {{
    flex: 1.28;
  }}
  .sig-label {{
    white-space: nowrap;
  }}
  .badge-stamp {{
    border: 2px dashed {accent["primary"]};
    border-radius: var(--card-radius);
    background: {accent["bg"]};
    padding: 6px 8px;
    text-align: center;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 3px;
  }}
  .badge-stamp-top {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .stamp-mini-badge {{
    width: 26px;
    height: 26px;
    flex-shrink: 0;
  }}
  .badge-stamp-title {{
    font-size: 7.2pt;
    font-weight: 800;
    text-transform: uppercase;
    color: {accent["primary"]};
    letter-spacing: 0.45px;
  }}
  .badge-stamp-rank {{
    font-size: 10pt;
    font-weight: 800;
    color: {accent["dark"]};
    line-height: 1.15;
  }}
  .stars-row {{
    display: flex;
    gap: 5px;
    justify-content: center;
    margin-top: 1px;
  }}
  .stars-row .star-icon {{
    width: 17px;
    height: 17px;
  }}
  .hints-box {{
    margin-top: 5px;
    border: 1.4px dashed #475569;
    border-radius: var(--card-radius);
    background: #f8fafc;
    padding: 6px 10px;
  }}
  .hints-flipped {{
    transform: rotate(180deg);
    font-size: {hint_font_pt};
    color: #1e293b;
    line-height: 1.38;
  }}
  .hints-title {{
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 3px;
    font-size: {hint_font_pt};
  }}
  .hint-item {{
    border-bottom: 1px dotted #cbd5e1;
    padding: 2px 0;
  }}
  .hint-item:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>{escape(case_code)}: {escape(title)}</title>
<style>
{base_print_css(grade_style, accent)}
{extra_css}
</style>
</head>
<body>

<!-- PAGE 1 -->
<div class="page">
  <div class="header">
    <div class="header-left">
      {badge_svg}
      <div>
        <div class="eyebrow">{escape(case_code)} &bull; {escape(subject.upper())} &bull; <span class="nowrap">Ages {escape(age_band)}</span></div>
        <h1 class="title">{escape(title)}</h1>
        <p class="subtitle">{escape(series)}</p>
      </div>
    </div>
    <div class="header-meta">
      <div><strong>Detective:</strong> <span class="meta-blank"></span></div>
      <div><strong>Date:</strong> <span class="meta-blank short"></span></div>
    </div>
  </div>

  <div class="motto-strip">
    <span class="motto-quote">Motto: &ldquo;{escape(motto)}&rdquo;</span>
    <div class="loop-pills">
      <span class="pill">1. Predict</span><span class="arrow">&rarr;</span>
      <span class="pill">2. Reveal</span><span class="arrow">&rarr;</span>
      <span class="pill">3. Reconcile</span>
    </div>
  </div>

  <div class="card predict-card">
    <div class="card-header amber">
      <div class="card-title"><span class="step-badge amber">1</span> {UI_ICONS_SVG["stop_octagon"]} {step1_title}</div>
      <div class="card-tag">{escape(step1_tag)}</div>
    </div>
    <div class="card-body predict-body">
      {warmup_inset_html}
      <p class="prompt">{escape(predict_prompt)}</p>
      {predict_input_html}
    </div>
  </div>

  <div class="anti-peek-divider">{UI_ICONS_SVG["fold_scissors"]} {anti_peek_text}</div>

  <div class="card ai-card">
    <div class="card-header ai-header">
      <div class="card-title"><span class="step-badge dark">2</span> {UI_ICONS_SVG["robot_mini"]} {step2_title}</div>
      <div class="card-tag">{escape(step2_tag)}</div>
    </div>
    <div class="card-body">
      {ai_prompt_html}
      <div class="ai-terminal">
        {ai_items_html}
      </div>
    </div>
  </div>

  <div class="footer">Page 1 of 2 &bull; {escape(case_code)} &bull; {escape(series)}</div>
</div>

<!-- PAGE 2 -->
<div class="page">
  <div class="mini-header">
    <div class="mini-header-title">{escape(case_code)}: {escape(title)} &mdash; {page2_bench_label}</div>
    <div class="mini-header-page">Page 2 of 2</div>
  </div>

  <div class="card">
    <div class="card-header coral">
      <div class="card-title"><span class="step-badge coral">3</span> {step3_title}</div>
      <div class="card-tag">{escape(step3_tag)}</div>
    </div>
    <div class="card-body">
      <p class="prompt">{escape(investigate_prompt)}</p>
      <div class="verdict-row">
        <span class="verdict-opt"><span class="checkbox-box"></span>{verdict_opt_1}</span>
        <span class="verdict-opt"><span class="checkbox-box"></span>{verdict_opt_2}</span>
      </div>
      {lines_html(counts["investigate"], midline, compact=False)}
    </div>
  </div>

  {row2_html}
  {stretch_html}

  <div class="two-col">
    <div class="col-wide">
      <div class="card">
        <div class="card-header green">
          <div class="card-title"><span class="step-badge green">{defense_step_num}</span> 60-SECOND PARENT DEFENSE</div>
          <div class="card-tag">{escape(defense_tag)}</div>
        </div>
        <div class="card-body">
          <p class="prompt compact-prompt">{escape(defense_prompt)}</p>
          <div class="sig-row">
            <div class="sig-field"><strong class="sig-label">{sig_label_1}</strong><span class="sig-line"></span></div>
            <div class="sig-field"><strong class="sig-label">{sig_label_2}</strong><span class="sig-line"></span></div>
          </div>
        </div>
      </div>
    </div>
    <div class="col-narrow">
      <div class="badge-stamp">
        <div class="badge-stamp-top">
          {mini_badge_svg}
          <div style="text-align:left;">
            <div class="badge-stamp-title">Badge Progress</div>
            <div class="badge-stamp-rank">{escape(badge_label)}</div>
          </div>
        </div>
        <div class="stars-row">{stars_html}</div>
        <div style="font-size:7.1pt;color:#475569;">Color stars when complete!</div>
      </div>
    </div>
  </div>

  <div class="hints-box">
    <div class="hints-flipped">
      <div class="hints-title">FLIP PAPER TO PEEK! &mdash; 3-TIER DETECTIVE HINT LADDER (Try Your Own Brain First!)</div>
      {hint_items_html}
    </div>
  </div>

  <div class="footer">Page 2 of 2 &bull; {escape(case_code)} &bull; {escape(motto)}</div>
</div>

</body>
</html>
"""


def build_parent_key_html(cfg: dict, readability_report: dict) -> str:
    subject = (cfg.get("subject") or "mixed").strip().lower()
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    theme = normalize_theme(cfg.get("theme", "detective"))
    badge_svg = cfg.get("custom_badge_svg") or get_badge_svg(theme)
    case_num = int(cfg.get("case_number", 1))
    case_code = f"CASE FILE #{case_num:02d}"
    title = cfg.get("title", "AI Detective Mission")
    age_band = cfg.get("age_band", "9-11")
    ai_char = _extract_ai_character(cfg)
    objective = cfg.get("learning_objective", "")
    standards = cfg.get("standards") or []

    key = cfg.get("answer_key", {})
    is_wildcard = bool(cfg.get("zero_error_wildcard") or key.get("is_zero_error"))
    flaws = key.get("planted_flaws", [])
    verification_notes = key.get("verification_notes", [])
    discussions = list(key.get("discussion_questions", []))
    if age_band == "6-8":
        fool_q = (cfg.get("fool_me_next_prompt") or "").strip()
        if fool_q and fool_q not in discussions:
            discussions.append(f"Rule for Next Time: {fool_q}")
    bonus = key.get("screen_to_world_bonus", "")

    raw_tip = cfg.get("parent_coaching_tip") or key.get("parent_coaching_tip")
    if isinstance(raw_tip, list):
        coach_bullets = [str(x).strip() for x in raw_tip if str(x).strip()][:2]
    elif isinstance(raw_tip, str) and raw_tip.strip():
        coach_bullets = [raw_tip.strip()]
    else:
        coach_bullets = [
            f"Have your child fold Page 1 and lock in Step 1 before revealing {ai_char}'s report.",
            "Ask 'How could we prove that line?' instead of confirming right away.",
        ]

    standards_pills_html = "".join(
        f'<span class="std-pill">{escape(str(s))}</span>' for s in standards
    )
    goal_strip_html = ""
    if objective or standards_pills_html:
        goal_strip_html = (
            '<div class="goal-strip">'
            f'<div class="goal-text"><strong>Mission Goal:</strong> {escape(objective)}</div>'
            + (f'<div class="std-row">{standards_pills_html}</div>' if standards_pills_html else "")
            + "</div>"
        )

    if is_wildcard:
        status_banner = (
            '<div class="banner wildcard">'
            f'{UI_ICONS_SVG["shield_check"]}'
            '<div><strong>ZERO-ERROR WILDCARD (CALIBRATION CHECK):</strong> '
            f"Every line in {escape(ai_char)}&rsquo;s report is <strong>100% accurate</strong>! "
            "Praise genuine checking&mdash;knowing when AI is right is just as important as catching bugs.</div>"
            "</div>"
        )
    else:
        subtlety = escape(str(cfg.get("difficulty", {}).get("subtlety", "plausible")))
        status_banner = (
            '<div class="banner flaw">'
            f'{UI_ICONS_SVG["magnifier"]}'
            f"<div><strong>PLANTED-FLAW MISSION:</strong> "
            f"{escape(ai_char)} planted <strong>{len(flaws)} subtle error(s)</strong> "
            f"(subtlety: <em>{subtlety}</em>).</div>"
            "</div>"
        )

    coach_prep_html = (
        '<div class="coach-prep">'
        '<div class="coach-prep-title">60-SECOND COACH PREP</div>'
        '<ul class="clean-list tight-list">'
        + "".join(f"<li>{escape(b)}</li>" for b in coach_bullets)
        + "</ul>"
        "</div>"
    )

    if is_wildcard:
        notes_html = "".join(f"<li>{escape(n)}</li>" for n in verification_notes)
        main_section = f"""
        <div class="card">
          <div class="card-header green">
            <div class="card-title">LINE-BY-LINE VERIFICATION CHECKLIST</div>
            <div class="card-tag">All True!</div>
          </div>
          <div class="card-body compact-key-body">
            <ul class="clean-list">{notes_html}</ul>
          </div>
        </div>"""
    else:
        rows = "".join(
            f"<tr>"
            f"<td><strong>{escape(f.get('location', ''))}</strong><br><span class='flaw-pill'>{escape(f.get('flaw_type', ''))}</span></td>"
            f"<td>{escape(f.get('what_ai_said', ''))}</td>"
            f"<td><strong>{escape(f.get('correction', ''))}</strong></td>"
            f"<td>{escape(f.get('why_it_fools_kids', ''))}</td>"
            f"</tr>"
            for f in flaws
        )
        main_section = f"""
        <div class="card">
          <div class="card-header coral">
            <div class="card-title">PLANTED AI FLAWS &amp; CORRECTIONS</div>
            <div class="card-tag">Coach Reference</div>
          </div>
          <div class="card-body" style="padding:0;">
            <table class="flaw-table">
              <thead>
                <tr>
                  <th style="width:16%;">Location &amp; Type</th>
                  <th style="width:24%;">What {escape(ai_char)} Said</th>
                  <th style="width:32%;">Real Fact / Fix</th>
                  <th style="width:28%;">Why It Fools Kids</th>
                </tr>
              </thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </div>"""

    disc_html = "".join(f"<li>{escape(q)}</li>" for q in discussions)
    fk_badge = (
        f"FK {readability_report['fk_grade']} "
        f"({readability_report['target_range'][0]}–{readability_report['target_range'][1]} · "
        f"{'PASS' if readability_report['passed'] else readability_report['status'].upper()})"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Parent Answer Key — {escape(case_code)}</title>
<style>
{base_print_css("standard", accent)}
  .header {{
    padding: 8px 13px;
    margin-bottom: 7px;
  }}
  .title-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }}
  .key-tag {{
    display: inline-block;
    background: #0f172a;
    color: #ffffff;
    font-size: 7.4pt;
    font-weight: 800;
    letter-spacing: 0.6px;
    padding: 2px 7px;
    border-radius: 4px;
    text-transform: uppercase;
    white-space: nowrap;
  }}
  .goal-strip {{
    background: #f8fafc;
    border: 1.3px solid #cbd5e1;
    border-left: 4px solid {accent["primary"]};
    border-radius: 8px;
    padding: 5px 10px;
    margin-bottom: 7px;
    font-size: 8.4pt;
    line-height: 1.35;
  }}
  .std-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 4px;
  }}
  .std-pill {{
    display: inline-block;
    background: #ffffff;
    border: 1.1px solid {accent["primary"]};
    color: {accent["dark"]};
    border-radius: 999px;
    padding: 1px 7px;
    font-size: 7.2pt;
    font-weight: 700;
    white-space: nowrap;
  }}
  .banner {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    border-radius: 8px;
    padding: 7px 11px;
    margin-bottom: 7px;
    font-size: 8.7pt;
    line-height: 1.36;
  }}
  .banner .ui-icon {{
    width: 18px;
    height: 18px;
    margin-top: 1px;
  }}
  .banner.wildcard {{
    background: #dcfce7;
    border: 1.8px solid #15803d;
    border-left: 5px solid #15803d;
    color: #14532d;
  }}
  .banner.flaw {{
    background: #fef3c7;
    border: 1.8px dashed #b45309;
    border-left: 5px solid #b45309;
    color: #78350f;
  }}
  .coach-prep {{
    background: #f8fafc;
    border: 1.3px solid #475569;
    border-radius: 8px;
    padding: 6px 10px;
    margin-bottom: 7px;
  }}
  .coach-prep-title {{
    font-size: 7.6pt;
    font-weight: 800;
    letter-spacing: 0.45px;
    color: #0f172a;
    margin-bottom: 3px;
  }}
  .compact-key-body {{
    padding: 6px 11px 7px 11px;
  }}
  .flaw-table {{ width: 100%; border-collapse: collapse; font-size: 8.3pt; line-height: 1.34; }}
  .flaw-table th {{
    background: #f8fafc;
    text-align: left;
    padding: 5px 7px;
    border-bottom: 1.4px solid #cbd5e1;
    color: #334155;
  }}
  .flaw-table td {{
    padding: 6px 7px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
  }}
  .flaw-pill {{
    display: inline-block;
    margin-top: 3px;
    font-size: 7pt;
    background: #ede9fe;
    color: #4c1d95;
    padding: 1px 6px;
    border-radius: 999px;
    font-weight: 700;
  }}
  .clean-list {{ margin: 1px 0 1px 17px; padding: 0; font-size: 8.5pt; line-height: 1.36; }}
  .clean-list li {{ margin-bottom: 3.5px; }}
  .clean-list li:last-child {{ margin-bottom: 0; }}
  .tight-list li {{ margin-bottom: 2px; font-size: 8.3pt; }}
  .card {{ margin-bottom: 7px; }}
  .meta-pill {{
    display: inline-block;
    white-space: nowrap;
    flex-shrink: 0;
    background: #ffffff;
    border: 1.4px solid {accent["border"]};
    border-radius: 999px;
    padding: 3px 9px;
    font-size: 7.6pt;
    font-weight: 700;
    color: {accent["dark"]};
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {badge_svg}
      <div>
        <div class="title-row">
          <h1 class="title">PARENT / COACH KEY</h1>
          <span class="key-tag">ANSWER KEY</span>
        </div>
        <p class="subtitle">{escape(case_code)}: {escape(title)} &bull; {escape(subject.title())} &bull; <span class="nowrap">Ages {escape(age_band)}</span></p>
      </div>
    </div>
    <div><span class="meta-pill">{escape(fk_badge)}</span></div>
  </div>

  {goal_strip_html}
  {status_banner}
  {coach_prep_html}
  {main_section}

  <div class="card">
    <div class="card-header teal">
      <div class="card-title">DINNER-TABLE DISCUSSION QUESTIONS</div>
      <div class="card-tag">Build Metacognition</div>
    </div>
    <div class="card-body compact-key-body">
      <ul class="clean-list">{disc_html}</ul>
    </div>
  </div>

  <div class="card">
    <div class="card-header green">
      <div class="card-title">5-MINUTE SCREEN-TO-WORLD BONUS</div>
      <div class="card-tag">Real-World Test</div>
    </div>
    <div class="card-body compact-key-body">
      <p style="margin:0;font-size:8.6pt;line-height:1.38;">{escape(bonus)}</p>
    </div>
  </div>

  <div class="footer">Parent / Coach Key (Keep Separate From Kid Sheet) &bull; {escape(case_code)} &bull; Kids AI Skill Suite</div>
</div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Kids STEM/AI Case File PDF + Parent Key PDF.")
    parser.add_argument("--config", required=True, help="Path to Case File JSON config.")
    parser.add_argument("--output", help="Output path for the 2-page student PDF.")
    parser.add_argument("--key-output", help="Optional output path for the 1-page parent key PDF.")
    parser.add_argument("--strict-readability", action="store_true", help="Exit 1 if outside Flesch-Kincaid age band.")
    parser.add_argument("--check-only", action="store_true", help="Validate config and print readability report only.")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    report = compute_readability_report(cfg)
    print(json.dumps({"readability": report}, indent=2))

    if args.strict_readability and not report["passed"]:
        print(
            f"ERROR: Readability FK grade {report['fk_grade']} is outside target range "
            f"{report['target_range']} for age band {report['age_band']}.",
            file=sys.stderr,
        )
        return 1

    if args.check_only:
        return 0

    if not args.output:
        parser.error("--output is required unless --check-only is set.")

    out_path = os.path.abspath(args.output)
    if args.key_output:
        key_path = os.path.abspath(args.key_output)
    else:
        stem, ext = os.path.splitext(out_path)
        key_path = f"{stem}_ParentKey{ext or '.pdf'}"

    render_html_to_pdf(build_student_html(cfg), out_path)
    render_html_to_pdf(build_parent_key_html(cfg, report), key_path)
    print(f"Generated student worksheet: {out_path}")
    print(f"Generated parent answer key: {key_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
