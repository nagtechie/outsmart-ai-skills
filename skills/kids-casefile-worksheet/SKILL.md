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
- **Age Band (`age_band`)**: `6-8` (primary dotted lines), `9-11` (standard lines, default), or `12-14` (upper tighter lines).
- **Subject (`subject`)**: `science`, `math`, `technology`, `communication`, `logic`, `systems`, or `mixed` (4-subject interleaved Boss Mission).
- **Theme (`theme`)**: Pick from `detective`, `robot`, `science`, `math`, `space`, `ocean`, `dino`, or `wildcard`.
- **Case Number (`case_number`)**: Sequential episode number (e.g., `1`, `2`, `5`).
- **Calibration Mode (`zero_error_wildcard`)**: Set `true` roughly 1 in 5 missions so Bot-3PO's report is **100% accurate** (ideally featuring a counterintuitive true fact) and kids practice genuine verification instead of knee-jerk skepticism.

Consult [curriculum-tracks.md](./references/curriculum-tracks.md) for age-aligned concepts and [error-taxonomy.md](./references/error-taxonomy.md) when designing planted flaws or Zero-Error Wildcards.

### 2. Author the Case File JSON Config

Follow the schema shown in [case01_science_oceans.json](./examples/case01_science_oceans.json) (planted flaws) and [case02_math_zero_error.json](./examples/case02_math_zero_error.json) (Zero-Error Wildcard).

**Pedagogical Rules (Non-Negotiable):**
1. **Predict-First Slot Comes Before AI Text:** Always put `predict_first_prompt` in Card 1 before `ai_output_paragraphs` in Card 2.
2. **Numbered AI Lines/Steps:** Keep `ai_output_paragraphs` to 4–6 concise numbered items so kids can circle and cite exact line numbers (`Line 3`).
3. **Never Spoil the Wildcard on the Student Sheet:** Even when `zero_error_wildcard` is `true`, the student worksheet uses the exact same neutral warning (*"Careful! Bot-3PO often slips up—or might be 100% right!"*). Only the Parent Answer Key reveals the wildcard status.
4. **3-Tier Upside-Down Hints:** Provide exactly 3 short hints (`[Nudge, Analogy, First Step]`). Never give away the final answer in the hints.
5. **Readability Gate:** Keep student text aligned to the target Flesch-Kincaid grade range (`6-8`: 0.0–3.8, `9-11`: 3.0–6.5, `12-14`: 5.5–9.5).

### 3. Generate PDFs & Validate Readability

Run [generate_casefile.py](./scripts/generate_casefile.py):

```bash
python3 skills/kids-casefile-worksheet/scripts/generate_casefile.py \
  --config /tmp/casefile_config.json \
  --output /path/to/Case01_Worksheet.pdf \
  --strict-readability
```

This creates:
- `/path/to/Case01_Worksheet.pdf` (Student 2-page Case File)
- `/path/to/Case01_Worksheet_ParentKey.pdf` (1-page Parent/Coach Answer Key & Discussion Guide; override path with `--key-output`)

If `--strict-readability` reports `above_band` or `below_band`, simplify or enrich the sentences in `warmup_concept`, `predict_first_prompt`, and `ai_output_paragraphs`, then re-run.

### 4. Visually Verify Exact Page Counts (Required)

Render both PDFs to PNGs and inspect them before delivering:

```bash
rm -f /tmp/cf_stu*.png /tmp/cf_key*.png && \
  pdftoppm -png -r 140 /path/to/Case01_Worksheet.pdf /tmp/cf_stu && \
  pdftoppm -png -r 140 /path/to/Case01_Worksheet_ParentKey.pdf /tmp/cf_key && \
  ls -la /tmp/cf_stu*.png /tmp/cf_key*.png
```

Confirm:
1. **Student PDF = EXACTLY 2 pages** (zero overflow onto Page 3).
2. **Parent Key PDF = EXACTLY 1 page** (zero overflow onto Page 2).
3. Shaded Predict-First box sits cleanly above Bot-3PO's report on Page 1.
4. Upside-down 3-Tier Hint Ladder sits cleanly at the bottom of Page 2 without clipping.

If any page overflows, tune `line_counts` in the JSON config (`predict`, `investigate`, `verify`, `fool_me`) or tighten paragraph length, re-run, and clean up temporary `/tmp/cf_*` files.
