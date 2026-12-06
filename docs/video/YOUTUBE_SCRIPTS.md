# YouTube Short & Full Walkthrough Production Scripts

Edit the visual animations & voiceover lines directly in [short-9x16.html](./short-9x16.html) and [render_short.py](./render_short.py), then render a **30fps 1080×1920 H.264 MP4 with neural voiceover, word-synced karaoke captions, and ambient synth/chime SFX**:

```bash
uv run --with edge-tts --with playwright --with pillow \
  python3 docs/video/render_short.py --voice en-US-AriaNeural --fps 30
```

Outputs `docs/video/out/kids_ai_skills_short.mp4` (ready to upload to YouTube Shorts / Reels / TikTok) plus `docs/video/out/voiceover_mix.mp3` and `docs/video/out/timeline.json` so opening `docs/video/short-9x16.html` in a browser plays the exact same voiced animation live!

---

## Part 1: YouTube Short / Reels / TikTok (38 Seconds · Vertical 9:16)

**Title Ideas:**
- *Stop Letting AI Do Your Kid's Homework (Do THIS Instead)*
- *I Built 4 AI Skills That Teach Kids to OUTSMART AI*

| Time | Scene (`short-9x16.html`) | Voiceover Script | On-Screen Visual / Action |
| :--- | :--- | :--- | :--- |
| **0:00–0:04.5** | Scene 1 (Hook) | *"Stop letting AI make your kid lazy. I built four free AI Skills that make kids OUTSMART the AI instead."* | Red ❌ vs. Green ✅ contrast card |
| **0:04.5–0:10** | Scene 2 (Setup) | *"One command syncs all four skills straight into Claude Code, Antigravity, and OpenCode, on cloud or local models."* | Terminal running `./scripts/sync-skills.sh` |
| **0:10–0:16** | Scene 3 (Case File P1) | *"Skill one prints a two-page mystery where your kid MUST write their own guess before reading the robot's buggy report."* | Real Case File #01 Page 1 (`preview_case01_p1.png`) |
| **0:16–0:21.5** | Scene 4 (Case File P2) | *"Stuck? Flip the paper upside-down for a three-tier hint, then defend your fix out loud to a parent in sixty seconds."* | Real Case File #01 Page 2 (`preview_case01_p2.png`) |
| **0:21.5–0:27** | Scene 5 (Live Play) | *"Skills two and three let kids teach a clueless alien, trap a flattering Yes-Bot, and test Bot-3PO with real kitchen science."* | Kitchen Reality Lab Card (`preview_reality_lab.png`) |
| **0:27–0:32.5** | Scene 6 (The Twist) | *"And here's the twist: one in five sheets has ZERO AI errors, so kids learn real judgment, not blind doubt."* | Growth Map & Trophy Wall (`preview_growth_map.png`) |
| **0:32.5–0:38** | Scene 7 (CTA) | *"It's 100% free and open source. Grab the repo and try the live playground in the pinned comment!"* | Final CTA card |

**Pinned Comment:**
> Grab the free `outsmart-ai-skills` repo (works in Claude Code, Antigravity, OpenCode & Codex) + try the interactive *Trap the Yes-Bot* playground right in your browser: https://github.com/nagtechie/outsmart-ai-skills (Live Playground: https://nagtechie.github.io/outsmart-ai-skills/)

**Hashtags:** `#AIforKids #ParentingInTheAIAge #STEMEducation #ClaudeCode #Antigravity #OpenCode #OpenSource #CriticalThinking`

---

## Part 2: Full YouTube Walkthrough (5–6 Minutes · Horizontal 16:9)

**Title:** *How to Use AI Agents to Make Kids SMARTER (Not Lazier): Free Claude Code & Agent Skills*

### Chapter Outline
- **0:00: The Hook & Problem:** Why asking chatbots for answers turns off kids' brains, and how **Predict → Reveal → Reconcile** flips the child into the teacher/detective.
- **0:45: One-Command Install (`Claude Code`, `Antigravity`, `OpenCode` & `Codex`):**
  - Show `git clone` + `./scripts/sync-skills.sh --status`
  - Explain how `.claude/`, `.agents/`, `~/.gemini/config/`, and `~/.config/opencode/` stay in sync automatically.
- **1:35: Live Demo 1: `kids-casefile-worksheet`**
  - Prompt Claude Code, Antigravity, or OpenCode: *"Make Case File #1 on oceans for a 9-year-old."*
  - Highlight the Flesch-Kincaid readability gate, the shaded Predict-First box, upside-down hints, 60-second Parent Defense, and the separate Parent Key PDF.
  - Explain **Zero-Error Wildcards** (show `case02_math_zero_error.json`).
- **2:55: Live Demo 2: `kids-interactive-lab` & `kids-outsmart-sidekick`**
  - Open `docs/demo-yes-bot.html` and play 1 round showing how pushy wording makes *Yes-Bot* lie about sharks being mammals.
  - Run 3 quick turns with **Zorp-9** (the confused alien) in Claude Code, Antigravity, or OpenCode.
- **4:15 - Live Demo 3: `kids-growth-coach` (Compounding Over Months)**
  - Show `growth_tracker.py recommend-next` automatically scheduling spaced error re-injection, every-4th-case Boss Missions, and the 1-page printable Growth Map PDF.
- **5:05 - Wrap-Up & Challenge:** Print Case File #1 tonight, try the 60-second dinner defense, and customize themes to whatever your child is obsessed with this week!

### Thumbnail Concepts (1280×720)
1. **Split-Screen:** Left = Cute confused robot with red `ERROR!` stamp; Right = Kid holding a printed Case File with bold yellow text: **"MY KID OUTSMARTED AI"**.
2. **Clean Tech + Parent Appeal:** Printed colorful worksheet + glowing laptop showing `Trap the Yes-Bot` with huge headline: **"4 FREE AI SKILLS FOR KIDS"**.
