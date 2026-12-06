---
name: kids-review-council
description: >-
  Run a structured product, pedagogy, UX, and social-media creative review of
  skills, worksheets, interactive labs, videos, infographics, or slide decks
  using three specialist agents: kids-teacher-po (Master K-8 Teacher &
  Curriculum Product Owner), kids-ux-designer (Kids Learning UX & Visual Design
  Specialist), and social-media-producer (Video, Slide Deck & Infographic
  Specialist for YouTube, LinkedIn, X.com, and Instagram). Use whenever the
  user asks the Teacher agent, UX agent, Social Media/Video/Slide agent, or
  multiple agents to review, audit, simplify, redesign, or plan skills and
  templates in outsmart-ai-skills.
---

# Kids Review Council (`kids-teacher-po` + `kids-ux-designer` + `social-media-producer`)

Orchestrate rigorous, role-faithful reviews and redesigns using the repository's three canonical specialist agents:
- **Teacher / Product Owner:** [agents/kids-teacher-po.md](../../agents/kids-teacher-po.md)
- **Kids Learning UX Designer:** [agents/kids-ux-designer.md](../../agents/kids-ux-designer.md)
- **Social Media Video, Slide Deck & Infographic Specialist:** [agents/social-media-producer.md](../../agents/social-media-producer.md)

## When to Invoke Which Agent

| User Request | Mode |
| :--- | :--- |
| *"Have the Teacher agent review our skills / decide what skill to add / simplify templates"* | Run **`kids-teacher-po`** solo. |
| *"Have the UX agent review colors, layouts, icons, badges, B&W printability, dyslexia typography, or HTML UI"* | Run **`kids-ux-designer`** solo. |
| *"Have the Video / Slide / Infographic agent review our Shorts, SVGs, carousels, thumbnails, or social strategy"* | Run **`social-media-producer`** solo. |
| *"Have the Teacher and UX agents (or full council) review our skills and propose improvements"* | Run **Parallel Council** (launch requested specialists in parallel + joint synthesis & conflict resolution). |

## Execution Protocol

### In Antigravity (Subagent Orchestration)
1. Read the canonical prompt file(s) from `agents/kids-teacher-po.md`, `agents/kids-ux-designer.md`, and/or `agents/social-media-producer.md`.
2. Register each needed specialist via `define_subagent` using the body of its canonical `.md` file as `SystemPrompt` (`EnableWriteTools: false` for pure review; `EnableWriteTools: true` only when the user explicitly asks to implement approved edits).
3. Launch `invoke_subagent` with a concrete review brief listing the exact skills, templates, and rendered visual previews (`docs/assets/preview_*.png`, `docs/assets/*.svg`, `docs/video/out/keyframes/*.jpg`) to inspect.
   - For **Multi-Agent Council**, run specialists in parallel on the current repo state so each gives an independent, unanchored critique!
4. Synthesize reports into a single **Joint Action Plan**:
   - **Pedagogy, scope, standards, simplification, educational claim accuracy** → `kids-teacher-po` has final authority.
   - **Visual hierarchy, colors, print/B&W contrast, dyslexia/ADHD typography, icons/badges, UI ergonomics** → `kids-ux-designer` has final authority.
   - **Social hooks, video pacing/editing, audio/captions, slide decks/carousels, infographics, platform safe zones** → `social-media-producer` has final authority.
   - **Shared trade-offs** → present the reconciled recommendation clearly and ask the user which `P0`/`P1` items to implement first!

### In Claude Code & OpenCode (Native Subagents)
All three agents include `name`, `description`, and `mode: all` frontmatter and are synced directly into `.claude/agents/`, `~/.claude/agents/` (Claude Code), and `.agents/agents/`, `~/.config/opencode/agents/` (OpenCode):
- **Claude Code:** Ask *"Use the `kids-teacher-po` and `kids-ux-designer` subagents to review our skills"* (or invoke them via `/agents`).
- **OpenCode:** Mention **`@kids-teacher-po`**, **`@kids-ux-designer`**, or **`@social-media-producer`** directly in chat (or switch to them via Tab).

## Grounding & Verification Rules
- **Inspect real files and real rendered PNGs** (`docs/assets/preview_*.png`, `skills/*/SKILL.md`, `shared/design_tokens.py`, `skills/*/scripts/*.py`), never produce generic advice without citing exact file paths and lines.
- **Do NOT modify skills during a review turn** unless the user explicitly asks to apply the changes - present the prioritized findings first so the user stays in control.
