---
name: kinetic-short-video
description: >-
  Generate animated, voice-narrated 9:16 YouTube Shorts / Reels / TikToks or
  16:9 explainer MP4 videos from an editable JSON storyboard. Features natural
  neural voiceovers with easy male, female, kid, and international accent
  switching (318 Edge-TTS voices, plus per-scene multi-voice dialogue),
  exact word-synced karaoke captions, royalty-free synthesized backing music
  and transition chimes, and 7 kinetic motion-graphics scene templates (live
  terminal typing, Ken Burns image spotlight + bug stamp, 180-degree paper
  flip, animated mouse cursor demo, card slot reveal, and rank CTA). Use when
  asked to create a hype video, YouTube Short, demo reel, product teaser, or
  narrated animated walkthrough.
---

# Kinetic Short Video Generator (`kinetic-short-video`)

Turn any topic, app demo, or printable worksheet into a **30fps kinetic animated MP4 with natural voiceover, word-synced karaoke captions, and subtle music/chimes**, plus an interactive voiced HTML5 player.

## Quick Voice Switching

Switch narrator voices on the fly using `--voice` (or inside your storyboard JSON). Supports friendly presets **or any of the 318 Edge-TTS voices** (see [references/voices.md](./references/voices.md)):

| Preset Alias | Voice (`ShortName`) | Style |
| :--- | :--- | :--- |
| `female` / `female-us` | `en-US-AriaNeural` | Crisp, energetic YouTube creator (default) |
| `female-warm` | `en-US-AvaNeural` | Warm, natural storyteller |
| `female-friendly` | `en-US-JennyNeural` | Bright, upbeat educator |
| `kid` / `female-kid` | `en-US-AnaNeural` | Authentic child narrator voice |
| `male` / `male-us` | `en-US-GuyNeural` | Energetic male tech/explainer |
| `male-warm` | `en-US-BrianNeural` | Smooth, conversational creator |
| `male-deep` | `en-US-ChristopherNeural` | Deep, cinematic narrator |
| `male-casual` | `en-US-AndrewNeural` | Friendly, approachable host |
| `female-uk` / `male-uk` | `en-GB-SoniaNeural` / `en-GB-RyanNeural` | British English |
| `female-in` / `male-in` | `en-IN-NeerjaExpressiveNeural` / `en-IN-PrabhatNeural` | Indian English |
| `female-au` / `male-au` | `en-AU-NatashaNeural` / `en-AU-WilliamMultilingualNeural` | Australian English |

List all live voices filtered by language or gender:

```bash
uv run --with edge-tts python3 skills/kinetic-short-video/scripts/generate_video.py \
  --list-voices --locale en- --gender Male
```

> **Multi-Voice Dialogue:** Set a default `"voice"` at the top of the JSON config, and optionally override `"voice"` on individual scenes (e.g., `"male"` host + `"kid"` character line!).

## Makefile Shortcuts (From Repo Root)

All `uv` invocations are wrapped in the repo `Makefile` for quick execution:

```bash
make voices                      # List curated presets + live English voices
make voices LOCALE=en-US GENDER=Male
make audition VOICE=male         # Fast ~3s audio preview
make video-female                # Render 30fps Short (en-US-AriaNeural)
make video-male                  # Render 30fps Short (en-US-GuyNeural)
make video-kid                   # Render 30fps Short (en-US-AnaNeural)
make video VOICE=male-uk ASPECT=16:9 VIDEO_OUT=output/explainer.mp4
```

## Workflow

### 1. Build a Storyboard JSON

Author a storyboard using the 7 kinetic animation templates documented in [references/scene-templates.md](./references/scene-templates.md) (`contrast_hook`, `terminal_flow`, `image_spotlight`, `paper_flip`, `cursor_demo`, `card_slot_reveal`, `rank_cta`). See the full working example in [examples/kids_ai_skills_short.json](./examples/kids_ai_skills_short.json).

Keep total runtime **under 58 seconds** for YouTube Shorts (`9:16`), or use `"aspect": "16:9"` for horizontal YouTube explainers.

### 2. Audition Voiceover Fast (`--audio-only`, ~3 seconds)

Preview different male/female/accent voices in seconds before rendering 30fps frames:

```bash
uv run --with edge-tts --with playwright --with pillow \
  python3 skills/kinetic-short-video/scripts/generate_video.py \
  --config skills/kinetic-short-video/examples/kids_ai_skills_short.json \
  --voice male \
  --audio-only \
  --output output/audition_male.mp4
```

### 3. Render the Full 30fps Voiced Kinetic MP4

```bash
uv run --with edge-tts --with playwright --with pillow \
  python3 skills/kinetic-short-video/scripts/generate_video.py \
  --config skills/kinetic-short-video/examples/kids_ai_skills_short.json \
  --voice female \
  --rate "+6%" \
  --fps 30 \
  --output output/my_short.mp4
```

Outputs next to `--output`:
- `my_short.mp4` - Upload-ready H.264 + AAC video (`1080×1920` for `9:16` or `1920×1080` for `16:9`)
- `my_short_player.html` - Editable interactive HTML5 player synced to `voiceover_mix.mp3`
- `keyframes/scene_XX_mid.jpg` - Mid-scene keyframes for fast visual QA

### 4. Visual QA Check

Inspect `keyframes/scene_*.jpg` to confirm zero overlapping captions, crisp image framing, and readable text inside Shorts/Reels safe margins before delivering.
