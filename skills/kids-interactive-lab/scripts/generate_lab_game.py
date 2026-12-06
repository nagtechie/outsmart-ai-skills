#!/usr/bin/env python3
"""Generate standalone offline HTML5 mini-games + optional 1-page Reality Lab PDF.

Supports game modes:
  - trap_yes_bot
  - trick_classifier
  - spot_the_bug
  - fermi_duel

Usage:
    python3 generate_lab_game.py --config examples/yes_bot_ocean_challenge.json \
      --output out/Trap_Yes_Bot.html --lab-card-pdf out/Reality_Lab.pdf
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
    GRADE_PRESETS,
    SUBJECT_ACCENTS,
    UI_ICONS_SVG,
    base_print_css,
    base_web_tokens_css,
    get_badge_svg,
    lines_html,
    render_html_to_pdf,
)
from readability import GRADE_STYLE_MAP, check_readability  # noqa: E402


def _join_sentences(parts: list[str]) -> str:
    cleaned: list[str] = []
    for raw in parts:
        text = str(raw or "").strip()
        if not text:
            continue
        if text[-1] not in ".!?":
            text += "."
        cleaned.append(text)
    return " ".join(cleaned)


def compute_lab_readability(data: dict) -> dict:
    """Compute Flesch-Kincaid readability over all student-facing lab text."""
    parts: list[str] = [
        data.get("title", ""),
        data.get("subtitle", ""),
        data.get("intro", ""),
        data.get("predict_question", ""),
        data.get("question", ""),
    ]

    for rnd in data.get("rounds", []) or []:
        if not isinstance(rnd, dict):
            continue
        parts.append(rnd.get("topic", ""))
        parts.append(rnd.get("predict_question", ""))
        for prompt in rnd.get("prompts", []) or []:
            if isinstance(prompt, dict):
                parts.append(prompt.get("text", ""))
        for line in (rnd.get("ai_lines") or rnd.get("lines") or []):
            parts.append(str(line))

    for step in data.get("steps", []) or []:
        if isinstance(step, dict):
            parts.append(step.get("label", ""))

    lab = data.get("reality_lab")
    if isinstance(lab, dict):
        parts.append(lab.get("title", ""))
        parts.append(lab.get("bot_prediction", ""))
        parts.append(lab.get("predict_prompt", ""))
        parts.append(lab.get("safety_note", ""))
        for trial in lab.get("trials", []) or []:
            parts.append(str(trial))

    combined = _join_sentences(parts)
    return check_readability(combined, data.get("age_band", "9-11"))


def build_game_html(cfg: dict) -> str:
    mode = cfg.get("game_mode", "trap_yes_bot")
    title = cfg.get("title", "Outsmart the AI Lab")
    age_band = cfg.get("age_band", "9-11")
    subject = cfg.get("subject", "mixed").lower()
    theme = cfg.get("theme", "robot")
    motto = cfg.get("motto", "Predict First. Trust, But Verify!")
    intro = cfg.get("intro", "Test your brain against Bot-3PO!")
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    badge_svg = get_badge_svg(theme)
    web_tokens_css = base_web_tokens_css(age_band, accent)

    # Safely serialize JSON for inline <script>
    config_json = json.dumps(cfg).replace("</", "<\\/")
    ui_icons_subset = {
        k: UI_ICONS_SVG[k]
        for k in (
            "robot_mini",
            "magnifier",
            "warning_triangle",
            "lock",
            "check_circle",
            "flag_bug",
            "shield_check",
            "trophy",
        )
    }
    icons_json = json.dumps(ui_icons_subset).replace("</", "<\\/")
    trophy_svg = UI_ICONS_SVG["trophy"].replace('class="ui-icon"', 'class="ui-icon trophy-hero-icon"', 1)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{escape(title)}</title>
<style>
{web_tokens_css}
  :root {{
    --primary-bg: var(--bg-soft);
    --primary-border: var(--border-accent);
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", system-ui, -apple-system, "DejaVu Sans", Arial, sans-serif;
    background: #f8fafc;
    color: var(--ink);
    margin: 0;
    padding: 20px 14px 48px;
    line-height: var(--body-lh);
    letter-spacing: var(--body-tracking);
  }}
  .ui-icon {{
    width: 18px;
    height: 18px;
    vertical-align: -3px;
    flex-shrink: 0;
    display: inline-block;
  }}
  .trophy-hero-icon {{
    width: 48px;
    height: 48px;
    vertical-align: middle;
  }}
  .wrap {{ max-width: 820px; margin: 0 auto; }}
  .hero {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    background: var(--primary-bg);
    border: 2.5px solid var(--primary);
    border-radius: var(--card-radius);
    padding: 16px 20px;
    margin-bottom: 16px;
  }}
  .hero-left {{ display: flex; align-items: center; gap: 14px; }}
  .theme-badge {{ width: 54px; height: 54px; flex-shrink: 0; }}
  .hero h1 {{ margin: 0; font-size: 1.45rem; color: var(--primary-dark); }}
  .hero-sub {{ margin: 4px 0 0; font-size: 0.92rem; color: var(--primary); font-weight: 700; }}
  .score-pill {{
    background: #ffffff;
    border: 2px solid var(--primary);
    border-radius: var(--card-radius);
    padding: 8px 14px;
    text-align: center;
    font-weight: 800;
    color: var(--primary-dark);
    min-width: 118px;
  }}
  .motto {{
    background: #fffbeb;
    border: 2px dashed #d97706;
    border-radius: var(--card-radius);
    padding: 10px 16px;
    margin-bottom: 16px;
    font-weight: 700;
    color: #92400e;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .card {{
    background: #ffffff;
    border: 2px solid #cbd5e1;
    border-radius: var(--card-radius);
    padding: 18px 20px;
    margin-bottom: 16px;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
  }}
  .card.predict-card {{
    background: #fffdf4;
    border-color: #f59e0b;
  }}
  .step-tag {{
    display: inline-block;
    background: var(--primary);
    color: #ffffff;
    font-size: 0.76rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 3px 10px;
    border-radius: var(--pill-radius);
    margin-bottom: 8px;
  }}
  .step-tag.amber {{ background: #b45309; }}
  .step-tag.green {{ background: #15803d; }}
  textarea, input[type="text"], input[type="number"] {{
    width: 100%;
    padding: 10px 12px;
    border: 2px solid #cbd5e1;
    border-radius: 10px;
    font-size: 1rem;
    font-family: inherit;
    margin-top: 6px;
    min-height: var(--touch-min);
  }}
  button:focus-visible,
  .btn:focus-visible,
  .choice-card:focus-visible,
  .bug-line:focus-visible,
  .rule-chip:focus-visible,
  .predict-choice-btn:focus-visible,
  textarea:focus-visible,
  input:focus-visible {{
    outline: 3px solid var(--primary);
    outline-offset: 2px;
  }}
  .btn {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    min-height: var(--touch-min);
    background: var(--primary);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 0.95rem;
    font-weight: 800;
    font-family: inherit;
    cursor: pointer;
    margin-top: 10px;
  }}
  .btn:hover:not(:disabled) {{ filter: brightness(1.08); }}
  .btn.secondary {{ background: #475569; }}
  .btn.amber {{ background: #b45309; }}
  .btn.green {{ background: #15803d; }}
  .btn:disabled {{ opacity: 0.5; cursor: not-allowed; }}
  #hintBtn {{
    min-height: var(--touch-min);
    margin-top: 0;
    padding: 8px 14px;
    font-size: 0.88rem;
  }}
  .locked-panel {{
    opacity: 0.52;
    user-select: none;
    border-style: dashed;
    border-color: #64748b;
  }}
  .lock-banner {{
    display: flex;
    align-items: center;
    gap: 8px;
    background: #f1f5f9;
    border: 1.8px dashed #475569;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 12px;
    font-weight: 800;
    color: #1e293b;
    font-size: 0.92rem;
  }}
  .inline-nudge {{
    margin-top: 10px;
    padding: 10px 13px;
    border-radius: 10px;
    background: #fef3c7;
    border: 1.8px solid #d97706;
    color: #78350f;
    font-weight: 700;
    font-size: 0.92rem;
  }}
  .predict-choices {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 8px;
  }}
  .predict-choice-btn {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: var(--touch-min);
    padding: 10px 16px;
    border: 2px solid #94a3b8;
    border-radius: var(--pill-radius);
    background: #ffffff;
    color: var(--ink);
    font-family: inherit;
    font-size: 0.96rem;
    font-weight: 700;
    cursor: pointer;
    text-align: left;
  }}
  .predict-choice-btn:hover:not(:disabled) {{
    border-color: var(--primary);
    background: #f8fafc;
  }}
  .predict-choice-btn.selected {{
    border-color: var(--primary);
    background: var(--primary-bg);
    color: var(--primary-dark);
    box-shadow: 0 0 0 2px var(--primary-border);
  }}
  .predict-choice-btn:disabled {{
    opacity: 0.72;
    cursor: not-allowed;
  }}
  .hint-box {{
    margin-top: 12px;
    background: #f1f5f9;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 0.92rem;
  }}
  .option-grid {{ display: grid; gap: 12px; margin-top: 12px; }}
  .choice-card {{
    display: block;
    width: 100%;
    text-align: left;
    font-family: inherit;
    font-size: 0.98rem;
    color: var(--ink);
    min-height: var(--touch-min);
    border: 2px solid #cbd5e1;
    border-radius: var(--card-radius);
    padding: 12px 15px;
    cursor: pointer;
    transition: all 0.15s;
    background: #ffffff;
  }}
  .choice-card:hover {{ border-color: var(--primary); background: #f8fafc; }}
  .choice-card.selected {{ border-color: var(--primary); background: var(--primary-bg); }}
  .prompt-badge {{
    display: inline-block;
    font-size: 0.8rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    color: var(--primary-dark);
    background: var(--primary-bg);
    border: 1.5px solid var(--primary-border);
    border-radius: var(--pill-radius);
    padding: 2px 10px;
    margin-bottom: 5px;
  }}
  .bot-bubble {{
    margin-top: 8px;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.94rem;
    display: flex;
    align-items: flex-start;
    gap: 8px;
  }}
  .bot-yes {{ background: #fef3c7; border-left: 4px solid #d97706; }}
  .bot-truth {{ background: #dcfce7; border-left: 4px solid #15803d; }}
  .reveal-label-pill {{
    display: inline-block;
    margin-bottom: 6px;
    padding: 2px 10px;
    border-radius: var(--pill-radius);
    background: #ffffff;
    border: 1.5px solid currentColor;
    font-size: 0.82rem;
    font-weight: 800;
  }}
  .feedback {{
    margin-top: 12px;
    padding: 12px 14px;
    border-radius: 10px;
    font-weight: 700;
  }}
  .feedback.good {{ background: #dcfce7; color: #14532d; border: 1.5px solid #22c55e; }}
  .feedback.warn {{ background: #ffedd5; color: #7c2d12; border: 1.5px solid #fb923c; }}
  .rule-chip {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    min-height: var(--touch-min);
    padding: 8px 15px;
    margin: 5px 6px 5px 0;
    border-radius: var(--pill-radius);
    border: 2px solid #94a3b8;
    background: #ffffff;
    color: var(--ink);
    font-family: inherit;
    font-size: 0.94rem;
    font-weight: 700;
    cursor: pointer;
  }}
  .rule-chip.active {{
    background: var(--primary-bg);
    border-color: var(--primary);
    color: var(--primary-dark);
  }}
  .item-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 10px;
    margin-top: 12px;
  }}
  .item-tile {{
    border: 2px solid #cbd5e1;
    border-radius: var(--card-radius);
    padding: 10px 12px;
    background: #ffffff;
  }}
  .item-tile.pass {{ border-color: #15803d; background: #f0fdf4; }}
  .item-tile.fail {{ border-color: #b91c1c; background: #fef2f2; }}
  .bug-line {{
    width: 100%;
    text-align: left;
    font-family: inherit;
    font-size: 0.96rem;
    color: var(--ink);
    background: #ffffff;
    min-height: var(--touch-min);
    padding: 11px 13px;
    border: 2px solid #cbd5e1;
    border-radius: 10px;
    margin-bottom: 8px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }}
  .bug-line:hover:not(:disabled) {{ border-color: var(--primary); background: #f8fafc; }}
  .bug-line-body {{
    display: flex;
    align-items: flex-start;
    gap: 10px;
    flex: 1;
  }}
  .flag-pill {{
    display: none;
    align-items: center;
    gap: 5px;
    padding: 3px 9px;
    border-radius: var(--pill-radius);
    background: #7f1d1d;
    color: #ffffff;
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.4px;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .bug-line.flagged {{
    border-color: #b91c1c;
    border-left: 6px solid #7f1d1d;
    border-style: dashed;
    border-left-style: solid;
    background: #fef2f2;
  }}
  .bug-line.flagged .flag-pill {{
    display: inline-flex;
  }}
  .op-pill {{
    display: inline-block;
    padding: 1px 8px;
    border-radius: var(--pill-radius);
    background: var(--primary-bg);
    border: 1.5px solid var(--primary-border);
    color: var(--primary-dark);
    font-size: 0.8rem;
    font-weight: 800;
    margin-right: 6px;
  }}
  .trophy-card {{
    background: linear-gradient(135deg, #fffbeb 0%, #ede9fe 100%);
    border: 3px solid var(--primary);
    border-radius: var(--card-radius);
    padding: 20px;
    text-align: center;
  }}
  .print-reflection {{
    display: none;
    margin-top: 8px;
    min-height: 44px;
    border-bottom: 1.5px solid #334155;
    padding: 4px 2px;
    white-space: pre-wrap;
    color: #0f172a;
  }}
  .hidden {{ display: none !important; }}
  @media print {{
    body {{
      background: #ffffff !important;
      color: #0f172a !important;
      padding: 0.25in !important;
    }}
    .no-print,
    button,
    .btn,
    .motto,
    .hero {{
      display: none !important;
    }}
    .trophy-card {{
      background: #ffffff !important;
      border: 2.5px solid #0f172a !important;
      box-shadow: none !important;
      color: #0f172a !important;
      page-break-inside: avoid;
    }}
    .trophy-card h2 {{
      color: #0f172a !important;
    }}
    #foolMeBox {{
      display: none !important;
    }}
    .print-reflection {{
      display: block !important;
    }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div class="hero-left">
      {badge_svg}
      <div>
        <h1>{escape(title)}</h1>
        <p class="hero-sub">{escape(subject.upper())} &bull; Ages {escape(age_band)} &bull; Mode: {escape(mode.replace("_", " ").title())}</p>
      </div>
    </div>
    <div class="score-pill">
      <div style="font-size:0.74rem;text-transform:uppercase;color:#64748b;">Brain Score</div>
      <div id="scoreVal" style="font-size:1.35rem;">0</div>
    </div>
  </div>

  <div class="motto no-print">
    <span>Motto: &ldquo;{escape(motto)}&rdquo;</span>
    <span>1. Predict &rarr; 2. Reveal &rarr; 3. Outsmart!</span>
  </div>

  <div class="card no-print">
    <p style="margin:0;">{escape(intro)}</p>
  </div>

  <div id="gameRoot"></div>

  <div id="trophyRoot" class="hidden">
    <div class="trophy-card">
      <div>{trophy_svg}</div>
      <h2 style="margin:6px 0;color:var(--primary-dark);">I STUMPED THE AI! &mdash; TROPHY CARD</h2>
      <p id="trophySummary" style="font-weight:700;margin:6px 0 12px;"></p>
      <div style="text-align:left;background:#ffffff;border:1.5px solid #334155;border-radius:10px;padding:12px;">
        <strong>What clever trick could fool me next time, and how will I catch it?</strong>
        <textarea id="foolMeBox" rows="2" placeholder="Write your detective rule for next time..."></textarea>
        <div id="printReflection" class="print-reflection"></div>
      </div>
      <div class="no-print" style="margin-top:10px;display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
        <button type="button" class="btn green" onclick="window.print()">Print My Trophy Card</button>
        <button type="button" class="btn secondary" onclick="location.reload()">Play Again</button>
      </div>
    </div>
  </div>
</div>

<script>
const CFG = {config_json};
const ICONS = {icons_json};
let score = 0;
let roundIdx = 0;
let hintLevel = 0;

function addScore(pts) {{
  score += pts;
  document.getElementById("scoreVal").textContent = score;
}}

function esc(s) {{
  return String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

function showNudge(id, msg) {{
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
}}

function clearNudge(id) {{
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = "";
  el.classList.add("hidden");
}}

function shuffleCopy(arr) {{
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {{
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }}
  return copy;
}}

function renderLockBannerHtml() {{
  return `<div class="lock-banner" id="lockBanner">${{ICONS.lock}} <span>Locked until Step 1 Prediction is complete</span></div>`;
}}

function unlockArena(arenaId) {{
  const arena = document.getElementById(arenaId || "arenaCard");
  if (!arena) return;
  arena.classList.remove("locked-panel");
  arena.removeAttribute("inert");
  const banner = arena.querySelector(".lock-banner");
  if (banner) banner.classList.add("hidden");
}}

function renderPredictControlHtml(choices, placeholder) {{
  if (Array.isArray(choices) && choices.length > 0) {{
    const btns = choices.map((c, idx) =>
      `<button type="button" class="predict-choice-btn" data-choice-idx="${{idx}}" aria-pressed="false">${{esc(c)}}</button>`
    ).join("");
    return `<div class="predict-choices" id="predictChoices">${{btns}}</div>`;
  }}
  return `<textarea id="predInput" rows="2" placeholder="${{esc(placeholder)}}"></textarea>`;
}}

function wirePredictLock(choices, onUnlocked) {{
  let selectedChoice = null;
  const hasChoices = Array.isArray(choices) && choices.length > 0;
  if (hasChoices) {{
    document.querySelectorAll("#predictChoices .predict-choice-btn").forEach(btn => {{
      btn.onclick = () => {{
        document.querySelectorAll("#predictChoices .predict-choice-btn").forEach(b => {{
          b.classList.remove("selected");
          b.setAttribute("aria-pressed", "false");
        }});
        btn.classList.add("selected");
        btn.setAttribute("aria-pressed", "true");
        selectedChoice = btn.textContent;
        clearNudge("predictNudge");
      }};
    }});
  }} else {{
    const inp = document.getElementById("predInput");
    if (inp) inp.oninput = () => clearNudge("predictNudge");
  }}

  const lockBtn = document.getElementById("lockBtn");
  lockBtn.onclick = () => {{
    if (hasChoices) {{
      if (!selectedChoice) {{
        showNudge("predictNudge", "Tap one of the prediction choices first — your brain goes first!");
        return;
      }}
      document.querySelectorAll("#predictChoices .predict-choice-btn").forEach(b => b.disabled = true);
    }} else {{
      const inp = document.getElementById("predInput");
      if (!inp || inp.value.trim().length < 3) {{
        showNudge("predictNudge", "Write at least a few words for your prediction first — your brain goes first!");
        return;
      }}
      inp.disabled = true;
    }}
    clearNudge("predictNudge");
    lockBtn.disabled = true;
    unlockArena("arenaCard");
    if (typeof onUnlocked === "function") onUnlocked();
  }};
}}

function renderHintsHtml(hints) {{
  if (!hints || !hints.length) return "";
  return `
    <div class="hint-box no-print">
      <button type="button" class="btn secondary" id="hintBtn">Need a Hint? (0/${{hints.length}})</button>
      <div id="hintList" style="margin-top:8px;"></div>
    </div>`;
}}

function wireHints(hints) {{
  hintLevel = 0;
  const btn = document.getElementById("hintBtn");
  const list = document.getElementById("hintList");
  if (!btn || !hints || !hints.length) return;
  btn.onclick = () => {{
    if (hintLevel < hints.length) {{
      const p = document.createElement("div");
      p.style.marginBottom = "4px";
      p.textContent = hints[hintLevel];
      list.appendChild(p);
      hintLevel += 1;
      btn.textContent = hintLevel < hints.length
        ? `Show Next Hint (${{hintLevel}}/${{hints.length}})`
        : `All ${{hints.length}} Hints Shown`;
      if (hintLevel >= hints.length) btn.disabled = true;
    }}
  }};
}}

function finishGame(summaryText) {{
  document.getElementById("gameRoot").innerHTML = "";
  document.getElementById("trophySummary").textContent = summaryText;
  document.getElementById("trophyRoot").classList.remove("hidden");
  const box = document.getElementById("foolMeBox");
  const mirror = document.getElementById("printReflection");
  if (box && mirror) {{
    const sync = () => {{ mirror.textContent = box.value.trim(); }};
    box.addEventListener("input", sync);
    sync();
  }}
}}

/* ---- MODE 1: TRAP THE YES-BOT ---- */
function renderYesBotRound() {{
  const rounds = CFG.rounds || [];
  if (roundIdx >= rounds.length) {{
    return finishGame(`You completed all ${{rounds.length}} Yes-Bot rounds with ${{score}} Brain Points!`);
  }}
  const r = rounds[roundIdx];
  const predictChoices = r.predict_choices || CFG.predict_choices || null;
  const root = document.getElementById("gameRoot");
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First (Round ${{roundIdx + 1}} of ${{rounds.length}})</span>
      <h3 style="margin:4px 0 6px;">${{esc(r.topic)}}</h3>
      <p style="margin:0 0 6px;">${{esc(r.predict_question)}}</p>
      ${{renderPredictControlHtml(predictChoices, "Write your own brain guess before unlocking the bots...")}}
      <div class="inline-nudge hidden" id="predictNudge" role="status" aria-live="polite"></div>
      <button type="button" class="btn amber" id="lockBtn">Lock In My Prediction &amp; Unlock Bots</button>
    </div>
    <div class="card locked-panel" id="arenaCard" inert>
      ${{renderLockBannerHtml()}}
      <span class="step-tag">Step 2: Test the Bots &amp; Pick the Truth-Seeking Prompt</span>
      <p style="margin:4px 0;">Tap a prompt below to see how <strong>Yes-Bot</strong> vs. <strong>Truth-Seeker Bot</strong> react:</p>
      <div class="option-grid" id="promptChoices"></div>
      <div id="botOutput"></div>
      <div id="roundFeedback"></div>
      ${{renderHintsHtml(r.hints)}}
      <button type="button" class="btn green hidden" id="nextRoundBtn">Next Round &rarr;</button>
    </div>`;

  wireHints(r.hints);
  wirePredictLock(predictChoices);

  const container = document.getElementById("promptChoices");
  const shuffledPrompts = shuffleCopy(r.prompts || []);
  let roundSolved = false;
  shuffledPrompts.forEach((p, idx) => {{
    const letter = String.fromCharCode(65 + idx);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "choice-card";
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML = `<span class="prompt-badge">Prompt ${{letter}}</span><div style="margin-top:4px;">&ldquo;${{esc(p.text)}}&rdquo;</div>`;
    btn.onclick = () => {{
      document.querySelectorAll(".choice-card").forEach(el => {{
        el.classList.remove("selected");
        el.setAttribute("aria-pressed", "false");
      }});
      btn.classList.add("selected");
      btn.setAttribute("aria-pressed", "true");
      document.getElementById("botOutput").innerHTML = `
        <div class="bot-bubble bot-yes">${{ICONS.robot_mini}} <div><strong>${{esc(p.yes_bot_reply)}}</strong></div></div>
        <div class="bot-bubble bot-truth">${{ICONS.magnifier}} <div><strong>${{esc(p.truth_bot_reply)}}</strong></div></div>`;
      const fb = document.getElementById("roundFeedback");
      const labelHtml = p.label ? `<div class="reveal-label-pill">Revealed Type: ${{esc(p.label)}}</div>` : "";
      if (p.is_neutral) {{
        fb.className = "feedback good";
        fb.innerHTML = `${{labelHtml}}<div>${{ICONS.check_circle}} YES! ${{esc(p.explanation)}}</div>`;
        if (!roundSolved) {{
          addScore(10);
          roundSolved = true;
          document.getElementById("nextRoundBtn").classList.remove("hidden");
        }}
      }} else {{
        fb.className = "feedback warn";
        fb.innerHTML = `${{labelHtml}}<div>${{ICONS.warning_triangle}} Aha! You trapped Yes-Bot! ${{esc(p.explanation)}} Now test the neutral prompt to earn your points!</div>`;
      }}
    }};
    container.appendChild(btn);
  }});

  document.getElementById("nextRoundBtn").onclick = () => {{
    roundIdx += 1;
    renderYesBotRound();
  }};
}}

/* ---- MODE 2: TRICK THE CLASSIFIER ---- */
function renderClassifier() {{
  const root = document.getElementById("gameRoot");
  const selectedRules = new Set();
  const predictChoices = CFG.predict_choices || null;
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First</span>
      <p style="margin:0 0 6px;">${{esc(CFG.predict_question)}}</p>
      ${{renderPredictControlHtml(predictChoices, "Which sneaky creature do you think will break a simple rule?")}}
      <div class="inline-nudge hidden" id="predictNudge" role="status" aria-live="polite"></div>
      <button type="button" class="btn amber" id="lockBtn">Lock Prediction &amp; Open Classifier Lab</button>
    </div>
    <div class="card locked-panel" id="arenaCard" inert>
      ${{renderLockBannerHtml()}}
      <span class="step-tag">Step 2: Build Your &ldquo;${{esc(CFG.target_category || "TARGET")}}&rdquo; Rule &amp; Unleash Edge Cases!</span>
      <p style="margin:4px 0;">Toggle the rules Bot-3PO must check (an item passes ONLY if it matches EVERY selected rule):</p>
      <div id="ruleList"></div>
      <div class="inline-nudge hidden" id="ruleNudge" role="status" aria-live="polite"></div>
      <button type="button" class="btn" id="runTestBtn">Unleash Edge Cases!</button>
      <div id="resultsSummary"></div>
      <div class="item-grid" id="itemResults"></div>
      ${{renderHintsHtml(CFG.hints)}}
      <button type="button" class="btn green hidden" id="finishClassBtn">Claim Classifier Trophy &rarr;</button>
    </div>`;

  wireHints(CFG.hints);
  wirePredictLock(predictChoices);

  const ruleList = document.getElementById("ruleList");
  (CFG.rules || []).forEach(rule => {{
    const btn = document.createElement("button");
    btn.className = "rule-chip";
    btn.type = "button";
    btn.setAttribute("aria-pressed", "false");
    btn.textContent = "+ " + rule.label;
    btn.onclick = () => {{
      clearNudge("ruleNudge");
      if (selectedRules.has(rule.id)) {{
        selectedRules.delete(rule.id);
        btn.classList.remove("active");
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = "+ " + rule.label;
      }} else {{
        selectedRules.add(rule.id);
        btn.classList.add("active");
        btn.setAttribute("aria-pressed", "true");
        btn.textContent = "✓ " + rule.label;
      }}
    }};
    ruleList.appendChild(btn);
  }});

  let perfected = false;
  document.getElementById("runTestBtn").onclick = () => {{
    if (selectedRules.size === 0) {{
      showNudge("ruleNudge", "Pick at least 1 rule for Bot-3PO before unleashing the edge cases!");
      return;
    }}
    clearNudge("ruleNudge");
    const grid = document.getElementById("itemResults");
    grid.innerHTML = "";
    let correct = 0;
    const items = CFG.test_items || [];
    items.forEach(item => {{
      const traits = new Set(item.traits || []);
      const predicted = [...selectedRules].every(r => traits.has(r));
      const isRight = predicted === Boolean(item.is_target);
      if (isRight) correct += 1;
      const tile = document.createElement("div");
      tile.className = "item-tile " + (isRight ? "pass" : "fail");
      const itemGlyph = item.emoji ? esc(item.emoji) : ICONS.magnifier;
      const statusHtml = isRight
        ? `${{ICONS.check_circle}} <strong>CORRECT</strong>`
        : `${{ICONS.warning_triangle}} <strong>FOOLED!</strong>`;
      tile.innerHTML = `
        <div style="font-size:1.2rem;">${{itemGlyph}} <strong>${{esc(item.name)}}</strong></div>
        <div style="font-size:0.86rem;margin:4px 0;">Bot-3PO said: <strong>${{esc(predicted ? CFG.target_category : "NOT " + CFG.target_category)}}</strong>
        (${{statusHtml}})</div>
        <div style="font-size:0.84rem;color:#475569;">${{esc(item.note)}}</div>`;
      grid.appendChild(tile);
    }});
    const summary = document.getElementById("resultsSummary");
    if (correct === items.length) {{
      summary.className = "feedback good";
      summary.innerHTML = `${{ICONS.check_circle}} PERFECT ${{correct}}/${{items.length}}! Your rule handled every evil edge case!`;
      if (!perfected) {{ addScore(25); perfected = true; }}
      document.getElementById("finishClassBtn").classList.remove("hidden");
    }} else {{
      summary.className = "feedback warn";
      summary.innerHTML = `${{ICONS.warning_triangle}} Score: ${{correct}}/${{items.length}} &mdash; Edge cases broke your rule! Tweak your checkboxes and test again!`;
    }}
  }};

  document.getElementById("finishClassBtn").onclick = () => {{
    finishGame(`Classifier Master! You engineered a 100%-accurate rule with ${{score}} Brain Points!`);
  }};
}}

/* ---- MODE 3: SPOT THE BUG ARENA ---- */
function renderSpotBug() {{
  const rounds = CFG.rounds || [];
  if (roundIdx >= rounds.length) {{
    return finishGame(`You completed all ${{rounds.length}} Bug Hunt rounds with ${{score}} Brain Points!`);
  }}
  const r = rounds[roundIdx];
  const lines = r.ai_lines || r.lines || [];
  const rawBugs = Array.isArray(r.bug_lines) ? r.bug_lines : (Array.isArray(r.bug_indices) ? r.bug_indices : []);
  const truthBugs = new Set(rawBugs);
  const flagged = new Set();
  let roundSolved = false;
  const predictChoices = r.predict_choices || CFG.predict_choices || null;
  const root = document.getElementById("gameRoot");
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First (Round ${{roundIdx + 1}} of ${{rounds.length}})</span>
      ${{r.topic ? `<h3 style="margin:4px 0 6px;">${{esc(r.topic)}}</h3>` : ""}}
      <p style="margin:0 0 6px;">${{esc(r.predict_question)}}</p>
      ${{renderPredictControlHtml(predictChoices, "Write your prediction before reading Bot-3PO...")}}
      <div class="inline-nudge hidden" id="predictNudge" role="status" aria-live="polite"></div>
      <button type="button" class="btn amber" id="lockBtn">Lock Prediction &amp; Reveal Bot-3PO</button>
    </div>
    <div class="card locked-panel" id="arenaCard" inert>
      ${{renderLockBannerHtml()}}
      <span class="step-tag">Step 2: Tap Any Buggy Lines &mdash; OR Call a Zero-Error Wildcard!</span>
      <div id="linesBox" style="margin-top:10px;"></div>
      <div class="inline-nudge hidden" id="bugNudge" role="status" aria-live="polite"></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <button type="button" class="btn" id="submitBugsBtn">Submit Flagged Lines</button>
        <button type="button" class="btn green" id="wildcardBtn">${{ICONS.shield_check}} No Bugs &mdash; Zero-Error Wildcard!</button>
      </div>
      <div id="bugFeedback"></div>
      ${{renderHintsHtml(r.hints)}}
      <button type="button" class="btn green hidden" id="nextBugBtn">Next Round &rarr;</button>
    </div>`;

  wireHints(r.hints);
  wirePredictLock(predictChoices);

  const linesBox = document.getElementById("linesBox");
  lines.forEach((line, i) => {{
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "bug-line";
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML = `
      <span class="bug-line-body"><strong>[${{i + 1}}]</strong> <span>${{esc(line)}}</span></span>
      <span class="flag-pill">${{ICONS.flag_bug}} FLAGGED</span>`;
    btn.onclick = () => {{
      if (roundSolved) return;
      clearNudge("bugNudge");
      if (flagged.has(i)) {{
        flagged.delete(i);
        btn.classList.remove("flagged");
        btn.setAttribute("aria-pressed", "false");
      }} else {{
        flagged.add(i);
        btn.classList.add("flagged");
        btn.setAttribute("aria-pressed", "true");
      }}
    }};
    linesBox.appendChild(btn);
  }});

  function evaluate(calledWildcard) {{
    if (roundSolved) return;
    clearNudge("bugNudge");
    if (!calledWildcard && flagged.size === 0) {{
      showNudge("bugNudge", "Tap at least one suspect line first, or click 'No Bugs — Zero-Error Wildcard!' if every line is true!");
      return;
    }}
    const fb = document.getElementById("bugFeedback");
    const exactMatch = calledWildcard
      ? truthBugs.size === 0
      : (flagged.size === truthBugs.size && [...flagged].every(x => truthBugs.has(x)));
    if (exactMatch) {{
      roundSolved = true;
      addScore(15);
      document.getElementById("submitBugsBtn").disabled = true;
      document.getElementById("wildcardBtn").disabled = true;
      document.querySelectorAll(".bug-line").forEach(el => el.disabled = true);
      fb.className = "feedback good";
      fb.innerHTML = `${{ICONS.check_circle}} BULLSEYE! ${{esc(r.explanation || "Great verification!")}}`;
      document.getElementById("nextBugBtn").classList.remove("hidden");
    }} else {{
      fb.className = "feedback warn";
      fb.innerHTML = `${{ICONS.warning_triangle}} Not quite yet! Re-check each line carefully (or peek at a hint) and try again.`;
    }}
  }}
  document.getElementById("submitBugsBtn").onclick = () => evaluate(false);
  document.getElementById("wildcardBtn").onclick = () => evaluate(true);
  document.getElementById("nextBugBtn").onclick = () => {{ roundIdx += 1; renderSpotBug(); }};
}}

/* ---- MODE 4: FERMI WILD-GUESS DUEL ---- */
function renderFermi() {{
  const steps = CFG.steps || [];
  const root = document.getElementById("gameRoot");
  const opLabels = {{ mul: "× Multiply", div: "÷ Divide", add: "+ Add", sub: "− Subtract" }};
  const inputsHtml = steps.map((s, i) => {{
    const op = (s.op || "mul").toLowerCase();
    const opBadge = i === 0
      ? `<span class="op-pill">Start</span>`
      : `<span class="op-pill">${{opLabels[op] || "× Multiply"}}</span>`;
    return `
      <div style="margin-bottom:10px;">
        <label for="fermi_${{i}}">${{opBadge}}<strong>Step ${{i + 1}}: ${{esc(s.label)}}</strong> (${{esc(s.unit || "")}})</label>
        <input type="number" id="fermi_${{i}}" placeholder="Your wild-guess number..." min="0.01" step="any" />
      </div>`;
  }}).join("");

  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Build Your Own Fermi Tree (No AI Allowed Yet!)</span>
      <h3 style="margin:4px 0 8px;">${{esc(CFG.question || "Fermi Wild Guess Challenge")}}</h3>
      ${{inputsHtml}}
      <div id="liveEst" style="font-weight:800;color:var(--primary-dark);margin-top:6px;">Your Live Estimate: &mdash;</div>
      <div class="inline-nudge hidden" id="fermiNudge" role="status" aria-live="polite"></div>
      <button type="button" class="btn amber" id="lockFermiBtn">Lock In My Wild Guess &amp; Compare With Bot-3PO</button>
      ${{renderHintsHtml(CFG.hints)}}
    </div>
    <div class="card hidden" id="compareCard">
      <span class="step-tag green">Step 2: Side-by-Side Reasoning Comparison</span>
      <div id="compareBody"></div>
      <button type="button" class="btn green" id="finishFermiBtn">Claim Estimation Trophy &rarr;</button>
    </div>`;

  wireHints(CFG.hints);

  function computeUserEstimate() {{
    if (!steps.length) return null;
    let acc = null;
    for (let i = 0; i < steps.length; i++) {{
      const v = parseFloat(document.getElementById(`fermi_${{i}}`).value);
      if (!Number.isFinite(v) || v <= 0) return null;
      if (i === 0) {{
        acc = v;
      }} else {{
        const op = (steps[i].op || "mul").toLowerCase();
        if (op === "div") acc = acc / v;
        else if (op === "add") acc = acc + v;
        else if (op === "sub") acc = acc - v;
        else acc = acc * v;
      }}
    }}
    if (!Number.isFinite(acc)) return null;
    return acc >= 10 ? Math.round(acc) : Math.round(acc * 10) / 10;
  }}

  steps.forEach((_, i) => {{
    document.getElementById(`fermi_${{i}}`).oninput = () => {{
      clearNudge("fermiNudge");
      const est = computeUserEstimate();
      document.getElementById("liveEst").textContent = est !== null
        ? `Your Live Estimate: ~${{est.toLocaleString()}}`
        : "Your Live Estimate: —";
    }};
  }});

  let fermiScored = false;
  const lockFermiBtn = document.getElementById("lockFermiBtn");
  lockFermiBtn.onclick = () => {{
    if (fermiScored) return;
    const userEst = computeUserEstimate();
    if (userEst === null) {{
      showNudge("fermiNudge", "Fill in every step with a positive number first — your brain goes first!");
      return;
    }}
    clearNudge("fermiNudge");
    fermiScored = true;
    lockFermiBtn.disabled = true;
    steps.forEach((_, i) => {{ document.getElementById(`fermi_${{i}}`).disabled = true; }});
    addScore(20);
    const botVal = Number(CFG.bot_guess ?? CFG.bot_estimate ?? 0);
    const trueEstHtml = CFG.true_estimate !== undefined && CFG.true_estimate !== null
      ? `<p><strong>Reference Check Estimate:</strong> ~${{Number(CFG.true_estimate).toLocaleString()}}</p>`
      : "";
    document.getElementById("compareCard").classList.remove("hidden");
    document.getElementById("compareBody").innerHTML = `
      <p><strong>Your Brain's Estimate:</strong> ~${{userEst.toLocaleString()}}</p>
      <p><strong>Bot-3PO's Estimate:</strong> ~${{botVal.toLocaleString()}}</p>
      ${{trueEstHtml}}
      <p><strong>Bot-3PO's Reasoning:</strong> ${{esc(CFG.bot_reasoning || CFG.explanation || "")}}</p>
      <p style="color:#15803d;font-weight:700;">${{ICONS.check_circle}} In Fermi puzzles, being within 2x&ndash;5x using pure logic is a huge win!</p>`;
  }};
  document.getElementById("finishFermiBtn").onclick = () => {{
    finishGame(`Fermi Thinker! You built a first-principles estimate and earned ${{score}} Brain Points!`);
  }};
}}

if (CFG.game_mode === "trap_yes_bot") renderYesBotRound();
else if (CFG.game_mode === "trick_classifier") renderClassifier();
else if (CFG.game_mode === "spot_the_bug") renderSpotBug();
else if (CFG.game_mode === "fermi_duel") renderFermi();
</script>
</body>
</html>
"""


def build_reality_lab_pdf_html(cfg: dict) -> str:
    lab = cfg.get("reality_lab", {})
    age_band = lab.get("age_band") or cfg.get("age_band", "9-11")
    grade_style = GRADE_STYLE_MAP.get(age_band, "standard")
    midline = bool(GRADE_PRESETS[grade_style]["primary_midline"])
    subject = cfg.get("subject", "science").lower()
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["science"])
    theme = cfg.get("theme", "science")
    badge_svg = get_badge_svg(theme)

    raw_trials = list(lab.get("trials", ["Trial 1", "Trial 2", "Trial 3"]))
    if grade_style == "primary":
        trials = raw_trials[:2]
        row_h = 58
        hyp_lines = 1
        verdict_lines = 1
        col_headers = ("Test Trial", "What I Observed", "Surprise / Clue")
        show_cell_guide = True
        show_conf_bar = False
    elif grade_style == "upper":
        trials = raw_trials[:3]
        row_h = 42
        hyp_lines = 2
        verdict_lines = 2
        col_headers = ("Test Trial", "Measurement &amp; Data", "Pattern or Variable")
        show_cell_guide = False
        show_conf_bar = True
    else:
        trials = raw_trials[:3]
        row_h = 44
        hyp_lines = 2
        verdict_lines = 2
        col_headers = ("Test Trial", "What I Observed", "Surprise / Clue")
        show_cell_guide = True
        show_conf_bar = False

    guide_inner = '<div class="cell-guide"></div>' if show_cell_guide else ""
    materials_html = "".join(f"<li>{escape(m)}</li>" for m in lab.get("materials", []))
    trials_rows = "".join(
        f"<tr><td class='trial-label'>{escape(t)}</td>"
        f"<td class='write-cell'>{guide_inner}</td>"
        f"<td class='write-cell'>{guide_inner}</td></tr>"
        for t in trials
    )

    confidence_html = ""
    if show_conf_bar:
        confidence_html = """
      <div class="confidence-bar">
        <span>Hypothesis Confidence (Circle 1&ndash;5):</span>
        <span class="conf-cells">
          <span>Low</span>
          <span class="conf-cell">1</span>
          <span class="conf-cell">2</span>
          <span class="conf-cell">3</span>
          <span class="conf-cell">4</span>
          <span class="conf-cell">5</span>
          <span>High</span>
        </span>
      </div>"""

    takeaway_text = (lab.get("science_takeaway") or "").strip()
    takeaway_html = ""
    if takeaway_text:
        takeaway_html = f"""
  <div class="takeaway-strip">
    <div class="takeaway-inner">
      <div class="takeaway-title">FLIP TO CHECK &mdash; PARENT / SCIENTIST TAKEAWAY</div>
      <div class="takeaway-body">{escape(takeaway_text)}</div>
    </div>
  </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>{escape(lab.get("title", "Screen-to-World Reality Lab"))}</title>
<style>
{base_print_css(grade_style, accent)}
  @page {{
    size: letter portrait;
    margin: 0.38in 0.46in;
  }}
  .header {{
    padding: 7px 12px;
    margin-bottom: 7px;
  }}
  .card {{
    margin-bottom: 7px;
  }}
  .card-header {{
    padding: 4px 10px;
  }}
  .card-body {{
    padding: 5px 10px 6px 10px;
  }}
  .sig-row {{
    margin-top: 5px;
  }}
  .footer {{
    margin-top: 3px;
  }}
  .bot-box {{
    display: flex;
    align-items: flex-start;
    gap: 8px;
    background: #fef3c7;
    border: 1.6px solid #b45309;
    border-left: 4.5px solid #b45309;
    border-radius: var(--card-radius);
    padding: 5px 10px;
    margin-bottom: 7px;
    font-size: 8.8pt;
    color: #78350f;
    line-height: 1.34;
  }}
  .mat-list {{ margin: 1px 0 3px 18px; padding: 0; font-size: 8.6pt; }}
  .mat-list li {{ margin-bottom: 1px; }}
  .data-table {{ width: 100%; border-collapse: collapse; font-size: 8.6pt; margin-top: 2px; }}
  .data-table th {{
    background: var(--accent-bg);
    border: 1.3px solid #475569;
    padding: 4px 7px;
    text-align: left;
    color: var(--accent-dark);
    font-weight: 800;
  }}
  .data-table td {{
    border: 1.3px solid #64748b;
    padding: 4px 7px;
    height: {row_h}px;
    vertical-align: top;
  }}
  .data-table td.trial-label {{
    font-weight: 700;
    color: #0f172a;
  }}
  .data-table td.write-cell {{
    padding: 0 6px;
  }}
  .cell-guide {{
    width: 100%;
    height: {row_h // 2}px;
    border-bottom: 1px dashed #cbd5e1;
  }}
  .verdict-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    font-weight: 700;
    font-size: 8.8pt;
    margin-bottom: 3px;
  }}
  .verdict-choice {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .takeaway-strip {{
    margin-top: 5px;
    border: 1.4px dashed #475569;
    border-radius: 6px;
    background: #f8fafc;
    padding: 4px 9px;
  }}
  .takeaway-inner {{
    transform: rotate(180deg);
    text-align: left;
    font-size: 7.6pt;
    line-height: 1.3;
    color: #334155;
  }}
  .takeaway-title {{
    font-weight: 800;
    letter-spacing: 0.35px;
    color: #0f172a;
    margin-bottom: 1.5px;
  }}
  .takeaway-body {{
    font-weight: 500;
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {badge_svg}
      <div>
        <h1 class="title">{escape(lab.get("title", "SCREEN-TO-WORLD REALITY LAB"))}</h1>
        <p class="subtitle">AI Has No Hands &mdash; Test Bot-3PO in Real Life! <span class="nowrap">&bull; Ages {escape(age_band)}</span></p>
      </div>
    </div>
    <div class="header-meta">
      <div><strong>Scientist:</strong> <span class="meta-blank"></span></div>
      <div><strong>Date:</strong> <span class="meta-blank short"></span></div>
    </div>
  </div>

  <div class="bot-box">
    {UI_ICONS_SVG["robot_mini"]}
    <div><strong>BOT-3PO'S BOLD PREDICTION:</strong> {escape(lab.get("bot_prediction", ""))}</div>
  </div>

  <div class="card">
    <div class="card-header teal">
      <div class="card-title"><span class="step-badge teal">1</span> LAB KIT &amp; SAFETY</div>
      <div class="card-tag">Kitchen / Living Room</div>
    </div>
    <div class="card-body">
      <ul class="mat-list">{materials_html}</ul>
      <div class="callout-safety">
        {UI_ICONS_SVG["warning_triangle"]}
        <div><strong>Safety Note:</strong> {escape(lab.get("safety_note", "Check with an adult before starting!"))}</div>
      </div>
    </div>
  </div>

  <div class="card predict-card">
    <div class="card-header amber">
      <div class="card-title"><span class="step-badge amber">2</span> STOP! MY HYPOTHESIS FIRST</div>
      <div class="card-tag">Before Touching Materials</div>
    </div>
    <div class="card-body" style="background:#fffdf4;">
      <p class="prompt">{escape(lab.get("predict_prompt", "What do YOU predict will happen, and why?"))}</p>
      {lines_html(hyp_lines, midline, compact=True)}
      {confidence_html}
    </div>
  </div>

  <div class="card">
    <div class="card-header">
      <div class="card-title"><span class="step-badge">3</span> REAL-WORLD TEST LOG</div>
      <div class="card-tag">Record What Actually Happened</div>
    </div>
    <div class="card-body">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:36%;">{col_headers[0]}</th>
            <th style="width:34%;">{col_headers[1]}</th>
            <th style="width:30%;">{col_headers[2]}</th>
          </tr>
        </thead>
        <tbody>{trials_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="card" style="margin-bottom:0;">
    <div class="card-header green">
      <div class="card-title"><span class="step-badge green">4</span> FINAL VERDICT &amp; 60-SECOND DEFENSE</div>
      <div class="card-tag">Reality Wins!</div>
    </div>
    <div class="card-body">
      <div class="verdict-row">
        <span class="verdict-choice"><span class="checkbox-box"></span>Bot-3PO was RIGHT!</span>
        <span class="verdict-choice"><span class="checkbox-box"></span>REAL-WORLD SCIENCE STUMPED BOT-3PO!</span>
      </div>
      <p class="prompt">Explain WHY your experiment turned out this way:</p>
      {lines_html(verdict_lines, midline, compact=True)}
      <div class="sig-row">
        <div class="sig-field"><span>Explained to Adult:</span><span class="sig-line"></span></div>
        <div class="sig-field"><span>Parent / Coach Initials:</span><span class="sig-line"></span></div>
      </div>
    </div>
  </div>
  {takeaway_html}
  <div class="footer">1-Page Screen-to-World Reality Lab &bull; Kids AI Skill Suite</div>
</div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate interactive HTML5 kids AI mini-game + optional Reality Lab PDF.")
    parser.add_argument("--config", required=True, help="Path to lab game JSON config.")
    parser.add_argument("--output", required=True, help="Output path for standalone HTML5 game.")
    parser.add_argument("--lab-card-pdf", help="Optional output path for 1-page Screen-to-World Reality Lab PDF.")
    parser.add_argument(
        "--strict-readability",
        action="store_true",
        default=False,
        help="Exit 1 if student-facing text is outside the Flesch-Kincaid target range for age_band.",
    )
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    report = compute_lab_readability(cfg)
    print(json.dumps({"readability": report}, indent=2))

    if args.strict_readability and not report["passed"]:
        print(
            f"ERROR: Readability FK grade {report['fk_grade']} is outside target range "
            f"{report['target_range']} for age band {report['age_band']}.",
            file=sys.stderr,
        )
        return 1

    html_out = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(html_out), exist_ok=True)
    with open(html_out, "w", encoding="utf-8") as fh:
        fh.write(build_game_html(cfg))
    print(f"Generated interactive lab game: {html_out}")

    if args.lab_card_pdf:
        if "reality_lab" not in cfg:
            print("WARNING: --lab-card-pdf requested, but config has no 'reality_lab' section.", file=sys.stderr)
            return 1
        pdf_out = os.path.abspath(args.lab_card_pdf)
        render_html_to_pdf(build_reality_lab_pdf_html(cfg), pdf_out)
        print(f"Generated Screen-to-World Reality Lab card: {pdf_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
