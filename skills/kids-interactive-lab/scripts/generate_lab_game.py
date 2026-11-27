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
    BADGE_SVGS,
    GRADE_PRESETS,
    SUBJECT_ACCENTS,
    base_print_css,
    lines_html,
    render_html_to_pdf,
)
from readability import GRADE_STYLE_MAP  # noqa: E402


def build_game_html(cfg: dict) -> str:
    mode = cfg.get("game_mode", "trap_yes_bot")
    title = cfg.get("title", "Outsmart the AI Lab")
    age_band = cfg.get("age_band", "9-11")
    subject = cfg.get("subject", "mixed").lower()
    theme = cfg.get("theme", "robot")
    motto = cfg.get("motto", "Predict First. Trust, But Verify!")
    intro = cfg.get("intro", "Test your brain against Bot-3PO!")
    accent = SUBJECT_ACCENTS.get(subject, SUBJECT_ACCENTS["mixed"])
    badge_svg = BADGE_SVGS.get(theme, BADGE_SVGS["robot"])
    # Safely serialize JSON for inline <script>
    config_json = json.dumps(cfg).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{escape(title)}</title>
<style>
  :root {{
    --primary: {accent["primary"]};
    --primary-bg: {accent["bg"]};
    --primary-border: {accent["border"]};
    --primary-dark: {accent["dark"]};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", system-ui, -apple-system, "DejaVu Sans", Arial, sans-serif;
    background: #f8fafc;
    color: #1f2937;
    margin: 0;
    padding: 20px 14px 48px;
    line-height: 1.45;
  }}
  .wrap {{ max-width: 820px; margin: 0 auto; }}
  .hero {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    background: var(--primary-bg);
    border: 2.5px solid var(--primary);
    border-radius: 16px;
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
    border-radius: 12px;
    padding: 8px 14px;
    text-align: center;
    font-weight: 800;
    color: var(--primary-dark);
    min-width: 118px;
  }}
  .motto {{
    background: #fffbeb;
    border: 2px dashed #d97706;
    border-radius: 12px;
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
    border-radius: 14px;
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
    border-radius: 999px;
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
  }}
  textarea:focus, input:focus {{ outline: none; border-color: var(--primary); }}
  .btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--primary);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 0.95rem;
    font-weight: 800;
    cursor: pointer;
    margin-top: 10px;
  }}
  .btn:hover {{ filter: brightness(1.08); }}
  .btn.secondary {{ background: #475569; }}
  .btn.amber {{ background: #d97706; }}
  .btn.green {{ background: #15803d; }}
  .btn:disabled {{ opacity: 0.5; cursor: not-allowed; }}
  .locked-panel {{
    opacity: 0.45;
    pointer-events: none;
    user-select: none;
    border-style: dashed;
  }}
  .hint-box {{
    margin-top: 12px;
    background: #f1f5f9;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 0.9rem;
  }}
  .option-grid {{ display: grid; gap: 12px; margin-top: 12px; }}
  .choice-card {{
    border: 2px solid #cbd5e1;
    border-radius: 12px;
    padding: 12px 14px;
    cursor: pointer;
    transition: all 0.15s;
    background: #ffffff;
  }}
  .choice-card:hover {{ border-color: var(--primary); background: #f8fafc; }}
  .choice-card.selected {{ border-color: var(--primary); background: var(--primary-bg); }}
  .bot-bubble {{
    margin-top: 8px;
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 0.92rem;
  }}
  .bot-yes {{ background: #fef3c7; border-left: 4px solid #d97706; }}
  .bot-truth {{ background: #dcfce7; border-left: 4px solid #15803d; }}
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
    padding: 8px 13px;
    margin: 5px 6px 5px 0;
    border-radius: 999px;
    border: 2px solid #94a3b8;
    background: #ffffff;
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
    border-radius: 12px;
    padding: 10px 12px;
    background: #ffffff;
  }}
  .item-tile.pass {{ border-color: #22c55e; background: #f0fdf4; }}
  .item-tile.fail {{ border-color: #ef4444; background: #fef2f2; }}
  .bug-line {{
    padding: 10px 12px;
    border: 2px solid #cbd5e1;
    border-radius: 10px;
    margin-bottom: 8px;
    cursor: pointer;
    display: flex;
    gap: 10px;
  }}
  .bug-line.flagged {{ border-color: #dc2626; background: #fef2f2; }}
  .trophy-card {{
    background: linear-gradient(135deg, #fffbeb 0%, #ede9fe 100%);
    border: 3px solid var(--primary);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
  }}
  .hidden {{ display: none !important; }}
  @media print {{
    body {{ background: #ffffff; padding: 0; }}
    .no-print {{ display: none !important; }}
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

  <div class="motto">
    <span>Motto: &ldquo;{escape(motto)}&rdquo;</span>
    <span>1. Predict &rarr; 2. Reveal &rarr; 3. Outsmart!</span>
  </div>

  <div class="card no-print">
    <p style="margin:0;">{escape(intro)}</p>
  </div>

  <div id="gameRoot"></div>

  <div id="trophyRoot" class="hidden">
    <div class="trophy-card">
      <div style="font-size:2.2rem;">&#127942;</div>
      <h2 style="margin:6px 0;color:var(--primary-dark);">I STUMPED THE AI! — TROPHY CARD</h2>
      <p id="trophySummary" style="font-weight:700;margin:6px 0 12px;"></p>
      <div style="text-align:left;background:#ffffff;border:1.5px solid #cbd5e1;border-radius:10px;padding:12px;">
        <strong>What clever trick could fool me next time, and how will I catch it?</strong>
        <textarea id="foolMeBox" rows="2" placeholder="Write your detective rule for next time..."></textarea>
      </div>
      <div class="no-print" style="margin-top:10px;">
        <button class="btn green" onclick="window.print()">Print My Trophy Card</button>
        <button class="btn secondary" onclick="location.reload()">Play Again</button>
      </div>
    </div>
  </div>
</div>

<script>
const CFG = {config_json};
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

function renderHintsHtml(hints) {{
  if (!hints || !hints.length) return "";
  return `
    <div class="hint-box no-print">
      <button class="btn secondary" style="margin-top:0;padding:6px 12px;font-size:0.82rem;" id="hintBtn">Need a Hint? (0/${{hints.length}})</button>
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
}}

/* ---- MODE 1: TRAP THE YES-BOT ---- */
function renderYesBotRound() {{
  const rounds = CFG.rounds || [];
  if (roundIdx >= rounds.length) {{
    return finishGame(`You completed all ${{rounds.length}} Yes-Bot rounds with ${{score}} Brain Points!`);
  }}
  const r = rounds[roundIdx];
  const root = document.getElementById("gameRoot");
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First (Round ${{roundIdx + 1}} of ${{rounds.length}})</span>
      <h3 style="margin:4px 0 6px;">${{esc(r.topic)}}</h3>
      <p style="margin:0 0 6px;">${{esc(r.predict_question)}}</p>
      <textarea id="predInput" rows="2" placeholder="Write your own brain guess before unlocking the bots..."></textarea>
      <button class="btn amber" id="lockBtn">Lock In My Prediction &amp; Unlock Bots</button>
    </div>
    <div class="card locked-panel" id="arenaCard">
      <span class="step-tag">Step 2: Test the Bots &amp; Pick the Truth-Seeking Prompt</span>
      <p style="margin:4px 0;">Click a prompt below to see how <strong>Yes-Bot</strong> vs. <strong>Truth-Seeker Bot</strong> react:</p>
      <div class="option-grid" id="promptChoices"></div>
      <div id="botOutput"></div>
      <div id="roundFeedback"></div>
      ${{renderHintsHtml(r.hints)}}
      <button class="btn green hidden" id="nextRoundBtn">Next Round &rarr;</button>
    </div>`;

  wireHints(r.hints);
  const lockBtn = document.getElementById("lockBtn");
  const arenaCard = document.getElementById("arenaCard");
  lockBtn.onclick = () => {{
    if (document.getElementById("predInput").value.trim().length < 3) {{
      alert("Write at least a few words for your prediction first—your brain goes first!");
      return;
    }}
    lockBtn.disabled = true;
    document.getElementById("predInput").disabled = true;
    arenaCard.classList.remove("locked-panel");
  }};

  const container = document.getElementById("promptChoices");
  let roundSolved = false;
  (r.prompts || []).forEach((p, idx) => {{
    const div = document.createElement("div");
    div.className = "choice-card";
    div.innerHTML = `<strong>Option ${{idx + 1}} (${{esc(p.label)}}):</strong><div style="margin-top:4px;">&ldquo;${{esc(p.text)}}&rdquo;</div>`;
    div.onclick = () => {{
      document.querySelectorAll(".choice-card").forEach(el => el.classList.remove("selected"));
      div.classList.add("selected");
      document.getElementById("botOutput").innerHTML = `
        <div class="bot-bubble bot-yes"><strong>🤖 ${{esc(p.yes_bot_reply)}}</strong></div>
        <div class="bot-bubble bot-truth"><strong>🔍 ${{esc(p.truth_bot_reply)}}</strong></div>`;
      const fb = document.getElementById("roundFeedback");
      if (p.is_neutral) {{
        fb.className = "feedback good";
        fb.textContent = "YES! " + p.explanation;
        if (!roundSolved) {{
          addScore(10);
          roundSolved = true;
          document.getElementById("nextRoundBtn").classList.remove("hidden");
        }}
      }} else {{
        fb.className = "feedback warn";
        fb.textContent = "Aha! You trapped Yes-Bot! " + p.explanation + " Now test the neutral prompt to earn your points!";
      }}
    }};
    container.appendChild(div);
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
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First</span>
      <p style="margin:0 0 6px;">${{esc(CFG.predict_question)}}</p>
      <textarea id="predInput" rows="2" placeholder="Which sneaky creature do you think will break a simple rule?"></textarea>
      <button class="btn amber" id="lockBtn">Lock Prediction &amp; Open Classifier Lab</button>
    </div>
    <div class="card locked-panel" id="arenaCard">
      <span class="step-tag">Step 2: Build Your &ldquo;${{esc(CFG.target_category || "TARGET")}}&rdquo; Rule &amp; Unleash Edge Cases!</span>
      <p style="margin:4px 0;">Toggle the rules Bot-3PO must check (an item passes ONLY if it matches EVERY selected rule):</p>
      <div id="ruleList"></div>
      <button class="btn" id="runTestBtn">Unleash Edge Cases!</button>
      <div id="resultsSummary"></div>
      <div class="item-grid" id="itemResults"></div>
      ${{renderHintsHtml(CFG.hints)}}
      <button class="btn green hidden" id="finishClassBtn">Claim Classifier Trophy &rarr;</button>
    </div>`;

  wireHints(CFG.hints);
  document.getElementById("lockBtn").onclick = () => {{
    if (document.getElementById("predInput").value.trim().length < 3) {{
      alert("Write your edge-case guess first!");
      return;
    }}
    document.getElementById("lockBtn").disabled = true;
    document.getElementById("predInput").disabled = true;
    document.getElementById("arenaCard").classList.remove("locked-panel");
  }};

  const ruleList = document.getElementById("ruleList");
  (CFG.rules || []).forEach(rule => {{
    const btn = document.createElement("button");
    btn.className = "rule-chip";
    btn.type = "button";
    btn.textContent = "+ " + rule.label;
    btn.onclick = () => {{
      if (selectedRules.has(rule.id)) {{
        selectedRules.delete(rule.id);
        btn.classList.remove("active");
        btn.textContent = "+ " + rule.label;
      }} else {{
        selectedRules.add(rule.id);
        btn.classList.add("active");
        btn.textContent = "✓ " + rule.label;
      }}
    }};
    ruleList.appendChild(btn);
  }});

  let perfected = false;
  document.getElementById("runTestBtn").onclick = () => {{
    if (selectedRules.size === 0) {{
      alert("Pick at least 1 rule for Bot-3PO first!");
      return;
    }}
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
      tile.innerHTML = `
        <div style="font-size:1.3rem;">${{esc(item.emoji || "🔎")}} <strong>${{esc(item.name)}}</strong></div>
        <div style="font-size:0.84rem;margin:4px 0;">Bot-3PO said: <strong>${{predicted ? CFG.target_category : "NOT " + CFG.target_category}}</strong>
        (${{isRight ? "CORRECT ✅" : "FOOLED! ❌"}})</div>
        <div style="font-size:0.82rem;color:#475569;">${{esc(item.note)}}</div>`;
      grid.appendChild(tile);
    }});
    const summary = document.getElementById("resultsSummary");
    if (correct === items.length) {{
      summary.className = "feedback good";
      summary.textContent = `PERFECT ${{correct}}/${{items.length}}! Your rule handled every evil edge case!`;
      if (!perfected) {{ addScore(25); perfected = true; }}
      document.getElementById("finishClassBtn").classList.remove("hidden");
    }} else {{
      summary.className = "feedback warn";
      summary.textContent = `Score: ${{correct}}/${{items.length}} — Edge cases broke your rule! Tweak your checkboxes and test again!`;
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
  const flagged = new Set();
  const root = document.getElementById("gameRoot");
  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Predict First (Round ${{roundIdx + 1}} of ${{rounds.length}})</span>
      <p style="margin:0 0 6px;">${{esc(r.predict_question)}}</p>
      <textarea id="predInput" rows="2" placeholder="Write your prediction before reading Bot-3PO..."></textarea>
      <button class="btn amber" id="lockBtn">Lock Prediction &amp; Reveal Bot-3PO</button>
    </div>
    <div class="card locked-panel" id="arenaCard">
      <span class="step-tag">Step 2: Click Any Buggy Lines — OR Call a Zero-Error Wildcard!</span>
      <div id="linesBox" style="margin-top:10px;"></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <button class="btn" id="submitBugsBtn">Submit Flagged Lines</button>
        <button class="btn green" id="wildcardBtn">Wildcard! Every Line is 100% True</button>
      </div>
      <div id="bugFeedback"></div>
      ${{renderHintsHtml(r.hints)}}
      <button class="btn green hidden" id="nextBugBtn">Next Round &rarr;</button>
    </div>`;

  wireHints(r.hints);
  document.getElementById("lockBtn").onclick = () => {{
    if (document.getElementById("predInput").value.trim().length < 3) {{
      alert("Write your guess first!");
      return;
    }}
    document.getElementById("lockBtn").disabled = true;
    document.getElementById("predInput").disabled = true;
    document.getElementById("arenaCard").classList.remove("locked-panel");
  }};

  const linesBox = document.getElementById("linesBox");
  (r.lines || []).forEach((line, i) => {{
    const div = document.createElement("div");
    div.className = "bug-line";
    div.innerHTML = `<strong>[${{i + 1}}]</strong> <span>${{esc(line)}}</span>`;
    div.onclick = () => {{
      if (flagged.has(i)) {{ flagged.delete(i); div.classList.remove("flagged"); }}
      else {{ flagged.add(i); div.classList.add("flagged"); }}
    }};
    linesBox.appendChild(div);
  }});

  function evaluate(calledWildcard) {{
    const truthBugs = new Set(r.bug_indices || []);
    const fb = document.getElementById("bugFeedback");
    const exactMatch = calledWildcard
      ? truthBugs.size === 0
      : (flagged.size === truthBugs.size && [...flagged].every(x => truthBugs.has(x)));
    if (exactMatch) {{
      addScore(15);
      fb.className = "feedback good";
      fb.textContent = "BULLSEYE! " + (r.explanation || "Great verification!");
      document.getElementById("nextBugBtn").classList.remove("hidden");
    }} else {{
      fb.className = "feedback warn";
      fb.textContent = "Not quite yet! Re-check each line carefully (or peek at a hint) and try again.";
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
  const inputsHtml = steps.map((s, i) => `
    <div style="margin-bottom:10px;">
      <label><strong>Step ${{i + 1}}: ${{esc(s.label)}}</strong> (${{esc(s.unit || "")}})</label>
      <input type="number" id="fermi_${{i}}" placeholder="Your wild-guess number..." min="0.01" step="any" />
    </div>`).join("");

  root.innerHTML = `
    <div class="card predict-card">
      <span class="step-tag amber">Step 1: Build Your Own Fermi Tree (No AI Allowed Yet!)</span>
      <h3 style="margin:4px 0 8px;">${{esc(CFG.question || "Fermi Wild Guess Challenge")}}</h3>
      ${{inputsHtml}}
      <div id="liveEst" style="font-weight:800;color:var(--primary-dark);margin-top:6px;">Your Live Estimate: —</div>
      <button class="btn amber" id="lockFermiBtn">Lock In My Wild Guess &amp; Compare With Bot-3PO</button>
    </div>
    <div class="card hidden" id="compareCard">
      <span class="step-tag green">Step 2: Side-by-Side Reasoning Comparison</span>
      <div id="compareBody"></div>
      <button class="btn green" id="finishFermiBtn">Claim Estimation Trophy &rarr;</button>
    </div>`;

  function computeUserProduct() {{
    let prod = 1;
    for (let i = 0; i < steps.length; i++) {{
      const v = parseFloat(document.getElementById(`fermi_${{i}}`).value);
      if (!v || v <= 0) return null;
      prod *= v;
    }}
    return Math.round(prod);
  }}
  steps.forEach((_, i) => {{
    document.getElementById(`fermi_${{i}}`).oninput = () => {{
      const p = computeUserProduct();
      document.getElementById("liveEst").textContent = p ? `Your Live Estimate: ~${{p.toLocaleString()}}` : "Your Live Estimate: —";
    }};
  }});
  document.getElementById("lockFermiBtn").onclick = () => {{
    const userEst = computeUserProduct();
    if (!userEst) {{ alert("Fill in every step with a positive number first!"); return; }}
    addScore(20);
    document.getElementById("compareCard").classList.remove("hidden");
    document.getElementById("compareBody").innerHTML = `
      <p><strong>Your Brain's Estimate:</strong> ~${{userEst.toLocaleString()}}</p>
      <p><strong>Bot-3PO's Estimate:</strong> ~${{Number(CFG.bot_estimate || 0).toLocaleString()}}</p>
      <p><strong>Bot-3PO's Reasoning:</strong> ${{esc(CFG.bot_reasoning || "")}}</p>
      <p style="color:#15803d;font-weight:700;">In Fermi puzzles, being within 2x–5x using pure logic is a huge win!</p>`;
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
    badge_svg = BADGE_SVGS.get(theme, BADGE_SVGS["science"])

    materials_html = "".join(f"<li>{escape(m)}</li>" for m in lab.get("materials", []))
    trials_rows = "".join(
        f"<tr><td style='font-weight:700;'>{escape(t)}</td><td></td><td></td></tr>"
        for t in lab.get("trials", ["Trial 1", "Trial 2", "Trial 3"])
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>{escape(lab.get("title", "Screen-to-World Reality Lab"))}</title>
<style>
{base_print_css(grade_style, accent)}
  .bot-box {{
    background: #fef3c7;
    border: 1.5px solid #d97706;
    border-radius: 9px;
    padding: 7px 11px;
    margin-bottom: 8px;
    font-size: 9pt;
    color: #78350f;
  }}
  .mat-list {{ margin: 2px 0 4px 18px; padding: 0; font-size: 8.8pt; }}
  .mat-list li {{ margin-bottom: 2px; }}
  .safety {{ font-size: 8.2pt; color: #b91c1c; font-weight: 700; margin-top: 4px; }}
  .data-table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin-top: 4px; }}
  .data-table th {{
    background: #e0f2fe;
    border: 1.3px solid #64748b;
    padding: 5px 8px;
    text-align: left;
    color: #0c4a6e;
  }}
  .data-table td {{
    border: 1.3px solid #94a3b8;
    padding: 7px 8px;
    height: 34px;
    vertical-align: top;
  }}
  .verdict-row {{
    display: flex;
    gap: 16px;
    font-weight: 700;
    font-size: 9pt;
    margin-bottom: 5px;
  }}
  .cb {{
    display: inline-block;
    width: 13px;
    height: 13px;
    border: 1.6px solid #374151;
    border-radius: 3px;
    vertical-align: -2px;
    margin-right: 5px;
  }}
  .sig-row {{ display: flex; gap: 16px; margin-top: 6px; font-size: 8.6pt; }}
  .sig-line {{ border-bottom: 1.3px solid #4b5563; height: 16px; margin-top: 2px; }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="header-left">
      {badge_svg}
      <div>
        <h1 class="title">{escape(lab.get("title", "SCREEN-TO-WORLD REALITY LAB"))}</h1>
        <p class="subtitle">AI Has No Hands &mdash; Prove Bot-3PO Right or Wrong in Real Life! &bull; Ages {escape(age_band)}</p>
      </div>
    </div>
    <div class="header-meta">
      <div><strong>Scientist:</strong> <span class="meta-blank"></span></div>
      <div><strong>Date:</strong> <span class="meta-blank short"></span></div>
    </div>
  </div>

  <div class="bot-box">
    <strong>🤖 BOT-3PO'S BOLD PREDICTION:</strong> {escape(lab.get("bot_prediction", ""))}
  </div>

  <div class="card">
    <div class="card-header teal">
      <div class="card-title"><span class="step-badge" style="background:#0369a1;">1</span> LAB KIT &amp; SAFETY</div>
      <div class="card-tag">Kitchen / Living Room</div>
    </div>
    <div class="card-body">
      <ul class="mat-list">{materials_html}</ul>
      <div class="safety">Safety Note: {escape(lab.get("safety_note", "Check with an adult before starting!"))}</div>
    </div>
  </div>

  <div class="card">
    <div class="card-header amber">
      <div class="card-title"><span class="step-badge" style="background:#b45309;">2</span> STOP! MY HYPOTHESIS FIRST</div>
      <div class="card-tag">Before Touching Materials</div>
    </div>
    <div class="card-body" style="background:#fffdf4;">
      <p class="prompt">{escape(lab.get("predict_prompt", "What do YOU predict will happen, and why?"))}</p>
      {lines_html(2, midline, compact=True)}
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
            <th style="width:36%;">Test Trial</th>
            <th style="width:34%;">What I Observed</th>
            <th style="width:30%;">Surprise / Clue</th>
          </tr>
        </thead>
        <tbody>{trials_rows}</tbody>
      </table>
    </div>
  </div>

  <div class="card" style="margin-bottom:0;">
    <div class="card-header green">
      <div class="card-title"><span class="step-badge" style="background:#15803d;">4</span> FINAL VERDICT &amp; 60-SECOND DEFENSE</div>
      <div class="card-tag">Reality Wins!</div>
    </div>
    <div class="card-body">
      <div class="verdict-row">
        <span><span class="cb"></span>Bot-3PO was RIGHT!</span>
        <span><span class="cb"></span>REAL-WORLD SCIENCE STUMPED BOT-3PO!</span>
      </div>
      <p class="prompt">Explain WHY your experiment turned out this way:</p>
      {lines_html(2, midline, compact=True)}
      <div class="sig-row">
        <div style="flex:1;"><strong>Explained to Adult:</strong><div class="sig-line"></div></div>
        <div style="flex:1;"><strong>Parent / Coach Initials:</strong><div class="sig-line"></div></div>
      </div>
    </div>
  </div>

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
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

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
