#!/usr/bin/env python3
"""Stateful zero-PII Growth Coach, Spaced Error Re-Injection Engine & Growth Map PDF Renderer.

Usage:
    python3 growth_tracker.py init-profile --profile p.json --nickname Nova --age-band 9-11 --themes oceans,space
    python3 growth_tracker.py log-case --profile p.json --case-number 1 --subject science --theme oceans --flaws-caught factual_hallucination --flaws-missed logic_leap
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
    BADGE_SVGS,
    RANK_LADDER,
    SUBJECT_ACCENTS,
    base_print_css,
    render_html_to_pdf,
)

SUBJECT_ROTATION = ["science", "math", "technology", "communication", "logic", "systems"]


def _split_csv(val: str | None) -> list[str]:
    if not val:
        return []
    return [item.strip() for item in val.split(",") if item.strip()]


def _validate_zero_pii_nickname(nickname: str) -> None:
    if re.search(r"@|\d{3}[-.\s]?\d{3}[-.\s]?\d{4}", nickname):
        raise ValueError("Zero-PII Policy: nickname must not contain an email address or phone number.")


def compute_rank(profile: dict) -> str:
    total_caught = sum(profile.get("caught_error_counts", {}).values())
    cases_count = len(profile.get("cases_completed", []))
    wildcards = int(profile.get("zero_error_wildcards_passed", 0))
    taught = int(profile.get("taught_someone_count", 0))
    boss_done = any(c.get("subject") == "mixed" for c in profile.get("cases_completed", []))

    if taught >= 2 and boss_done and cases_count >= 8:
        return "Bot Boss"
    if wildcards >= 2 or cases_count >= 6:
        return "Myth Buster"
    if total_caught >= 8 or cases_count >= 4:
        return "Prompt Whisperer"
    if total_caught >= 4 or cases_count >= 2:
        return "Fact Auditor"
    return "Bug Hunter"


def cmd_init_profile(args: argparse.Namespace) -> int:
    _validate_zero_pii_nickname(args.nickname)
    themes = _split_csv(args.themes) or ["detective", "space", "ocean"]
    profile = {
        "schema_version": 1,
        "nickname": args.nickname.strip(),
        "age_band": args.age_band,
        "favorite_themes": themes,
        "current_rank": "Bug Hunter",
        "cases_completed": [],
        "caught_error_counts": {},
        "missed_error_counts": {},
        "pending_reinjection": [],
        "zero_error_wildcards_passed": 0,
        "taught_someone_count": 0,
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

    entry = {
        "case_number": case_num,
        "subject": args.subject.lower(),
        "theme": args.theme,
        "flaws_caught": caught,
        "flaws_missed": missed,
        "zero_error_passed": bool(args.zero_error_passed),
        "taught_someone": bool(args.taught_someone),
    }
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

    if args.zero_error_passed:
        profile["zero_error_wildcards_passed"] = int(profile.get("zero_error_wildcards_passed", 0)) + 1
    if args.taught_someone:
        profile["taught_someone_count"] = int(profile.get("taught_someone_count", 0)) + 1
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
                "current_rank": profile["current_rank"],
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

    # 2. Zero-Error Wildcard calibration (~1 in 5 cases)
    non_wc_streak = 0
    for c in reversed(completed):
        if c.get("zero_error_passed"):
            break
        non_wc_streak += 1
    is_wildcard = (next_case % 5 == 0) or (non_wc_streak >= 4 and not is_boss)

    # 3. Spaced error re-injection (at least 1 case after miss)
    reinject_flaw = None
    if not is_wildcard:
        for item in profile.get("pending_reinjection", []):
            if next_case - int(item.get("missed_at_case", 0)) >= 1:
                reinject_flaw = item["flaw_type"]
                break

    # 4. Theme rotation + progressive difficulty dials
    themes = profile.get("favorite_themes") or ["detective"]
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
        rationale.append(f"Spaced error re-injection: re-testing '{reinject_flaw}' missed in an earlier case.")
    else:
        rationale.append(f"Balanced subject rotation picked '{subject}' with favorite theme '{theme}'.")

    return {
        "nickname": profile.get("nickname", "Explorer"),
        "age_band": profile.get("age_band", "9-11"),
        "current_rank": profile.get("current_rank", "Bug Hunter"),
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


def build_growth_map_html(profile: dict) -> str:
    nickname = profile.get("nickname", "Detective")
    age_band = profile.get("age_band", "9-11")
    current_rank = profile.get("current_rank", "Bug Hunter")
    completed = {int(c["case_number"]): c for c in profile.get("cases_completed", [])}
    trophies = profile.get("trophies", [])
    accent = SUBJECT_ACCENTS["mixed"]

    rank_names = [r[0] for r in RANK_LADDER]
    curr_idx = rank_names.index(current_rank) if current_rank in rank_names else 0

    ranks_html = "".join(
        f'<div class="rank-pill {"earned" if i <= curr_idx else ""}">'
        f'<div class="rank-num">{i + 1}</div>'
        f'<div class="rank-name">{escape(name)}</div>'
        f'<div class="rank-desc">{escape(desc)}</div>'
        f"</div>"
        for i, (name, desc) in enumerate(RANK_LADDER)
    )

    rows_html = ""
    for num in range(1, 13):
        c = completed.get(num)
        subj = escape(c.get("subject", "").title()) if c else ""
        ver = "&#9745;" if c else "&#9744;"
        caught = "&#9745;" if (c and (c.get("flaws_caught") or c.get("zero_error_passed"))) else "&#9744;"
        taught = "&#9745;" if (c and c.get("taught_someone")) else "&#9744;"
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

    trophy_slots = []
    for t in trophies[:4]:
        trophy_slots.append(
            f'<div class="trophy-slot filled"><strong>Case #{int(t["case_number"]):02d}:</strong> {escape(t["note"])}</div>'
        )
    while len(trophy_slots) < 4:
        trophy_slots.append('<div class="trophy-slot">My next "I Stumped the AI!" win:</div>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Growth Map — {escape(nickname)}</title>
<style>
{base_print_css("standard", accent)}
  .rank-pill-header {{
    white-space: nowrap;
    flex-shrink: 0;
    background: #ffffff;
    border: 1.8px solid {accent["primary"]};
    border-radius: 999px;
    padding: 4px 12px;
    font-weight: 800;
    font-size: 8.8pt;
    color: {accent["dark"]};
  }}
  .rank-ladder {{
    display: flex;
    gap: 7px;
    margin-bottom: 9px;
  }}
  .rank-pill {{
    flex: 1;
    border: 1.5px solid #cbd5e1;
    border-radius: 9px;
    padding: 6px 6px;
    text-align: center;
    background: #f8fafc;
  }}
  .rank-pill.earned {{
    border-color: #6d28d9;
    background: #ede9fe;
  }}
  .rank-num {{
    display: inline-flex;
    width: 18px;
    height: 18px;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #6d28d9;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 800;
    margin-bottom: 2px;
  }}
  .rank-name {{ font-size: 8.3pt; font-weight: 800; color: #1f2937; }}
  .rank-desc {{ font-size: 7pt; color: #4b5563; line-height: 1.2; margin-top: 2px; }}
  .log-table {{ width: 100%; border-collapse: collapse; font-size: 8.4pt; }}
  .log-table th {{
    background: #ede9fe;
    color: #3b0764;
    padding: 4.5px 7px;
    border: 1.2px solid #94a3b8;
    text-align: left;
  }}
  .log-table td {{
    padding: 4px 7px;
    border: 1.1px solid #cbd5e1;
    height: 22px;
  }}
  .chk {{ text-align: center; font-size: 11pt; color: #4c1d95; }}
  .mini-tag {{
    font-size: 6.5pt;
    background: #fef3c7;
    border: 1px solid #d97706;
    color: #92400e;
    border-radius: 4px;
    padding: 0.5px 4px;
    font-weight: 800;
    margin-left: 3px;
  }}
  .trophy-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .trophy-slot {{
    border: 1.4px dashed #d97706;
    border-radius: 8px;
    background: #fffdf4;
    padding: 6px 9px;
    min-height: 44px;
    font-size: 8pt;
    color: #78350f;
  }}
  .trophy-slot.filled {{
    border-style: solid;
    background: #fef3c7;
    color: #1f2937;
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {BADGE_SVGS["detective"]}
      <div>
        <h1 class="title">DETECTIVE GROWTH MAP &amp; TROPHY WALL</h1>
        <p class="subtitle">Detective: {escape(nickname)} &bull; Ages {escape(age_band)} &bull; Motto: Predict First. Trust, But Verify!</p>
      </div>
    </div>
    <div class="rank-pill-header">Current Rank: {escape(current_rank)}</div>
  </div>

  <div class="rank-ladder">{ranks_html}</div>

  <div class="card">
    <div class="card-header teal">
      <div class="card-title">12-MISSION COLLECTIBLE TRACKER</div>
      <div class="card-tag">Color or Check Each Box!</div>
    </div>
    <div class="card-body" style="padding:6px 8px;">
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

  <div class="card" style="margin-bottom:0;">
    <div class="card-header amber">
      <div class="card-title">&ldquo;I STUMPED THE AI!&rdquo; TROPHY WALL</div>
      <div class="card-tag">Best Catches &amp; Real-World Wins</div>
    </div>
    <div class="card-body">
      <div class="trophy-grid">{"".join(trophy_slots)}</div>
    </div>
  </div>

  <div class="footer">Zero-PII Growth Map &bull; Kids AI Skill Suite &bull; Every 4th Case = Cross-Subject Boss Mission</div>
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
    p_init.add_argument("--themes", default="oceans,space,dinosaurs")
    p_init.set_defaults(func=cmd_init_profile)

    p_log = sub.add_parser("log-case")
    p_log.add_argument("--profile", required=True)
    p_log.add_argument("--case-number", type=int, required=True)
    p_log.add_argument("--subject", required=True)
    p_log.add_argument("--theme", default="detective")
    p_log.add_argument("--flaws-caught", default="")
    p_log.add_argument("--flaws-missed", default="")
    p_log.add_argument("--zero-error-passed", action="store_true")
    p_log.add_argument("--taught-someone", action="store_true")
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
