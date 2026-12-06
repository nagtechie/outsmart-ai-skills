---
name: kids-interactive-lab
description: >-
  Generate standalone, offline-playable single-file HTML5 mini-games and
  printable 1-page "Screen-to-World" Physical Reality Lab cards for kids' STEM
  and AI literacy. Supports four interactive game modes (trap_yes_bot,
  trick_classifier, spot_the_bug, fermi_duel) with Predict-First locked gates,
  3-tier hint ladders, and printable "I Stumped the AI!" trophy cards. Use when
  asked to build an interactive browser game, sycophancy lab, classifier
  edge-case playground, Fermi estimation duel, or hands-on reality-check card
  for children.
---

# Kids Interactive Lab & Reality Check Generator

Build joyful, zero-dependency, offline-friendly **HTML5 mini-games** that let kids actively test, trick, and outsmart simulated AI behaviors, plus optional printable **1-page Screen-to-World Physical Reality Lab Cards** where kids run real-world experiments to prove Bot-3PO right or wrong.

## Supported Interactive Game Modes

| `game_mode` | What Kids Do | Cognitive & AI Skill |
| :--- | :--- | :--- |
| `trap_yes_bot` | Predict first, then test shuffled neutral-titled buttons (`Prompt A`, `Prompt B`, `Prompt C` - labels hidden until post-click!) to see how a people-pleasing Yes-Bot vs. Truth-Seeker Bot react, and choose the neutral prompt. | Anti-flattery inquiry, neutral questioning, skepticism |
| `trick_classifier` | Toggle rule chips (e.g., `has_wings`, `lays_eggs`) to classify targets, then unleash edge cases (Penguin, Bat, Platypus) to break and refine their rules. | Algorithmic rules, edge cases, ML training limits |
| `spot_the_bug` | Lock in a prediction first, then tap suspect lines in `ai_lines` (colorblind-safe flag badge + dashed accent), or press **No Bugs - Zero-Error Wildcard!** when `bug_lines: []`. | Error analysis, calibrated trust |
| `fermi_duel` | Build a step-by-step estimation tree using per-step `"op"` (`"mul"`, `"div"`, `"add"`, `"sub"`) with a 3-tier hint ladder before comparing against `bot_guess` and `true_estimate`. | First-principles math, estimation intuition |

## Age-Band Pacing & Ergonomics

All interactive HTML5 games and 1-page Reality Lab PDFs pull unified tokens from `shared/design_tokens.py` (`base_web_tokens_css` & `base_print_css`) and Flesch-Kincaid gates from `shared/readability.py`:

| `age_band` | Target FK Grade | HTML5 Lab Ergonomics | 1-Page Reality Lab PDF Calibration |
| :--- | :--- | :--- | :--- |
| `6-8` | `0.0–2.8` | `52px` minimum touch targets, wide line-height (`1.48`), optional **`predict_choices`** large tap-to-predict pills instead of typing | **2 taller trial rows** (`58px`) with faint dashed writing guides, 1 primary-midline hypothesis line, 1 verdict line |
| `9-11` | `2.8–6.0` | `48px` touch targets, `1.42` line-height, short 1-sentence `predict_question` prompts | **3 trial rows** (`44px`) with faint midline guide, 2 hypothesis lines, 2 verdict lines |
| `12-14` | `5.5–9.0` | `48px` touch targets, Lab Journal crisp radii (`6px`), multi-step reasoning | **3 quantitative trial rows** (`42px`, headers `Test Trial` / `Measurement & Data` / `Pattern or Variable`), 2 hypothesis lines + 1–5 `.confidence-bar`, 2 verdict lines |

## Workflow

### 1. Author the Lab JSON Config

Reference all five canonical examples:
- [yes_bot_ocean_challenge.json](./examples/yes_bot_ocean_challenge.json) (`trap_yes_bot` + `reality_lab`)
- [yes_bot_dinosaur_challenge.json](./examples/yes_bot_dinosaur_challenge.json) (`trap_yes_bot` + `reality_lab`)
- [trick_classifier_animals.json](./examples/trick_classifier_animals.json) (`trick_classifier`)
- [spot_the_bug_space_station.json](./examples/spot_the_bug_space_station.json) (`spot_the_bug` with `ai_lines`, `bug_lines: []` Zero-Error Wildcard + `reality_lab`)
- [fermi_duel_pizza_party.json](./examples/fermi_duel_pizza_party.json) (`fermi_duel` with `"mul"` + `"div"` ops, 3-tier `hints`, `bot_guess`, `true_estimate` + `reality_lab`)

**Non-Negotiable Design Rules:**
1. **True Predict-First Lock:** Step 2 renders with the HTML `inert` attribute and a visible lock banner until Step 1 is locked in. For ages `6-8`, supply `predict_choices: ["Choice 1", "Choice 2", ...]` (round-level or top-level) to render tap-to-predict pills instead of forcing typing.
2. **No Answer Spoilers:** In `trap_yes_bot`, prompt options are shuffled per round and shown only as neutral `Prompt A` / `Prompt B` / `Prompt C` buttons; `p.label` is revealed exclusively in the post-click feedback panel.
3. **No Infinite Score Farming:** `spot_the_bug` and `fermi_duel` guard scoring with solved locks and disable submit controls once scored.
4. **Accessible & Inline Feedback:** Zero native `alert(...)` popups - all validation uses polite inline nudges (`role="status" aria-live="polite"`), semantic `<button type="button" aria-pressed="...">` controls, `:focus-visible` rings, vector `UI_ICONS_SVG` chrome, and colorblind-safe `FLAGGED` pill badges.
5. **3-Tier Hint Ladder:** Progressive reveal (`Hint 1 (Nudge)` → `Hint 2 (Analogy)` → `Hint 3 (First Step)`) wired across all 4 modes, never leak the final answer inside a hint.
6. **1-Sentence Predict Questions & Plain Language:** Keep `predict_question` crisp (1 sentence) and avoid heavy jargon like "sycophancy" in kid-facing copy.
7. **Low-Ink Trophy Card + Upside-Down Science Takeaway:** HTML Trophy Cards print cleanly on white paper with student reflection text; Reality Lab PDFs render `reality_lab.science_takeaway` in an upside-down `"FLIP TO CHECK - PARENT / SCIENTIST TAKEAWAY"` strip at the bottom of Page 1.

### 2. Generate the HTML Game (and Optional 1-Page Reality Lab PDF)

Run [generate_lab_game.py](./scripts/generate_lab_game.py) with `--strict-readability` to validate student-facing text against the target `age_band` (prints a JSON readability report to stdout; exits `1` on failure when `--strict-readability` is passed):

```bash
python3 skills/kids-interactive-lab/scripts/generate_lab_game.py \
  --config skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json \
  --output /path/to/Trap_The_Yes_Bot.html \
  --lab-card-pdf /path/to/Ocean_Reality_Lab_Card.pdf \
  --strict-readability
```

### 3. Verify Output (Color + B&W Grayscale QA)

- Open the `.html` file in a browser to verify Step 1 (`inert` lock banner unlocks cleanly), shuffled neutral `Prompt A`/`B` labels, inline nudges, 3-tier hints, and Print Preview of the Trophy Card.
- If `--lab-card-pdf` was generated, verify **EXACTLY 1 US Letter page** AND inspect **B&W grayscale legibility** with `pdftoppm`:

```bash
rm -f /tmp/lab_check*.png /tmp/lab_gray*.png && \
  pdftoppm -png -r 140 /path/to/Reality_Lab.pdf /tmp/lab_check && \
  pdftoppm -png -gray -r 140 /path/to/Reality_Lab.pdf /tmp/lab_gray && \
  ls -la /tmp/lab_check*.png /tmp/lab_gray*.png
```

Confirm:
1. Exactly 1 PNG page (`-1.png` only, zero Page 2 overflow) across `6-8`, `9-11`, and `12-14`.
2. In grayscale (`lab_gray-1.png`), safety callout borders, checkboxes, table writing guides, and the upside-down `FLIP TO CHECK` strip remain crisp and legible.

## K–8 Standards Alignment

| Framework | Standards Addressed |
| :--- | :--- |
| **AI4K12 Five Big Ideas** | **Big Idea 2 (Representation & Reasoning):** rule-based classifiers & edge cases (`trick_classifier`). **Big Idea 4 (Natural Interaction):** detecting people-pleasing bias in leading prompts (`trap_yes_bot`). **Big Idea 5 (Societal Impact):** calibrated trust & verification (`spot_the_bug`, Zero-Error Wildcards). |
| **NGSS Science & Engineering Practices** | **SEP 1 (Asking Questions):** neutral, non-leading inquiry. **SEP 3 (Planning & Carrying Out Investigations):** 1-page Screen-to-World Reality Labs. **SEP 7 (Engaging in Argument from Evidence):** 60-Second Verdict Defense & Bug Hunt verification. |
| **CCSS-M (Math Practice)** | **MP1 (Make Sense of Problems)** & **MP2 (Reason Abstractly and Quantitatively):** step-by-step Fermi estimation trees (`mul`, `div`, `add`, `sub`) and order-of-magnitude checks (`fermi_duel`). |
| **ISTE Student Standards** | **1.3 Knowledge Constructor** (evaluating accuracy of AI-generated claims) & **1.5 Computational Thinker** (decomposing classification rules and Fermi trees). |
