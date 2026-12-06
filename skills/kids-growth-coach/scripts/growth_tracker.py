#!/usr/bin/env python3
"""Stateful zero-PII Growth Coach, Spaced Error Re-Injection Engine & Growth Map PDF Renderer.

Usage:
    python3 growth_tracker.py init-profile --profile p.json --nickname Nova --age-band 9-11 --themes ocean,space,dino
    python3 growth_tracker.py log-case --profile p.json --case-number 1 --subject science --theme ocean --flaws-caught factual_hallucination --flaws-missed logic_leap
    python3 growth_tracker.py recommend-next --profile p.json
    python3 growth_tracker.py render-growth-map --profile p.json --output Growth_Map.pdf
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
    RANK_BADGE_SVGS,
    RANK_LADDER,
    SIDEKICK_PINS,
    SIDEKICK_PIN_SVGS,
    SUBJECT_ACCENTS,
    UI_ICONS_SVG,
    base_print_css,
    get_badge_svg,
    normalize_theme,
    render_html_to_pdf,
)
from readability import GRADE_STYLE_MAP  # noqa: E402

SUBJECT_ROTATION = ["science", "math", "technology", "communication", "logic", "systems"]
VALID_SIDEKICK_PINS = [pin_id for pin_id, _, _ in SIDEKICK_PINS]


def _split_csv(val: str | None) -> list[str]:
    if not val:
        return []
    return [item.strip() for item in val.split(",") if item.strip()]


def _normalize_themes(raw_themes: list[str]) -> list[str]:
    normalized: list[str] = []
    for item in raw_themes:
        slug = normalize_theme(item)
        if slug not in normalized:
            normalized.append(slug)
    return normalized or ["ocean", "space", "dino"]


def _validate_zero_pii_nickname(nickname: str) -> None:
    if re.search(r"@|\d{3}[-.\s]?\d{3}[-.\s]?\d{4}", nickname):
        raise ValueError("Zero-PII Policy: nickname must not contain an email address or phone number.")


def compute_rank(profile: dict) -> str:
    """Compute detective rank 1:1 with shared RANK_LADDER (0 cases = Rookie Detective)."""
    total_caught = sum(profile.get("caught_error_counts", {}).values())
    cases_count = len(profile.get("cases_completed", []))
    wildcards_passed = int(profile.get("zero_error_wildcards_passed", 0))
    taught_count = int(profile.get("taught_someone_count", 0))
    boss_done = any(c.get("subject") == "mixed" for c in profile.get("cases_completed", []))

    if cases_count >= 8 and boss_done and taught_count >= 2:
        return "Bot Boss"
    if cases_count >= 6 and wildcards_passed >= 1:
        return "Myth Buster"
    if cases_count >= 5 and total_caught >= 6:
        return "Prompt Whisperer"
    if cases_count >= 3 and total_caught >= 3:
        return "Fact Auditor"
    if cases_count >= 1:
        return "Bug Hunter"
    return "Rookie Detective"


def cmd_init_profile(args: argparse.Namespace) -> int:
    _validate_zero_pii_nickname(args.nickname)
    themes = _normalize_themes(_split_csv(args.themes) or ["ocean", "space", "dino"])
    profile = {
        "schema_version": 1,
        "nickname": args.nickname.strip(),
        "age_band": args.age_band,
        "favorite_themes": themes,
        "current_rank": "Rookie Detective",
        "cases_completed": [],
        "caught_error_counts": {},
        "missed_error_counts": {},
        "pending_reinjection": [],
        "zero_error_wildcards_passed": 0,
        "taught_someone_count": 0,
        "sidekick_pins_earned": [],
        "trophies": [],
    }
    out_path = os.path.abspath(args.profile)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(profile, fh, indent=2)
    print(json.dumps({"status": "initialized", "profile_path": out_path, "profile": profile}, indent=2))
    return 0


def cmd_log_case(args: argparse.Namespace) -> int:
    with open(args.profile, "r", encoding="utf-8") as fh:
        profile = json.load(fh)

    caught = _split_csv(args.flaws_caught)
    missed = _split_csv(args.flaws_missed)
    case_num = int(args.case_number)
    theme_slug = normalize_theme(args.theme)

    zero_error_passed = bool(args.zero_error_passed)
    zero_error_missed = bool(args.zero_error_missed)
    zero_error_attempted = bool(args.zero_error_attempted or zero_error_passed or zero_error_missed)

    if zero_error_missed and "zero_error_wildcard" not in missed:
        missed.append("zero_error_wildcard")

    entry = {
        "case_number": case_num,
        "subject": args.subject.lower(),
        "theme": theme_slug,
        "mode": args.mode,
        "flaws_caught": caught,
        "flaws_missed": missed,
        "zero_error_attempted": zero_error_attempted,
        "zero_error_passed": zero_error_passed,
        "taught_someone": bool(args.taught_someone),
    }
    if args.sidekick_pin:
        entry["sidekick_pin"] = args.sidekick_pin

    profile.setdefault("cases_completed", []).append(entry)

    caught_counts = profile.setdefault("caught_error_counts", {})
    missed_counts = profile.setdefault("missed_error_counts", {})
    pending = profile.setdefault("pending_reinjection", [])

    for flaw in caught:
        caught_counts[flaw] = caught_counts.get(flaw, 0) + 1
        # Clearing a previously missed flaw once successfully caught!
        pending[:] = [p for p in pending if p.get("flaw_type") != flaw]

    for flaw in missed:
        missed_counts[flaw] = missed_counts.get(flaw, 0) + 1
        if not any(p.get("flaw_type") == flaw for p in pending):
            pending.append({"flaw_type": flaw, "missed_at_case": case_num})

    if zero_error_passed:
        profile["zero_error_wildcards_passed"] = int(profile.get("zero_error_wildcards_passed", 0)) + 1
        pending[:] = [p for p in pending if p.get("flaw_type") != "zero_error_wildcard"]

    if args.taught_someone:
        profile["taught_someone_count"] = int(profile.get("taught_someone_count", 0)) + 1

    pins_earned = profile.setdefault("sidekick_pins_earned", [])
    if args.sidekick_pin and args.sidekick_pin not in pins_earned:
        pins_earned.append(args.sidekick_pin)

    if args.trophy:
        profile.setdefault("trophies", []).append({"case_number": case_num, "note": args.trophy.strip()})

    profile["current_rank"] = compute_rank(profile)

    with open(args.profile, "w", encoding="utf-8") as fh:
        json.dump(profile, fh, indent=2)

    print(
        json.dumps(
            {
                "status": "logged",
                "case_number": case_num,
                "theme": theme_slug,
                "current_rank": profile["current_rank"],
                "sidekick_pins_earned": pins_earned,
                "pending_reinjection": profile["pending_reinjection"],
            },
            indent=2,
        )
    )
    return 0


def recommend_next_mission(profile: dict) -> dict:
    completed = profile.get("cases_completed", [])
    next_case = len(completed) + 1

    # 1. Cross-subject interleaving every 4th case
    is_boss = next_case % 4 == 0
    if is_boss:
        subject = "mixed"
    else:
        counts = {s: 0 for s in SUBJECT_ROTATION}
        for c in completed:
            subj = c.get("subject", "")
            if subj in counts:
                counts[subj] += 1
        subject = min(SUBJECT_ROTATION, key=lambda s: (counts[s], SUBJECT_ROTATION.index(s)))

    # 2. Zero-Error Wildcard calibration (~1 in 5 cases; attempted wildcards reset streak)
    non_wc_streak = 0
    for c in reversed(completed):
        if c.get("zero_error_attempted") or c.get("zero_error_passed"):
            break
        non_wc_streak += 1
    is_wildcard = (next_case % 5 == 0) or (non_wc_streak >= 4 and not is_boss)

    # 3. Spaced error re-injection (at least 1 full spacing case after miss: diff >= 2)
    reinject_flaw = None
    if not is_wildcard:
        for item in profile.get("pending_reinjection", []):
            if next_case - int(item.get("missed_at_case", 0)) >= 2:
                reinject_flaw = item["flaw_type"]
                break

    # 4. Normalized theme rotation + progressive difficulty dials
    raw_themes = profile.get("favorite_themes") or ["detective"]
    themes = [normalize_theme(t) for t in raw_themes]
    theme = themes[(next_case - 1) % len(themes)]

    if len(completed) < 2:
        subtlety = "obvious" if profile.get("age_band") == "6-8" else "plausible"
    elif len(completed) < 6:
        subtlety = "plausible"
    else:
        subtlety = "cross-check" if profile.get("age_band") == "12-14" else "plausible"

    error_count = 0 if is_wildcard else (1 if profile.get("age_band") == "6-8" else 2)

    rationale = []
    if is_boss:
        rationale.append("Every 4th mission interleaves multiple subjects into a Boss Mission for strategy transfer.")
    if is_wildcard:
        rationale.append("Scheduled Zero-Error Wildcard (~1 in 5) to train honest calibration over blind skepticism.")
    elif reinject_flaw:
        rationale.append(
            f"Spaced error re-injection: re-testing '{reinject_flaw}' after at least 1 spacing case."
        )
    else:
        rationale.append(f"Balanced subject rotation picked '{subject}' with favorite theme '{theme}'.")

    return {
        "nickname": profile.get("nickname", "Explorer"),
        "age_band": profile.get("age_band", "9-11"),
        "current_rank": profile.get("current_rank", compute_rank(profile)),
        "next_case_number": next_case,
        "subject": subject,
        "is_interleaved_boss": is_boss,
        "recommended_theme": theme,
        "zero_error_wildcard": is_wildcard,
        "reinject_flaw_type": reinject_flaw,
        "difficulty": {"error_count": error_count, "subtlety": subtlety},
        "rationale": rationale,
    }


def cmd_recommend_next(args: argparse.Namespace) -> int:
    with open(args.profile, "r", encoding="utf-8") as fh:
        profile = json.load(fh)
    rec = recommend_next_mission(profile)
    print(json.dumps(rec, indent=2))
    return 0


def _checkbox_html(checked: bool) -> str:
    if checked:
        return '<span class="checkbox-box checked" aria-label="Checked">&#10003;</span>'
    return '<span class="checkbox-box" aria-label="Unchecked"></span>'


def build_growth_map_html(profile: dict) -> str:
    nickname = profile.get("nickname", "Detective")
    age_band = profile.get("age_band", "9-11")
    grade_style = GRADE_STYLE_MAP.get(age_band, "standard")
    current_rank = profile.get("current_rank") or compute_rank(profile)
    cases_list = profile.get("cases_completed", [])
    completed = {int(c["case_number"]): c for c in cases_list}
    trophies = profile.get("trophies", [])
    earned_pins = set(profile.get("sidekick_pins_earned", []))
    accent = SUBJECT_ACCENTS["mixed"]

    # Season pagination: 8 taller missions/season for 6-8; 12 missions/season for 9-14
    per_season = 8 if age_band == "6-8" else 12
    row_height_px = 28 if age_band == "6-8" else 22
    max_case = max(max(completed.keys(), default=0), len(cases_list))
    season_num = ((max(1, max_case) - 1) // per_season) + 1
    start_case = (season_num - 1) * per_season + 1
    end_case = season_num * per_season

    rank_names = [r[0] for r in RANK_LADDER]
    curr_idx = rank_names.index(current_rank) if current_rank in rank_names else -1

    ranks_html_parts = []
    for i, (name, desc) in enumerate(RANK_LADDER):
        is_earned = i <= curr_idx
        badge_svg = RANK_BADGE_SVGS[name]
        if is_earned:
            status_html = '<div class="rank-status earned-pill">&#10003; EARNED</div>'
            cls = "rank-pill earned"
        else:
            status_html = f'<div class="rank-status locked-pill">{UI_ICONS_SVG["lock"]} LOCKED</div>'
            cls = "rank-pill locked"
        ranks_html_parts.append(
            f'<div class="{cls}">'
            f'<div class="rank-icon-wrap">{badge_svg}</div>'
            f'<div class="rank-name">{escape(name)}</div>'
            f'<div class="rank-desc">{escape(desc)}</div>'
            f"{status_html}"
            f"</div>"
        )
    ranks_html = "".join(ranks_html_parts)

    rows_html = ""
    for num in range(start_case, end_case + 1):
        c = completed.get(num)
        subj = escape(c.get("subject", "").title()) if c else ""
        ver = _checkbox_html(bool(c))
        caught = _checkbox_html(bool(c and (c.get("flaws_caught") or c.get("zero_error_passed"))))
        taught = _checkbox_html(bool(c and c.get("taught_someone")))
        boss_tag = " <span class='mini-tag'>BOSS</span>" if num % 4 == 0 else ""
        rows_html += (
            f"<tr>"
            f"<td><strong>Case #{num:02d}</strong>{boss_tag}</td>"
            f"<td>{subj}</td>"
            f"<td class='chk'>{ver}</td>"
            f"<td class='chk'>{caught}</td>"
            f"<td class='chk'>{taught}</td>"
            f"</tr>"
        )

    pins_html_parts = []
    for pin_id, pin_label, character_name in SIDEKICK_PINS:
        is_earned = pin_id in earned_pins
        pin_svg = SIDEKICK_PIN_SVGS[pin_id]
        if is_earned:
            pin_cls = "pin-card earned"
            pin_pill = '<span class="pin-pill earned-pill">&#10003; EARNED</span>'
        else:
            pin_cls = "pin-card locked"
            pin_pill = f'<span class="pin-pill locked-pill">{UI_ICONS_SVG["lock"]} LOCKED</span>'
        pins_html_parts.append(
            f'<div class="{pin_cls}">'
            f'<div class="pin-icon">{pin_svg}</div>'
            f'<div class="pin-text">'
            f'<div class="pin-label">{escape(pin_label)}</div>'
            f'<div class="pin-sub">{escape(character_name)}</div>'
            f"{pin_pill}"
            f"</div>"
            f"</div>"
        )
    pins_html = "".join(pins_html_parts)

    trophy_slots = []
    for t in trophies[-4:]:
        trophy_slots.append(
            f'<div class="trophy-slot filled"><strong>Case #{int(t["case_number"]):02d}:</strong> {escape(t["note"])}</div>'
        )
    while len(trophy_slots) < 4:
        trophy_slots.append(
            '<div class="trophy-slot">'
            '<div class="trophy-prompt">My next &ldquo;I Stumped the AI!&rdquo; win:</div>'
            '<div class="trophy-rule"></div>'
            "</div>"
        )

    rule_height_px = 23 if age_band == "6-8" else 19
    trophy_min_h = 52 if age_band == "6-8" else 44

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Growth Map — {escape(nickname)}</title>
<style>
{base_print_css(grade_style, accent)}
  .header {{
    padding: 8px 13px;
    margin-bottom: 7px;
  }}
  .growth-title {{
    font-size: 14.5pt !important;
    white-space: nowrap;
    line-height: 1.1;
    margin: 0;
  }}
  .growth-subtitle {{
    font-size: 8.2pt;
    letter-spacing: 0.1px;
    white-space: nowrap;
  }}
  .header-pills {{
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 4px;
    flex-shrink: 0;
  }}
  .pill-row-top {{
    display: flex;
    align-items: center;
    gap: 5px;
  }}
  .season-pill {{
    white-space: nowrap;
    background: {accent["primary"]};
    color: #ffffff;
    border: 1.5px solid {accent["dark"]};
    border-radius: var(--pill-radius);
    padding: 2px 9px;
    font-weight: 800;
    font-size: 7.8pt;
    letter-spacing: 0.3px;
    text-transform: uppercase;
  }}
  .rank-pill-header {{
    white-space: nowrap;
    flex-shrink: 0;
    background: #ffffff;
    border: 1.8px solid {accent["primary"]};
    border-radius: var(--pill-radius);
    padding: 2.5px 10px;
    font-weight: 800;
    font-size: 8.3pt;
    color: {accent["dark"]};
  }}
  .rank-ladder {{
    display: flex;
    gap: 6px;
    margin-bottom: 7px;
  }}
  .rank-pill {{
    flex: 1;
    border-radius: var(--card-radius);
    padding: 6px 5px 5px 5px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
  }}
  .rank-pill.earned {{
    border: 2.2px solid {accent["dark"]};
    background: #ede9fe;
  }}
  .rank-pill.locked {{
    border: 1.5px dashed #64748b;
    background: #ffffff;
  }}
  .rank-icon-wrap {{
    line-height: 0;
    margin-bottom: 2px;
  }}
  .rank-svg {{
    width: 28px;
    height: 28px;
    display: block;
  }}
  .rank-pill.locked .rank-svg {{
    opacity: 0.45;
    filter: grayscale(100%);
  }}
  .rank-name {{
    font-size: 8.1pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
  }}
  .rank-desc {{
    font-size: 6.7pt;
    color: #334155;
    line-height: 1.18;
    margin: 2px 0 4px 0;
  }}
  .rank-status, .pin-pill {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 2.5px;
    border-radius: var(--pill-radius);
    padding: 1.5px 6px;
    font-size: 6.5pt;
    font-weight: 800;
    letter-spacing: 0.25px;
    white-space: nowrap;
  }}
  .earned-pill {{
    background: {accent["dark"]};
    color: #ffffff;
    border: 1.2px solid {accent["dark"]};
  }}
  .locked-pill {{
    background: #ffffff;
    color: #334155;
    border: 1.1px solid #475569;
  }}
  .locked-pill .ui-icon {{
    width: 9.5px;
    height: 9.5px;
    vertical-align: -1px;
  }}
  .card {{
    margin-bottom: 7px;
  }}
  .card-header {{
    padding: 4.5px 10px;
  }}
  .log-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.3pt;
  }}
  .log-table th {{
    background: #ede9fe;
    color: #3b0764;
    padding: 4px 7px;
    border: 1.2px solid #64748b;
    text-align: left;
    font-size: 8pt;
  }}
  .log-table td {{
    padding: 2px 7px;
    border: 1.1px solid #cbd5e1;
    height: {row_height_px}px;
    vertical-align: middle;
  }}
  .chk {{
    text-align: center;
    vertical-align: middle;
  }}
  .mini-tag {{
    font-size: 6.4pt;
    background: #fef3c7;
    border: 1.1px solid #92400e;
    color: #78350f;
    border-radius: 3px;
    padding: 0.5px 4px;
    font-weight: 800;
    margin-left: 3px;
  }}
  .pin-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }}
  .pin-card {{
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 5px 8px;
    border-radius: 7px;
  }}
  .pin-card.earned {{
    border: 2px solid {accent["dark"]};
    background: #f5f3ff;
  }}
  .pin-card.locked {{
    border: 1.4px dashed #64748b;
    background: #ffffff;
  }}
  .pin-icon {{
    flex-shrink: 0;
    line-height: 0;
  }}
  .pin-svg {{
    width: 28px;
    height: 28px;
    display: block;
  }}
  .pin-card.locked .pin-svg {{
    opacity: 0.45;
    filter: grayscale(100%);
  }}
  .pin-text {{
    flex: 1;
    min-width: 0;
  }}
  .pin-label {{
    font-size: 7.9pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
    white-space: nowrap;
  }}
  .pin-sub {{
    font-size: 6.8pt;
    color: #475569;
    line-height: 1.15;
    margin-bottom: 3px;
  }}
  .pin-pill {{
    padding: 1px 5.5px;
    font-size: 6.1pt;
  }}
  .trophy-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
  }}
  .trophy-slot {{
    border: 1.4px dashed #92400e;
    border-radius: 7px;
    background: #fffdf4;
    padding: 5px 9px 6px 9px;
    min-height: {trophy_min_h}px;
    font-size: 8pt;
    color: #78350f;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .trophy-slot.filled {{
    border: 1.8px solid #92400e;
    background: #fef3c7;
    color: #1f2937;
    justify-content: flex-start;
  }}
  .trophy-prompt {{
    font-size: 7.6pt;
    font-weight: 700;
    color: #78350f;
  }}
  .trophy-rule {{
    border-bottom: 1.1px solid #94a3b8;
    height: {rule_height_px}px;
    width: 100%;
  }}
  .footer {{
    margin-top: 4px;
    font-size: 7.4pt;
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {get_badge_svg("detective")}
      <div>
        <h1 class="title growth-title">GROWTH MAP &amp; TROPHY WALL</h1>
        <p class="subtitle growth-subtitle">Detective: {escape(nickname)} &bull; Ages {escape(age_band)} &bull; Predict First. Trust, But Verify!</p>
      </div>
    </div>
    <div class="header-pills">
      <div class="pill-row-top">
        <span class="season-pill">Season {season_num}</span>
      </div>
      <div class="rank-pill-header">Rank: {escape(current_rank)}</div>
    </div>
  </div>

  <div class="rank-ladder">{ranks_html}</div>

  <div class="card">
    <div class="card-header teal">
      <div class="card-title">{per_season}-MISSION COLLECTIBLE TRACKER (CASES {start_case}&ndash;{end_case})</div>
      <div class="card-tag">Check Each Box!</div>
    </div>
    <div class="card-body" style="padding:5px 8px;">
      <table class="log-table">
        <thead>
          <tr>
            <th style="width:24%;">Case File</th>
            <th style="width:28%;">Subject / Track</th>
            <th style="width:16%;text-align:center;">Verified</th>
            <th style="width:16%;text-align:center;">Caught / Calibrated</th>
            <th style="width:16%;text-align:center;">Taught Someone</th>
          </tr>
        </thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
  </div>

  <div class="card">
    <div class="card-header slate">
      <div class="card-title">LIVE SIDEKICK CHARACTER PINS</div>
      <div class="card-tag">Outsmart All 4 Bots!</div>
    </div>
    <div class="card-body" style="padding:5px 8px;">
      <div class="pin-strip">{pins_html}</div>
    </div>
  </div>

  <div class="card" style="margin-bottom:0;">
    <div class="card-header amber">
      <div class="card-title">&ldquo;I STUMPED THE AI!&rdquo; TROPHY WALL</div>
      <div class="card-tag">Best Catches &amp; Real-World Wins</div>
    </div>
    <div class="card-body" style="padding:6px 8px;">
      <div class="trophy-grid">{"".join(trophy_slots)}</div>
    </div>
  </div>

  <div class="footer">Zero-PII Growth Map &bull; Kids AI Skill Suite &bull; Every 4th Case = Cross-Subject Boss Mission &bull; Season {season_num} (Cases {start_case}&ndash;{end_case})</div>
</div>
</body>
</html>
"""


def cmd_render_growth_map(args: argparse.Namespace) -> int:
    with open(args.profile, "r", encoding="utf-8") as fh:
        profile = json.load(fh)
    out_path = os.path.abspath(args.output)
    render_html_to_pdf(build_growth_map_html(profile), out_path)
    print(f"Generated 1-page Growth Map PDF: {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Kids Growth Coach: zero-PII profile, error re-injection & Growth Map PDF.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-profile")
    p_init.add_argument("--profile", required=True)
    p_init.add_argument("--nickname", required=True)
    p_init.add_argument("--age-band", choices=["6-8", "9-11", "12-14"], default="9-11")
    p_init.add_argument("--themes", default="ocean,space,dino")
    p_init.set_defaults(func=cmd_init_profile)

    p_log = sub.add_parser("log-case")
    p_log.add_argument("--profile", required=True)
    p_log.add_argument("--case-number", type=int, required=True)
    p_log.add_argument("--subject", required=True)
    p_log.add_argument("--theme", default="detective")
    p_log.add_argument("--flaws-caught", default="")
    p_log.add_argument("--flaws-missed", default="")
    p_log.add_argument("--zero-error-attempted", action="store_true")
    p_log.add_argument("--zero-error-passed", action="store_true")
    p_log.add_argument("--zero-error-missed", action="store_true")
    p_log.add_argument("--taught-someone", action="store_true")
    p_log.add_argument("--sidekick-pin", choices=VALID_SIDEKICK_PINS, default=None)
    p_log.add_argument("--mode", default="casefile")
    p_log.add_argument("--trophy", default="")
    p_log.set_defaults(func=cmd_log_case)

    p_rec = sub.add_parser("recommend-next")
    p_rec.add_argument("--profile", required=True)
    p_rec.set_defaults(func=cmd_recommend_next)

    p_map = sub.add_parser("render-growth-map")
    p_map.add_argument("--profile", required=True)
    p_map.add_argument("--output", required=True)
    p_map.set_defaults(func=cmd_render_growth_map)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
