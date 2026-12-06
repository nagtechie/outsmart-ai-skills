# Outsmart AI Skills (`outsmart-ai-skills`)

[![CI](https://github.com/nagtechie/outsmart-ai-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/nagtechie/outsmart-ai-skills/actions/workflows/ci.yml)
[![Live Showcase](https://img.shields.io/badge/Live_Playground-GitHub_Pages-2563eb)](https://nagtechie.github.io/outsmart-ai-skills/)
[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e.svg)](./LICENSE)

An open, cross-agent **AI Skills suite** following the open `SKILL.md` standard - works natively with **Claude Code**, **Antigravity**, **OpenCode**, **OpenAI Codex CLI**, **Cursor**, and any `SKILL.md`-compatible agent. Designed to build authentic childhood intelligence, curiosity, and critical AI literacy across **Science, Math, Technology, Communication, Logic, and Systems Thinking**.

Instead of using AI as an answer machine, every skill flips the dynamic so children **predict first, catch flaws, teach confused bots, run real-world experiments, and outsmart statistical clichés**.

![Outsmart AI Skills Architecture](./docs/assets/hero-workflow.svg)

> **Live Interactive Playground (No Install Required):** Visit **https://nagtechie.github.io/outsmart-ai-skills/** (or open [`docs/index.html`](./docs/index.html) locally) to browse the **Free Weekend Starter Pack** (6 printable Case File PDFs + Parent Keys across ages 6–14, 1 Kitchen Reality Lab, 1 Growth Map, and 5 interactive HTML5 AI labs across all 4 modes) and copy setup prompts for **Claude Code, Antigravity, OpenCode & Codex**.

## Included Skills

| Skill | Mode | What It Does |
| :--- | :--- | :--- |
| **`kids-casefile-worksheet`** | Printable 2-page PDF + 1-page Parent Key | Serialized *Detective Vera & Bot-3PO* STEM/AI Case Files with **Predict → Reveal → Reconcile**, intentional error-injection, **Zero-Error Wildcard** calibration missions, upside-down 3-tier hints, Flesch-Kincaid readability gate, and 60-second Parent Defense sign-off. |
| **`kids-outsmart-sidekick`** | Live Conversational Agent | 4 interactive AI personas (*Clueless Alien* protégé mode, *Overly Literal Robot*, *Socratic Detective*, *Friendly Devil's Advocate*) with strict Brain-First, 3-tier hint, and Zero-PII safety rules. |
| **`kids-interactive-lab`** | Offline HTML5 Mini-Games + Reality Labs | Generates standalone single-file HTML mini-games (*Trap the Yes-Bot*, *Trick the Classifier*, *Spot the Bug Arena*, *Fermi Wild-Guess Duel*) plus printable 1-page **Screen-to-World Physical Experiment Cards**. |
| **`kids-growth-coach`** | Stateful Tracker + Unplugged Play | Zero-PII local `kid-profile.json` engine with **spaced error re-injection**, every-4th-case 4-subject **interleaving**, ~1-in-5 **Zero-Error Wildcard** scheduling, printable 1-page **Growth Map & Trophy Wall** PDF, and unplugged games for ages 6–8. |
| **`kids-review-council`** | Specialist Agent Orchestrator | Runs the **Master Teacher & Curriculum PO** (`agents/kids-teacher-po.md`) and **Kids Learning UX Designer** (`agents/kids-ux-designer.md`) to audit, simplify, and redesign skills and templates across Claude Code, Antigravity, OpenCode, or Codex. |

## Specialist Review Agents (`agents/`)

| Agent | Role & Decision Authority | How to Invoke |
| :--- | :--- | :--- |
| **`kids-teacher-po`** | **Master K–8 Teacher & Product Owner:** Decides which skills to add/simplify, aligns with NGSS / CCSS / CSTA / AI4K12, calibrates age-band rigor (6–8, 9–11, 12–14), and cuts template bloat. | Claude Code / OpenCode: `kids-teacher-po` (`@kids-teacher-po`) · Any host: *"Have the Teacher agent review our skills"* |
| **`kids-ux-designer`** | **Kids Learning UX & Visual Designer:** Owns colors, B&W print contrast, dyslexia/ADHD ergonomics, layouts, typography, SVG icons/badges, and HTML visual QA. | Claude Code / OpenCode: `kids-ux-designer` (`@kids-ux-designer`) · Any host: *"Have the UX agent review our templates"* |

![Prompt-to-Printable Walkthrough](./docs/assets/demo-walkthrough.svg)

## Quick Start

**Prerequisites (Zero `pip install` required):**
- **Python 3.9+** (100% Python standard library - no virtualenvs or third-party packages needed).
- **Google Chrome, Chromium, Edge, or Brave** (only required if you render printable PDFs; works out of the box on macOS, Linux, and Windows, or set `CHROME_BIN=/path/to/chrome`).
- Any `SKILL.md`-compatible coding agent (**Claude Code**, **Antigravity**, **OpenCode**, **Codex**, or **Cursor**).

### 1. Sync Skills & Agents (Claude Code, Antigravity, OpenCode, Codex & Cursor)

```bash
./scripts/sync-skills.sh
```

This links every skill in `skills/` and specialist agent in `agents/` into:
- **Universal / Codex CLI / Antigravity / OpenCode:** `./.agents/` and `~/.agents/`
- **Claude Code:** `./.claude/` and `~/.claude/`
- **Antigravity (global):** `~/.gemini/config/`
- **OpenCode (global):** `~/.config/opencode/`
- **Cursor (opt-in):** pass `--cursor` to also link `./.cursor/` and `~/.cursor/`

Useful flags:
- `./scripts/sync-skills.sh --status` - check symlink status across all targets
- `./scripts/sync-skills.sh --claude` - sync only Claude Code (`.claude/` and `~/.claude/`)
- `./scripts/sync-skills.sh --codex` - sync only Codex / universal `.agents/`
- `./scripts/sync-skills.sh --antigravity` / `--opencode` - sync a single host
- `./scripts/sync-skills.sh --project` / `--global` - limit to repo-local or user-global paths
- `./scripts/sync-skills.sh --copy` - copy files instead of symlinking
- `./scripts/sync-skills.sh --unlink` - cleanly remove symlinks managed by this repo

### 2. Run Everything Easily via `Makefile`

Run `make` (or `make help`) to see every command in one place:

```bash
make sync                        # Link all 5 skills into Claude Code, Codex, Antigravity & OpenCode
make sync-status                 # Check symlink status
make test                        # Run automated test suite

# Printable worksheets, HTML labs & Growth Map
make casefile                    # 2-page Case File #1 PDF + 1-page Parent Key
make casefile-wildcard           # Zero-Error Wildcard Math Case File PDF + Key
make lab                         # Offline Trap-the-Yes-Bot HTML game + Reality Lab PDF
make demo-all                    # Generate all sample PDFs & HTML demos into output/
make serve-bg                    # Serve docs/ & output/ over LAN at http://<host>.local:18400/
make serve-stop                  # Stop background HTTP server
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
5. **Approachable Topics by Design:** Outsmart AI is not a replacement for subject-level textbooks. Keeping core facts familiar frees up working memory so kids can focus on **AI judgment** (spotting subtle errors, resisting flattery, checking sources, and calibrating trust).

## Contributing (Teachers, Parents & Developers)

- **Teachers & Parents (No Coding Needed):** Share a classroom- or home-tested STEM/AI mystery using the **Submit a Case File Idea** form in the GitHub **Issues** tab - see [CONTRIBUTING.md](./CONTRIBUTING.md).
- **Developers:** Add Case File JSON examples, interactive HTML5 labs, or readability/print improvements and validate locally with `python3 -m unittest discover -s tests -v`.

## Publishing the Interactive Showcase (GitHub Pages)

`docs/` is pre-configured for GitHub Pages (`docs/.nojekyll` + [`.github/workflows/pages.yml`](./.github/workflows/pages.yml)):

1. Push `main` to GitHub.
2. In your repository **Settings → Pages**, set **Source** to **GitHub Actions** (or **Deploy from a branch** → `main` / `/docs`).
3. Your live interactive guide and *Trap the Yes-Bot* game will auto-deploy and auto-populate your repository's `git clone` URL.

## License & Open-Core Split

- **Code, Skills & Templates:** Licensed under the **[MIT License](./LICENSE)**.
- **Brand, Curated Story Canon & Child-Privacy Boundaries:** See **[LICENSING.md](./LICENSING.md)** for the full open-core split and Zero-PII / COPPA-ready commitment.
