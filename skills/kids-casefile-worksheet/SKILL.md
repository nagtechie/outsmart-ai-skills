---
name: kids-casefile-worksheet
description: >-
  Generate crisp, printer-ready 2-page US Letter STEM & AI-literacy "Case File"
  worksheets plus a matching 1-page Parent/Coach Answer Key PDF. Uses the
  Predict -> Reveal -> Reconcile loop, serialized detective characters, intentional
  error-injection, Zero-Error Wildcard calibration missions, upside-down 3-tier
  hints, Flesch-Kincaid readability validation, and a 60-second Parent Defense box.
  Use when asked to create a printable kids AI literacy, science, math, technology,
  communication, logic, or systems thinking worksheet.
---

# Kids Case File Worksheet Generator

Create a serialized, screen-free **Detective Vera & Bot-3PO Case File** (2-page student PDF + 1-page Parent Answer Key PDF) designed to train authentic critical thinking and calibrated trust in AI.

## Workflow

### 1. Gather Context & Pick Defaults

Determine from the user (or from `kids-growth-coach` recommendations):
- **Age Band (`age_band`)**: `6-8` (`primary` dotted lines), `9-11` (`standard` lines, default), or `12-14` (`upper` Lab Journal layout).
- **Subject (`subject`)**: `science`, `math`, `technology`, `communication`, `logic`, `systems`, or `mixed` (4-subject interleaved Boss Mission).
- **Theme (`theme`)**: Pick ONLY from the 7 canonical subject/story badges: `detective`, `robot`, `science`, `math`, `space`, `ocean`, or `dino`.
  - **NEVER use `"wildcard"` as a `theme`!** Using a wildcard badge on the student worksheet spoils Zero-Error Wildcard calibration missions (the generator normalizes legacy `"wildcard"` values to `"detective"` as a safety net, but always choose a thematic badge like `"space"` or `"ocean"`).
- **Case Number (`case_number`)**: Sequential episode number (e.g., `1`, `3`, `4`, `5`).
- **Calibration Mode (`zero_error_wildcard`)**: Set `true` roughly 1 in 5 missions so Bot-3PO's report is **100% accurate** (ideally featuring a counterintuitive true fact) and kids practice genuine verification instead of knee-jerk skepticism.

Consult [curriculum-tracks.md](./references/curriculum-tracks.md) for age-aligned concepts, K–8 standards alignment, and pacing targets, and [error-taxonomy.md](./references/error-taxonomy.md) when designing planted flaws or Zero-Error Wildcards.

### 2. Age-Band Layout System

The generator automatically adapts ergonomics and cognitive scaffolding by `age_band`:
- **Ages 6–8 (`primary`):**
  - Page 1: Dotted-midline handwriting lines, optional `predict_choices` checkable pills (or a dashed `Sketch or Map Your Guess Here` box if omitted) + 1 primary line, and a scissor fold anti-peek divider above Bot-3PO's report.
  - Page 2: 2 full-height primary lines in Step 3, full-width Step 4 (`HOW I CHECKED THIS`) 2×2 verification checkboxes (0 writing lines), **Step 5 omitted** from the student sheet (moved to the Parent Key Discussion Questions), Parent Defense renumbered as **Step 5**, and `8.5pt` upside-down hints.
- **Ages 9–11 (`standard`):**
  - Page 1: Warm-Up Clue inset inside Step 1 (`STOP! MY PREDICTION FIRST`), automatic 56/44 split scratchpad (`My Answer & Steps` + `dot-grid-box`) for `math`, `science`, and `systems` (override with `predict_input_style`: `"split_scratchpad"` or `"lines"`), anti-peek fold divider, and numbered AI report.
  - Page 2: Prompt above verdict checkboxes + 4 full-height lines in Step 3, side-by-side Step 4 (`HOW I CHECKED THIS`, 2×2 checklist + 1 compact line) and Step 5 (`MY RULE FOR NEXT TIME`, sentence starter + 1 full line), Step 6 Parent Defense + badge progress stamp, and `8.2pt` upside-down hints.
- **Ages 12–14 (`upper` Lab Journal):**
  - Page 1: Lab Journal visual styling, Step 1 `HYPOTHESIS LOCK` with 56/44 split scratchpad + **1–10 Confidence Bar**, anti-peek fold divider, and Step 2 `AI OUTPUT UNDER AUDIT` with monospace `PROMPT > ...` box and zero-padded line numbers (`01`, `02`, ...).
  - Page 2: Step 3 `AUDIT VERDICT & EVIDENCE` (5 full-height lines), side-by-side Step 4 (`VERIFICATION METHOD`) and Step 5 (`CALIBRATION RULE`), dashed `STRETCH // BOSS EXTENSION` card (driven by `stretch_challenge`), Step 6 Parent Defense (`Defended To` / `Reviewer / Coach Initials`), and `8.0pt` upside-down hints.

### 3. Author the Case File JSON Config

Follow the schemas in:
- [case01_science_oceans.json](./examples/case01_science_oceans.json) (Ages 9–11 · Science · Planted Flaws)
- [case02_math_zero_error.json](./examples/case02_math_zero_error.json) (Ages 9–11 · Math · Zero-Error Wildcard)
- [case03_tech_6_8_robot_rules.json](./examples/case03_tech_6_8_robot_rules.json) (Ages 6–8 · Technology · Primary Choice Pills)
- [case04_systems_12_14_bias_audit.json](./examples/case04_systems_12_14_bias_audit.json) (Ages 12–14 · Systems · Lab Journal + Stretch Extension)

**Key Optional Config Fields:**
- `standards`: List of short K–8 standards tags rendered as compact pills on the Parent Answer Key (e.g., `["NGSS 4-LS1-1", "AI4K12 BI-3", "CCSS RI.4.8"]`).
- `parent_coaching_tip`: 1–2 concise coaching bullets rendered in the Parent Answer Key's `60-SECOND COACH PREP` box.
- `predict_choices`: List of 3–4 short choices for Ages 6–8 Step 1 choice pills.
- `predict_input_style`: Optional override (`"split_scratchpad"`, `"lines"`, or `"sketch"`).
- `stretch_challenge`: Prompt for the Ages 12–14 `STRETCH // BOSS EXTENSION` card.
- `grade_style`: Optional explicit preset (`"primary"`, `"standard"`, `"upper"`).
- `ai_character`: Optional AI character name override (defaults to `"Bot-3PO"` or parsed from `series_characters`).

**Pedagogical Rules (Non-Negotiable):**
1. **Predict-First Slot Comes Before AI Text:** Always lock Step 1 above the scissor anti-peek divider and Step 2's AI report.
2. **Numbered AI Lines/Steps:** Keep `ai_output_paragraphs` to 4–5 concise numbered items so kids can circle and cite exact line numbers (`Line 2`). Always refer to `"on Page 1"` (not `"above"`) in `investigation_prompt` since Step 3 sits on Page 2.
3. **Never Spoil the Wildcard on the Student Sheet:** Even when `zero_error_wildcard` is `true`, use a normal subject `theme` (never `"wildcard"`) and identical neutral headers. Only the Parent Answer Key reveals the wildcard status.
4. **3-Tier Upside-Down Hints Without Leaks:** Provide exactly 3 short hints (`Hint 1 (Nudge): ...`, `Hint 2 (Analogy): ...`, `Hint 3 (First Step): ...`). Never leak specific flawed line numbers in Hint 1 or give away the final fix in any hint.
5. **Expanded Readability Gate:** `compute_readability_report` checks `title`, `warmup_concept`/`mission_brief`, `predict_first_prompt`, `ai_prompt_shown`, `ai_output_paragraphs`, `investigation_prompt`, `verify_prompt`, `fool_me_next_prompt`, `parent_defense_prompt`, and `hints` against exact Flesch-Kincaid bands:
   - `6-8`: **0.0–2.8**
   - `9-11`: **2.8–6.0**
   - `12-14`: **5.5–9.0**
6. **No Em-Dashes (` - `) in Generated PDFs:** Never use ` - ` anywhere in Case File JSON text, titles, headers, hints, or Answer Keys. Use normal periods, commas, colons, or parentheses so the printed sheets look natural and human-written.

### 4. Generate PDFs & Validate Readability

Run [generate_casefile.py](./scripts/generate_casefile.py):

```bash
python3 skills/kids-casefile-worksheet/scripts/generate_casefile.py \
  --config /tmp/casefile_config.json \
  --output /path/to/Case01_Worksheet.pdf \
  --strict-readability
```

This creates:
- `/path/to/Case01_Worksheet.pdf` (Student 2-page Case File)
- `/path/to/Case01_Worksheet_ParentKey.pdf` (1-page Parent/Coach Answer Key, Standards Strip, 60-Second Coach Prep & Discussion Guide; override path with `--key-output`)

If `--strict-readability` reports `above_band` or `below_band`, simplify or enrich the student-facing text blocks and hints, then re-run.

### 5. Visually Verify Exact Page Counts & B&W Print Contrast (Required)

Render both PDFs to color PNGs **and** grayscale (`-gray`) PNGs to confirm exact page counts and B&W printer legibility:

```bash
rm -f /tmp/cf_stu*.png /tmp/cf_key*.png /tmp/cf_gray*.png && \
  pdftoppm -png -r 140 /path/to/Case01_Worksheet.pdf /tmp/cf_stu && \
  pdftoppm -png -r 140 /path/to/Case01_Worksheet_ParentKey.pdf /tmp/cf_key && \
  pdftoppm -png -gray -r 120 /path/to/Case01_Worksheet.pdf /tmp/cf_gray_stu && \
  pdftoppm -png -gray -r 120 /path/to/Case01_Worksheet_ParentKey.pdf /tmp/cf_gray_key && \
  ls -la /tmp/cf_stu*.png /tmp/cf_key*.png /tmp/cf_gray*.png
```

Confirm:
1. **Student PDF = EXACTLY 2 pages** (zero overflow onto Page 3).
2. **Parent Key PDF = EXACTLY 1 page** (zero overflow onto Page 2).
3. `Page 2 of 2` pill and `Ages X–Y` never wrap awkwardly.
4. Step 1 dashed border + stop icon, scissor fold divider, Step 2 dark header, and Parent Key wildcard vs. planted-flaw banners remain unmistakably distinct in `-gray` B&W renders.
5. Upside-down 3-Tier Hint Ladder sits cleanly at the bottom of Page 2 without clipping.

If any page overflows, tune `line_counts` in the JSON config (`predict`, `investigate`, `verify`, `fool_me`) or tighten paragraph length, re-run, and clean up temporary `/tmp/cf_*` files.
