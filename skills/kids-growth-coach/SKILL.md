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

Turn one-off activities into **compounding cognitive growth** over weeks and months—without ever storing personal data (nicknames and age bands only!).

## Core Intelligence-Compounding Mechanics

1. **Spaced Error Re-injection:** Logs which flaw classes a child missed (`factual_hallucination`, `arithmetic_slip`, `logic_leap`, `hidden_bias`, `edge_case_blindspot`, `logical_fallacy`, `sycophancy_cave`) and quietly schedules them back into a future mission after at least 1 spacing case.
2. **4-Subject Interleaving:** Every 4th Case File (`case_number % 4 == 0`) triggers a `"mixed"` **Boss Mission** blending multiple tracks so the child must *select* a thinking strategy rather than run on autopilot.
3. **Zero-Error Wildcard Calibration:** Roughly 1 in 5 missions (`case_number % 5 == 0`) schedules a `zero_error_wildcard: true` sheet so the child calibrates honest verification instead of blind cynicism.
4. **Printable Growth Map & Trophy Wall:** Exports a 1-page US Letter PDF with the 5-rank ladder (*Bug Hunter → Fact Auditor → Prompt Whisperer → Myth Buster → Bot Boss*), 12-case checkable mission log (`Verified / Caught / Taught`), and a hand-writable **"I Stumped the AI!"** wall.

## CLI Workflow ([growth_tracker.py](./scripts/growth_tracker.py))

### 1. Initialize a Zero-PII Kid Profile

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py init-profile \
  --profile kid-profiles/explorer.json \
  --nickname "CaptainNova" \
  --age-band 9-11 \
  --themes "space,oceans,dinosaurs"
```

### 2. Log a Completed Case File or Live Session

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py log-case \
  --profile kid-profiles/explorer.json \
  --case-number 1 \
  --subject science \
  --theme oceans \
  --flaws-caught factual_hallucination \
  --flaws-missed logic_leap \
  --taught-someone \
  --trophy "Caught Bot-3PO claiming anglerfish use solar panels!"
```

### 3. Get the Next Smart Mission Recommendation

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py recommend-next \
  --profile kid-profiles/explorer.json
```

Pass the returned JSON (`next_case_number`, `subject`, `recommended_theme`, `zero_error_wildcard`, `reinject_flaw_type`, `difficulty`) directly into `kids-casefile-worksheet`, `kids-outsmart-sidekick`, or `kids-interactive-lab`.

### 4. Print the 1-Page Growth Map & Trophy Wall PDF

```bash
python3 skills/kids-growth-coach/scripts/growth_tracker.py render-growth-map \
  --profile kid-profiles/explorer.json \
  --output output/CaptainNova_Growth_Map.pdf
```

Verify exact **1-page** print layout using `pdftoppm -png -r 140 <pdf> /tmp/gm_check && ls /tmp/gm_check*.png`.

## Screen-Free Unplugged Games (Ages 6–8 & Family Nights)

For zero-screen embodied play, read [references/unplugged-games.md](./references/unplugged-games.md) (*Human Training Data*, *Weight & Bias Walk*, *Prompt Telephone*, *Family Myth-Bust Night*, and *Two Truths & a Bot*).
