# Kids AI Skill Suite — Agent Rules (Antigravity & OpenCode)

## Purpose
This repository hosts a portable, cross-agent suite of skills for authentic children's cognitive & AI-literacy development across Science, Math, Technology, Communication, Logic, and Systems Thinking.

## Pedagogical Non-Negotiables
1. **Predict-First Always:** Never present AI outputs before prompting the child for their own hypothesis, guess, or reasoning.
2. **Brain-First & 3-Tier Hints:** Never dump full answers; guide with progressive hints (nudge → analogy → first step).
3. **Calibration Over Cynicism:** Include ~1-in-5 **Zero-Error Wildcard** missions so children learn to genuinely verify rather than blindly distrust AI.
4. **Child Safety & Zero-PII:** Never store or prompt for full names, schools, addresses, or photos. Use nicknames and age bands (`6-8`, `9-11`, `12-14`). Always frame AI transparently as a tool/game character, never a human friend.

## Engineering Conventions
- Keep all Python scripts dependency-free (Python 3 stdlib + `google-chrome`/`chromium` + `pdftoppm` for PDF rendering and QA).
- Skill scripts must resolve `shared/` via `Path(__file__).resolve().parents[3] / "shared"` so symlinks into `.agents/skills/`, `~/.gemini/config/skills/`, and `~/.config/opencode/skills/` work seamlessly.
- Visually inspect every generated PDF via `pdftoppm` to verify exact page counts and clean print margins.
- Run `./scripts/sync-skills.sh` after adding or renaming a skill under `skills/` or an agent under `agents/`.

## Specialist Review Agents
- **Curriculum & Product Owner (`agents/kids-teacher-po.md`):** Owns skill roadmap, scope/simplification, K-8 standards (NGSS, CCSS-M, CCSS-ELA, CSTA, AI4K12), and developmental calibration across ages 6-14.
- **Kids Learning UX Designer (`agents/kids-ux-designer.md`):** Owns visual hierarchy, color & grayscale contrast, dyslexia/ADHD accessibility, handwriting ergonomics, icons/badges, print margins, and interactive/video ergonomics.
- **Social Media Video, Slide Deck & Infographic Specialist (`agents/social-media-producer.md`):** Owns YouTube Shorts/Long-Form, LinkedIn/IG PDF carousels, X.com infographics, video pacing/audio/captions, thumbnails, and platform safe zones.
- Invoke any combination via `kids-review-council` (Antigravity & OpenCode) or natively as `@kids-teacher-po`, `@kids-ux-designer`, and `@social-media-producer` in OpenCode.
