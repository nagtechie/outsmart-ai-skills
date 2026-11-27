# Kids AI Skill Suite (`kids-ai-skills`)

An open, cross-agent **AI Skills suite** (compatible with **Antigravity** and **OpenCode**) designed to build authentic childhood intelligence, curiosity, and critical AI literacy across **Science, Math, Technology, Communication, Logic, and Systems Thinking**.

Instead of using AI as an answer machine, every skill flips the dynamic so children **predict first, catch flaws, teach confused bots, run real-world experiments, and outsmart statistical clichés**.

![Kids AI Skill Suite Architecture](./docs/assets/hero-workflow.svg)

> **Interactive Showcase & Playground:** Open [`docs/index.html`](./docs/index.html) in any browser (or publish `docs/` via GitHub Pages) to toggle **Antigravity ↔ OpenCode**, flip through real Case File previews, and play a live *Trap the Yes-Bot* demo.
> **Creator Video Pack:** Editable 9:16 YouTube Short storyboard at [`docs/video/short-9x16.html`](./docs/video/short-9x16.html) + full scripts in [`docs/video/YOUTUBE_SCRIPTS.md`](./docs/video/YOUTUBE_SCRIPTS.md).

## Included Skills

| Skill | Mode | What It Does |
| :--- | :--- | :--- |
| **`kids-casefile-worksheet`** | Printable 2-page PDF + 1-page Parent Key | Serialized *Detective Vera & Bot-3PO* STEM/AI Case Files with **Predict → Reveal → Reconcile**, intentional error-injection, **Zero-Error Wildcard** calibration missions, upside-down 3-tier hints, Flesch-Kincaid readability gate, and 60-second Parent Defense sign-off. |
| **`kids-outsmart-sidekick`** | Live Conversational Agent | 4 interactive AI personas (*Clueless Alien* protégé mode, *Overly Literal Robot*, *Socratic Detective*, *Friendly Devil's Advocate*) with strict Brain-First, 3-tier hint, and Zero-PII safety rules. |
| **`kids-interactive-lab`** | Offline HTML5 Mini-Games + Reality Labs | Generates standalone single-file HTML mini-games (*Trap the Yes-Bot*, *Trick the Classifier*, *Spot the Bug Arena*, *Fermi Wild-Guess Duel*) plus printable 1-page **Screen-to-World Physical Experiment Cards**. |
| **`kids-growth-coach`** | Stateful Tracker + Unplugged Play | Zero-PII local `kid-profile.json` engine with **spaced error re-injection**, every-4th-case 4-subject **interleaving**, ~1-in-5 **Zero-Error Wildcard** scheduling, printable 1-page **Growth Map & Trophy Wall** PDF, and unplugged games for ages 6–8. |
| **`kinetic-short-video`** | 30fps Voiced MP4 + HTML5 Player | Generates animated 9:16 YouTube Shorts / Reels or 16:9 explainers from editable JSON storyboards with switchable **male, female, kid, and international neural voices** (318 Edge-TTS voices), exact word-synced karaoke captions, and synthesized music/chimes. |

![Prompt-to-Printable Walkthrough](./docs/assets/demo-walkthrough.svg)

## Quick Start

### 1. Sync Skills to `.agents` (Antigravity + OpenCode)

```bash
./scripts/sync-skills.sh
```

This links every skill in `skills/` into:
- `./.agents/skills/` (project-level discovery for both Antigravity and OpenCode)
- `~/.agents/skills/` (user-level `.agents` standard directory)
- `~/.gemini/config/skills/` (Antigravity global skills)
- `~/.config/opencode/skills/` (OpenCode global skills)

Useful flags:
- `./scripts/sync-skills.sh --status` — check symlink status across all targets
- `./scripts/sync-skills.sh --project` — sync only to repo `.agents/skills/`
- `./scripts/sync-skills.sh --global` — sync only to user-global directories
- `./scripts/sync-skills.sh --copy` — copy directories instead of symlinking
- `./scripts/sync-skills.sh --unlink` — cleanly remove symlinks managed by this repo

### 2. Try the Sample Generators

```bash
# Generate Case File #1 (2-page student PDF + 1-page Parent Answer Key PDF)
python3 skills/kids-casefile-worksheet/scripts/generate_casefile.py \
  --config skills/kids-casefile-worksheet/examples/case01_science_oceans.json \
  --output output/Case01_Ocean_Mystery.pdf

# Generate an interactive offline HTML mini-game ("Trap the Yes-Bot")
python3 skills/kids-interactive-lab/scripts/generate_lab_game.py \
  --config skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json \
  --output output/Trap_The_Yes_Bot.html

# Initialize a zero-PII kid profile and render a printable Growth Map PDF
python3 skills/kids-growth-coach/scripts/growth_tracker.py init-profile \
  --profile output/demo_profile.json --nickname "Explorer" --age-band 9-11 --themes "oceans,space,dinosaurs"
python3 skills/kids-growth-coach/scripts/growth_tracker.py recommend-next \
  --profile output/demo_profile.json
python3 skills/kids-growth-coach/scripts/growth_tracker.py render-growth-map \
  --profile output/demo_profile.json --output output/Growth_Map.pdf

# Render 30fps 9:16 YouTube Short MP4 with neural voiceover + synced karaoke captions + SFX
uv run --with edge-tts --with playwright --with pillow python3 docs/video/render_short.py
```

### 3. Run the Test Suite

```bash
python3 -m unittest discover -s tests -v
```

## Core Design Principles

1. **Predict → Reveal → Reconcile:** The child always commits to a guess or plan *before* seeing AI output.
2. **Calibration Over Cynicism:** Roughly 1 in 5 missions is a **Zero-Error Wildcard** so kids verify honestly instead of assuming AI is always broken.
3. **Human-Edge Intelligence:** Pairs analytical error-hunting with Fermi estimation, physical living-room experiments, sycophancy traps, and divergent creativity.
4. **Zero-PII & Transparent AI:** Local-only profiles use nicknames and age bands; AI characters never claim human friendship.
