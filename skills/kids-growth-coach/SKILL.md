---
name: kids-growth-coach
description: >-
  Manage a child's zero-PII local learning profile to power spaced error
  re-injection, every-4th-case cross-subject interleaving, ~1-in-5 Zero-Error
  Wildcard calibration scheduling, printable 1-page Growth Map & Trophy Wall
  PDFs, and screen-free unplugged family games (ages 6-14). Use when asked to
  track a child's AI-literacy progress, recommend the next mission/case file,
  print a rank badge tracker, or run unplugged AI games.
---

# Kids Growth Coach & Unplugged Playbook

Turn one-off activities into **compounding cognitive growth** over weeks and months, without ever storing personal data (nicknames and age bands only!).

## Plain-English Parent Intake (No CLI Jargon for Families!)

When a parent or teacher asks to track progress, log a mission, or print a Growth Map:
- Ask in warm, plain English for just **3 things**: the child's **nickname** (never full name/email/phone), **age band** (`6-8`, `9-11`, or `12-14`), and **favorite topics** (e.g., ocean, space, dinosaurs, robots).
- When logging a finished Case File or live sidekick session, translate the parent's everyday report (*"She caught the fake fact, missed the math slip, and explained it to Dad!"*) into the structured CLI flags below behind the scenes, never ask parents to type flag names or JSON schemas.

## Core Intelligence-Compounding Mechanics

1. **Spaced Error Re-injection (`>= 2` Case Spacing):** Logs which flaw classes a child missed (`factual_hallucination`, `arithmetic_slip`, `logic_leap`, `hidden_bias`, `edge_case_blindspot`, `logical_fallacy`, `sycophancy_cave`, or `zero_error_wildcard`) and quietly schedules them back into a future mission after **at least 1 full spacing case** (`next_case - missed_at_case >= 2`).
2. **4-Subject Interleaving:** Every 4th Case File (`case_number % 4 == 0`) triggers a `"mixed"` **Boss Mission** blending multiple tracks so the child must *select* a thinking strategy rather than run on autopilot.
3. **Zero-Error Wildcard Calibration (~1 in 5 Cases):** Roughly 1 in 5 missions schedules a `zero_error_wildcard: true` sheet so the child calibrates honest verification instead of blind cynicism. Logging `--zero-error-missed` records `"zero_error_wildcard"` into spaced re-injection AND resets the non-wildcard streak (`zero_error_attempted: true`) so failed wildcards never trigger back-to-back wildcards.
4. **Unified 5-Rank Ladder (Zero-Case Start = `Rookie Detective`):**
   - **Rookie Detective:** Starting title (`0` missions completed)
   - **Bug Hunter:** Complete your 1st mission (`cases >= 1`)
   - **Fact Auditor:** Finish 3 missions & catch 3 flaws (`cases >= 3`, `caught >= 3`)
   - **Prompt Whisperer:** Finish 5 missions & catch 6 flaws (`cases >= 5`, `caught >= 6`)
   - **Myth Buster:** Pass a Zero-Error Wildcard & 6 missions (`cases >= 6`, `wildcards_passed >= 1`)
   - **Bot Boss:** Finish 8 missions, 1 Boss Mission (`mixed`) & teach 2× (`cases >= 8`, `boss_done`, `taught >= 2`)
5. **Printable 1-Page Growth Map & Trophy Wall (Season Paginated):** Exports an age-calibrated (`primary` 6–8, `standard` 9–11, `upper` 12–14) 1-page US Letter PDF featuring:
   - Single-line **GROWTH MAP & TROPHY WALL** header + **Season N** badge (`8` taller rows/season for ages `6-8`; `12` rows/season for ages `9-14`, auto-paginating `Cases 1–12`, `Cases 13–24`, etc.)
   - B&W-proof 5-rank vector medallion ladder (solid `✓ EARNED` vs dashed lock `LOCKED`)
   - Compact 4-pin **Live Sidekick Character Strip** (`alien_trainer`, `bug_squasher`, `clue_master`, `counter_puncher`)
   - Hand-writable **"I Stumped the AI!"** 4-slot Trophy Wall with faint internal writing rules.

## CLI Workflow ([growth_tracker.py](./scripts/growth_tracker.py))

All theme inputs are normalized via `normalize_theme()` to canonical singular slugs (`ocean`, `space`, `dino`, `robot`, `science`, `math`, `detective`).

### 1. Initialize a Zero-PII Kid Profile

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py init-profile \
  --profile kid-profiles/explorer.json \
  --nickname "CaptainNova" \
  --age-band 9-11 \
  --themes "ocean,space,dino"
```

### 2. Log a Completed Case File or Live Sidekick Session

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py log-case \
  --profile kid-profiles/explorer.json \
  --case-number 1 \
  --subject science \
  --theme ocean \
  --flaws-caught factual_hallucination \
  --flaws-missed logic_leap \
  --taught-someone \
  --sidekick-pin clue_master \
  --trophy "Caught Bot-3PO claiming anglerfish use solar panels!"
```

Optional wildcard and sidekick flags:
- `--zero-error-passed`: Marks a Zero-Error Wildcard passed (automatically sets `zero_error_attempted: true` and clears any pending `zero_error_wildcard` re-injection).
- `--zero-error-missed`: Marks a Zero-Error Wildcard missed (sets `zero_error_attempted: true` to reset the streak and appends `zero_error_wildcard` to `flaws_missed` for spaced re-injection).
- `--zero-error-attempted`: Explicitly marks a wildcard attempt even without pass/miss flags.
- `--sidekick-pin {alien_trainer,bug_squasher,clue_master,counter_puncher}`: Awards a live sidekick pin on the Growth Map strip.

### 3. Get the Next Smart Mission Recommendation

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py recommend-next \
  --profile kid-profiles/explorer.json
```

Pass the returned JSON (`next_case_number`, `subject`, `recommended_theme`, `zero_error_wildcard`, `reinject_flaw_type`, `difficulty`) directly into `kids-casefile-worksheet`, `kids-outsmart-sidekick`, or `kids-interactive-lab`.

### 4. Print & Visually QA the 1-Page Growth Map PDF

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py render-growth-map \
  --profile kid-profiles/explorer.json \
  --output output/CaptainNova_Growth_Map.pdf
```

Verify exact **1-page** layout AND **B&W grayscale print legibility** before handing off:

```bash
pdftoppm -png -r 140 output/CaptainNova_Growth_Map.pdf /tmp/gm_check && ls /tmp/gm_check*.png
pdftoppm -png -gray -r 140 output/CaptainNova_Growth_Map.pdf /tmp/gm_gray && ls /tmp/gm_gray*.png
```

Confirm strictly 1 PNG file is produced and that earned vs. locked rank medals, sidekick pins, and checkboxes remain visually unmistakable in grayscale.

## Screen-Free Unplugged Games (Ages 6–8 & Family Nights)

For zero-screen embodied play, read [references/unplugged-games.md](./references/unplugged-games.md) (*Human Training Data*, *Weight & Bias Walk* with 2-Player Tabletop Variant, *Prompt Telephone*, *Family Myth-Bust Night*, and *Two Truths & a Bot*).
