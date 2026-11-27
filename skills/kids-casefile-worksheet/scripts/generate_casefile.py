#!/usr/bin/env python3
"""Generator for 2-page Kids STEM/AI Case File PDFs + 1-page Parent Answer Key PDF.

Usage:
    python3 generate_casefile.py --config examples/case01_science_oceans.json --output out/Case01.pdf
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape

SHARED_DIR = Path(__file__).resolve().parents[3] / "shared"
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

from design_tokens import (  # noqa: E402
    BADGE_SVGS,
    GRADE_PRESETS,
    SUBJECT_ACCENTS,
    base_print_css,
    lines_html,
    render_html_to_pdf,
)
from readability import GRADE_STYLE_MAP, check_readability  # noqa: E402


DEFAULT_LINE_COUNTS = {
    "primary": {"predict": 2, "investigate": 4, "verify": 2, "fool_me": 2},
    "standard": {"predict": 3, "investigate": 5, "verify": 3, "fool_me": 3},
    "upper": {"predict": 3, "investigate": 6, "verify": 3, "fool_me": 3},
}


def compute_readability_report(cfg: dict) -> dict:
    parts = [
        cfg.get("warmup_concept", ""),
        cfg.get("predict_first_prompt", ""),
        *cfg.get("ai_output_paragraphs", []),
        cfg.get("investigation_prompt", ""),
    ]
    combined = " ".join(p.strip() for p in parts if p and p.strip())
    return check_readability(combined, cfg.get("age_band", "9-11"))


def build_student_html(cfg: dict) -> str:
    age_band = cfg.get("age_band", "9-11")
    grade_style = GRADE_STYLE_MAP.get(age_band, "standard")
    preset = GRADE_PRESETS[grade_style]
    midline = bool(preset["primary_midline"])

    counts = dict(DEFAULT_LINE_COUNTS[grade_style])
    counts.update(cfg.get("line_counts", {}))

    subject = cfg.get("subject", "mixed").lower()
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    theme = cfg.get("theme", "detective")
    badge_svg = cfg.get("custom_badge_svg") or BADGE_SVGS.get(theme, BADGE_SVGS["detective"])

    case_num = int(cfg.get("case_number", 1))
    case_code = f"CASE FILE #{case_num:02d}"
    title = cfg.get("title", "AI Detective Mission")
    series = cfg.get("series_characters", "Detective Vera & Bot-3PO")
    motto = cfg.get("motto", "Predict First. Trust, But Verify!")
    objective = cfg.get("learning_objective", "")
    warmup = cfg.get("warmup_concept", "")
    predict_prompt = cfg.get("predict_first_prompt", "Write your own prediction before reading Bot-3PO!")
    ai_prompt = cfg.get("ai_prompt_shown", "")
    ai_title = cfg.get("ai_output_title", "Bot-3PO's Report")
    ai_lines = cfg.get("ai_output_paragraphs", [])
    investigate_prompt = cfg.get(
        "investigation_prompt",
        "Circle suspect line numbers, check a box below, and explain each fix (or prove why Bot-3PO is 100% right).",
    )
    verify_prompt = cfg.get(
        "verify_prompt",
        "How I Checked This (book, math check, real test, or trusted adult):",
    )
    fool_prompt = cfg.get(
        "fool_me_next_prompt",
        "What clever trick could fool me next time, and how will I catch it?",
    )
    defense_prompt = cfg.get(
        "parent_defense_prompt",
        "60-Second Parent Defense: Explain one clue or fix out loud to an adult!",
    )
    badge_label = cfg.get("badge_label", "Bug Hunter")
    hints = cfg.get("hints", [])

    ai_items_html = "".join(
        f'<div class="ai-line"><span class="line-num">{idx}</span>'
        f'<span class="line-text">{escape(text)}</span></div>'
        for idx, text in enumerate(ai_lines, start=1)
    )

    hint_items_html = "".join(
        f'<div class="hint-item">{escape(h)}</div>' for h in hints[:3]
    )

    star_svg = (
        '<svg width="15" height="15" viewBox="0 0 24 24">'
        '<polygon points="12,2 15,9 22,9.5 16.5,14 18.2,21 12,17.2 5.8,21 7.5,14 2,9.5 9,9" '
        'fill="none" stroke="#d97706" stroke-width="2"/></svg>'
    )

    extra_css = f"""
  .eyebrow {{
    font-size: 7.6pt;
    font-weight: 800;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: {accent["primary"]};
    margin: 0 0 2px 0;
  }}
  .motto-strip {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #fffbeb;
    border: 1.4px dashed #d97706;
    border-radius: 9px;
    padding: 5px 11px;
    margin-bottom: 8px;
    font-size: 8.2pt;
  }}
  .motto-quote {{
    font-weight: 800;
    color: #92400e;
  }}
  .loop-pills {{
    display: flex;
    align-items: center;
    gap: 5px;
  }}
  .pill {{
    background: #fef3c7;
    border: 1px solid #f59e0b;
    color: #78350f;
    border-radius: 999px;
    padding: 1.5px 7px;
    font-weight: 700;
    font-size: 7.6pt;
  }}
  .arrow {{ color: #d97706; font-weight: 800; }}
  .brief-bar {{
    background: #f8fafc;
    border: 1.3px solid #cbd5e1;
    border-radius: 9px;
    padding: 6px 11px;
    margin-bottom: 8px;
    font-size: 8.6pt;
  }}
  .brief-bar p {{ margin: 0 0 3px 0; }}
  .brief-bar p:last-child {{ margin-bottom: 0; }}
  .predict-body {{
    background: #fffdf4;
  }}
  .ai-prompt-pill {{
    background: #f1f5f9;
    border-left: 3px solid {accent["primary"]};
    padding: 4px 8px;
    font-size: 8.3pt;
    color: #334155;
    margin-bottom: 6px;
    border-radius: 0 6px 6px 0;
  }}
  .ai-terminal {{
    background: #f8fafc;
    border: 1.3px solid #94a3b8;
    border-radius: 8px;
    padding: 6px 9px;
  }}
  .ai-line {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 4px 0;
    border-bottom: 1px dashed #e2e8f0;
    font-size: 9.2pt;
    line-height: 1.36;
  }}
  .ai-line:last-child {{ border-bottom: none; }}
  .line-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 19px;
    height: 19px;
    border-radius: 5px;
    background: #e2e8f0;
    color: #0f172a;
    font-weight: 800;
    font-size: 8pt;
    margin-top: 1px;
  }}
  .line-text {{ flex: 1; }}
  .mini-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 2px solid {accent["primary"]};
    padding-bottom: 5px;
    margin-bottom: 8px;
  }}
  .mini-header-title {{
    font-size: 11.6pt;
    font-weight: 800;
    color: {accent["dark"]};
  }}
  .mini-header-page {{
    font-size: 8.4pt;
    font-weight: 700;
    color: {accent["primary"]};
    background: {accent["bg"]};
    padding: 2px 9px;
    border-radius: 999px;
    border: 1px solid {accent["border"]};
  }}
  .verdict-row {{
    display: flex;
    gap: 14px;
    margin: 2px 0 5px 0;
    font-size: 8.8pt;
    font-weight: 700;
    color: #1f2937;
  }}
  .checkbox-box {{
    display: inline-block;
    width: 13px;
    height: 13px;
    border: 1.6px solid #374151;
    border-radius: 3px;
    vertical-align: -2px;
    margin-right: 5px;
    background: #ffffff;
  }}
  .two-col {{
    display: flex;
    gap: 10px;
    align-items: stretch;
    margin-bottom: 9px;
  }}
  .two-col > .col {{ flex: 1; display: flex; flex-direction: column; }}
  .two-col > .col-wide {{ flex: 1.55; display: flex; flex-direction: column; }}
  .two-col > .col-narrow {{ flex: 0.95; display: flex; flex-direction: column; }}
  .two-col .card {{ flex: 1; margin-bottom: 0; display: flex; flex-direction: column; }}
  .two-col .card-body {{ flex: 1; }}
  .sig-row {{
    display: flex;
    gap: 12px;
    margin-top: 8px;
    font-size: 8.5pt;
    color: #374151;
  }}
  .sig-field {{ flex: 1; }}
  .sig-line {{
    border-bottom: 1.3px solid #4b5563;
    height: 18px;
    margin-top: 2px;
  }}
  .badge-stamp {{
    border: 2px dashed {accent["primary"]};
    border-radius: 10px;
    background: {accent["bg"]};
    padding: 6px 8px;
    text-align: center;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 4px;
  }}
  .badge-stamp-title {{
    font-size: 7.4pt;
    font-weight: 800;
    text-transform: uppercase;
    color: {accent["primary"]};
    letter-spacing: 0.5px;
  }}
  .badge-stamp-rank {{
    font-size: 10.5pt;
    font-weight: 800;
    color: {accent["dark"]};
  }}
  .stars-row {{ display: flex; gap: 4px; justify-content: center; }}
  .hints-box {{
    margin-top: 6px;
    border: 1.3px dashed #64748b;
    border-radius: 8px;
    background: #f8fafc;
    padding: 6px 10px;
  }}
  .hints-flipped {{
    transform: rotate(180deg);
    font-size: 7.5pt;
    color: #334155;
    line-height: 1.32;
  }}
  .hints-title {{
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 2px;
    font-size: 7.6pt;
  }}
  .hint-item {{ margin-bottom: 1.5px; }}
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
        <div class="eyebrow">{escape(case_code)} &bull; {escape(subject.upper())} &bull; AGES {escape(age_band)}</div>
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

  <div class="brief-bar">
    <p><strong>Mission Goal:</strong> {escape(objective)}</p>
    <p><strong>Warm-Up Clue:</strong> {escape(warmup)}</p>
  </div>

  <div class="card">
    <div class="card-header amber">
      <div class="card-title"><span class="step-badge" style="background:#b45309;">1</span> STOP! MY PREDICTION FIRST</div>
      <div class="card-tag">Before reading Bot-3PO!</div>
    </div>
    <div class="card-body predict-body">
      <p class="prompt">{escape(predict_prompt)}</p>
      {lines_html(counts["predict"], midline)}
    </div>
  </div>

  <div class="card">
    <div class="card-header slate">
      <div class="card-title"><span class="step-badge" style="background:#334155;">2</span> {escape(ai_title.upper())}</div>
      <div class="card-tag">Could have bugs — or be 100% right!</div>
    </div>
    <div class="card-body">
      <div class="ai-prompt-pill"><strong>Prompt Sent:</strong> {escape(ai_prompt)}</div>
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
    <div class="mini-header-title">{escape(case_code)}: {escape(title)} &mdash; DETECTIVE WORKBENCH</div>
    <div class="mini-header-page">Page 2 of 2</div>
  </div>

  <div class="card">
    <div class="card-header coral">
      <div class="card-title"><span class="step-badge" style="background:#c2410c;">3</span> SPOT, FIX, OR VERIFY!</div>
      <div class="card-tag">Reconcile with Evidence</div>
    </div>
    <div class="card-body">
      <div class="verdict-row">
        <span><span class="checkbox-box"></span>I spotted AI mistake(s)! (Write line # &amp; fix)</span>
        <span><span class="checkbox-box"></span>Wildcard! Bot-3PO got EVERYTHING right!</span>
      </div>
      <p class="prompt">{escape(investigate_prompt)}</p>
      {lines_html(counts["investigate"], midline, compact=True)}
    </div>
  </div>

  <div class="two-col">
    <div class="col">
      <div class="card">
        <div class="card-header teal">
          <div class="card-title"><span class="step-badge" style="background:#0369a1;">4</span> HOW I CHECKED THIS</div>
        </div>
        <div class="card-body">
          <p class="prompt">{escape(verify_prompt)}</p>
          {lines_html(counts["verify"], midline, compact=True)}
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <div class="card-header">
          <div class="card-title"><span class="step-badge">5</span> FOOL ME NEXT TIME?</div>
        </div>
        <div class="card-body">
          <p class="prompt">{escape(fool_prompt)}</p>
          {lines_html(counts["fool_me"], midline, compact=True)}
        </div>
      </div>
    </div>
  </div>

  <div class="two-col">
    <div class="col-wide">
      <div class="card">
        <div class="card-header green">
          <div class="card-title"><span class="step-badge" style="background:#15803d;">6</span> 60-SECOND PARENT DEFENSE</div>
          <div class="card-tag">Explain Aloud</div>
        </div>
        <div class="card-body">
          <p class="prompt">{escape(defense_prompt)}</p>
          <div class="sig-row">
            <div class="sig-field"><strong>Explained To:</strong><div class="sig-line"></div></div>
            <div class="sig-field"><strong>Coach / Parent Initials:</strong><div class="sig-line"></div></div>
          </div>
        </div>
      </div>
    </div>
    <div class="col-narrow">
      <div class="badge-stamp">
        <div class="badge-stamp-title">Badge Progress</div>
        <div class="badge-stamp-rank">{escape(badge_label)}</div>
        <div class="stars-row">{star_svg * 3}</div>
        <div style="font-size:7.3pt;color:#4b5563;">Color stars when complete!</div>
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
    subject = cfg.get("subject", "mixed").lower()
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    case_num = int(cfg.get("case_number", 1))
    case_code = f"CASE FILE #{case_num:02d}"
    title = cfg.get("title", "AI Detective Mission")
    age_band = cfg.get("age_band", "9-11")
    key = cfg.get("answer_key", {})
    is_wildcard = bool(cfg.get("zero_error_wildcard") or key.get("is_zero_error"))
    flaws = key.get("planted_flaws", [])
    verification_notes = key.get("verification_notes", [])
    discussions = key.get("discussion_questions", [])
    bonus = key.get("screen_to_world_bonus", "")

    status_banner = (
        '<div class="banner wildcard"><strong>ZERO-ERROR WILDCARD (CALIBRATION CHECK):</strong> '
        'Every line in Bot-3PO\'s report is <strong>100% accurate</strong>! Praise genuine checking—knowing when AI is right is just as important as catching bugs.</div>'
        if is_wildcard
        else f'<div class="banner flaw"><strong>PLANTED-FLAW MISSION:</strong> '
        f'Bot-3PO planted <strong>{len(flaws)} subtle error(s)</strong> (subtlety: <em>{escape(str(cfg.get("difficulty", {}).get("subtlety", "plausible")))}</em>).</div>'
    )

    if is_wildcard:
        notes_html = "".join(f"<li>{escape(n)}</li>" for n in verification_notes)
        main_section = f"""
        <div class="card">
          <div class="card-header green">
            <div class="card-title">LINE-BY-LINE VERIFICATION CHECKLIST</div>
            <div class="card-tag">All True!</div>
          </div>
          <div class="card-body">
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
                  <th style="width:24%;">What Bot-3PO Said</th>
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
  .banner {{
    border-radius: 9px;
    padding: 8px 12px;
    margin-bottom: 10px;
    font-size: 9.2pt;
  }}
  .banner.wildcard {{ background: #dcfce7; border: 1.6px solid #15803d; color: #14532d; }}
  .banner.flaw {{ background: #fef3c7; border: 1.6px solid #d97706; color: #78350f; }}
  .flaw-table {{ width: 100%; border-collapse: collapse; font-size: 8.6pt; }}
  .flaw-table th {{
    background: #f8fafc;
    text-align: left;
    padding: 6px 8px;
    border-bottom: 1.4px solid #cbd5e1;
    color: #334155;
  }}
  .flaw-table td {{
    padding: 7px 8px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
  }}
  .flaw-pill {{
    display: inline-block;
    margin-top: 3px;
    font-size: 7.2pt;
    background: #ede9fe;
    color: #4c1d95;
    padding: 1px 6px;
    border-radius: 999px;
    font-weight: 700;
  }}
  .clean-list {{ margin: 2px 0 2px 18px; padding: 0; font-size: 9pt; }}
  .clean-list li {{ margin-bottom: 5px; }}
  .meta-pill {{
    display: inline-block;
    white-space: nowrap;
    flex-shrink: 0;
    background: #ffffff;
    border: 1.4px solid {accent["border"]};
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 7.8pt;
    font-weight: 700;
    color: {accent["dark"]};
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {BADGE_SVGS["detective"]}
      <div>
        <h1 class="title">PARENT / COACH ANSWER KEY</h1>
        <p class="subtitle">{escape(case_code)}: {escape(title)} &bull; {escape(subject.title())} &bull; Ages {escape(age_band)}</p>
      </div>
    </div>
    <div><span class="meta-pill">{escape(fk_badge)}</span></div>
  </div>

  {status_banner}
  {main_section}

  <div class="card">
    <div class="card-header teal">
      <div class="card-title">DINNER-TABLE DISCUSSION QUESTIONS</div>
      <div class="card-tag">Build Metacognition</div>
    </div>
    <div class="card-body">
      <ul class="clean-list">{disc_html}</ul>
    </div>
  </div>

  <div class="card">
    <div class="card-header green">
      <div class="card-title">5-MINUTE SCREEN-TO-WORLD BONUS</div>
      <div class="card-tag">Real-World Test</div>
    </div>
    <div class="card-body">
      <p style="margin:0;font-size:9pt;">{escape(bonus)}</p>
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
