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

Build joyful, zero-dependency, offline-friendly **HTML5 mini-games** that let kids actively test, trick, and outsmart simulated AI behaviors—plus optional printable **1-page Screen-to-World Physical Reality Lab Cards** where kids run real-world experiments to prove Bot-3PO right or wrong.

## Supported Interactive Game Modes

| `game_mode` | What Kids Do | Cognitive & AI Skill |
| :--- | :--- | :--- |
| `trap_yes_bot` | Predict how a flattering "Yes-Bot" reacts to leading vs. neutral questions, watch sycophancy happen live, then pick the truth-seeking question. | Anti-sycophancy, neutral inquiry, skepticism |
| `trick_classifier` | Toggle rule checkboxes (e.g., `has_wings`, `lays_eggs`) to classify animals, then unleash "evil edge cases" (Penguin, Bat, Platypus) to break and refine their rules. | Algorithmic rules, edge cases, ML training limits |
| `spot_the_bug` | Lock in a prediction first, then click suspect lines in Bot-3PO's report—or call a **Zero-Error Wildcard** when every line is true! | Error analysis, calibrated trust |
| `fermi_duel` | Build a step-by-step "Wild Guess" estimation tree (live-calculated!) before revealing Bot-3PO's reasoning chain for side-by-side comparison. | First-principles math, estimation intuition |

## Workflow

### 1. Author the Lab JSON Config

See [yes_bot_ocean_challenge.json](./examples/yes_bot_ocean_challenge.json) (`trap_yes_bot` + `reality_lab`) and [trick_classifier_animals.json](./examples/trick_classifier_animals.json) (`trick_classifier`).

Every game enforces:
1. **Predict-First Gate:** Interactive reveal buttons remain locked until the child enters or selects their prediction.
2. **3-Tier Hint Ladder:** Progressive reveal (Nudge → Analogy → First Step) without spoiling the final answer.
3. **Zero-PII & Offline Safe:** Runs completely locally in any browser with zero network calls or accounts.
4. **Printable Trophy Card:** End screen includes a **"What Would Fool Me Next Time?"** reflection box and a `"Print My Trophy Card"` button.

### 2. Generate the HTML Game (and Optional 1-Page Reality Lab PDF)

Run [generate_lab_game.py](./scripts/generate_lab_game.py):

```bash
python3 skills/kids-interactive-lab/scripts/generate_lab_game.py \
  --config skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json \
  --output /path/to/Trap_The_Yes_Bot.html \
  --lab-card-pdf /path/to/Ocean_Reality_Lab_Card.pdf
```

### 3. Verify Output

- Open the `.html` file in a browser (or preview via Chrome) to play through a round and confirm the Predict-First lock unlocks properly.
- If `--lab-card-pdf` was generated, verify exact **1-page** US Letter layout with `pdftoppm -png -r 140 <pdf> /tmp/lab_check && ls /tmp/lab_check*.png`.
