---
name: kids-review-council
description: >-
  Run a structured product, pedagogy, and UX review of kids learning skills,
  worksheets, interactive labs, or new feature ideas using two specialist
  agents: kids-teacher-po (Master K-8 Teacher & Curriculum Product Owner) and
  kids-ux-designer (Kids Learning UX & Visual Design Specialist). Use whenever
  the user asks the Teacher agent, the UX agent, or both agents to review,
  audit, simplify, redesign, or plan skills and templates in outsmart-ai-skills.
---

# Kids Review Council (`kids-teacher-po` + `kids-ux-designer`)

Orchestrate rigorous, role-faithful reviews and redesigns using the repository's two canonical specialist agents:
- **Teacher / Product Owner:** [agents/kids-teacher-po.md](../../agents/kids-teacher-po.md)
- **Kids Learning UX Designer:** [agents/kids-ux-designer.md](../../agents/kids-ux-designer.md)

## When to Invoke Which Agent

| User Request | Mode |
| :--- | :--- |
| *"Have the Teacher agent review our skills / decide what skill to add / simplify templates"* | Run **`kids-teacher-po`** solo. |
| *"Have the UX agent review colors, layouts, icons, badges, B&W printability, dyslexia typography, or HTML UI"* | Run **`kids-ux-designer`** solo. |
| *"Have the Teacher and UX agents review our skills and propose improvements"* | Run **Parallel Council** (launch both specialists in parallel + joint synthesis & conflict resolution). |

## Execution Protocol

### In Antigravity (Subagent Orchestration)
1. Read the canonical prompt file(s) from `agents/kids-teacher-po.md` and/or `agents/kids-ux-designer.md`.
2. Register each needed specialist via `define_subagent` using the body of its canonical `.md` file as `SystemPrompt` (`EnableWriteTools: false` for pure review; `EnableWriteTools: true` only when the user explicitly asks to implement approved edits).
3. Launch `invoke_subagent` with a concrete review brief listing the exact skills, templates, and rendered visual previews (`docs/assets/preview_*.png` or freshly rendered `pdftoppm` PNGs) to inspect.
   - For **Parallel Council**, run both specialists in parallel on the current repo state so each gives an independent, unanchored critique.
4. Synthesize both reports into a single **Joint Action Plan**:
   - **Pedagogy, scope, standards, simplification, educational claim accuracy:** `kids-teacher-po` has final authority.
   - **Visual hierarchy, colors, print/B&W contrast, dyslexia/ADHD typography, icons/badges, UI ergonomics:** `kids-ux-designer` has final authority.
   - **Shared trade-offs** (e.g., line counts vs. 2-page fit, prompt brevity vs. whitespace): present the reconciled recommendation clearly and ask the user which `P0`/`P1` items to implement first.

### In Claude Code & OpenCode (Native Subagents)
Both agents include `name`, `description`, and `mode: all` frontmatter and are synced directly into `.claude/agents/`, `~/.claude/agents/` (Claude Code), and `.agents/agents/`, `~/.config/opencode/agents/` (OpenCode):
- **Claude Code:** Ask *"Use the `kids-teacher-po` and `kids-ux-designer` subagents to review our skills"* (or invoke them via `/agents`).
- **OpenCode:** Mention **`@kids-teacher-po`** or **`@kids-ux-designer`** directly in chat (or switch to them via Tab).

## Grounding & Verification Rules
- **Inspect real files and real rendered PNGs** (`docs/assets/preview_*.png`, `skills/*/SKILL.md`, `shared/design_tokens.py`, `skills/*/scripts/*.py`), never produce generic advice without citing exact file paths and lines.
- **Do NOT modify skills during a review turn** unless the user explicitly asks to apply the changes. Present prioritized findings first so the user stays in control.
