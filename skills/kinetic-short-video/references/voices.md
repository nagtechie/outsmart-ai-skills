# Neural Voice Catalog & Multi-Voice Tips

`generate_video.py` uses Microsoft Edge Neural TTS (`edge-tts`) with exact `WordBoundary` timestamps so karaoke captions stay locked to every spoken word.

## Built-In Preset Aliases

Pass any alias via `--voice <alias>` or `"voice": "<alias>"` in your storyboard JSON:

### Female Voices
- `female` / `female-us` → `en-US-AriaNeural` (Crisp, energetic YouTube Short narrator)
- `female-warm` → `en-US-AvaNeural` (Warm, natural modern voice)
- `female-friendly` → `en-US-JennyNeural` (Bright, approachable teacher vibe)
- `female-calm` → `en-US-MichelleNeural` (Calm, clear explainer)
- `kid` / `female-kid` → `en-US-AnaNeural` (Playful young child narrator — great for kids content!)
- `female-uk` → `en-GB-SoniaNeural` (British English)
- `female-uk-bright` → `en-GB-LibbyNeural` (Upbeat British English)
- `female-in` → `en-IN-NeerjaExpressiveNeural` (Expressive Indian English)
- `female-au` → `en-AU-NatashaNeural` (Australian English)
- `female-ca` → `en-CA-ClaraNeural` (Canadian English)

### Male Voices
- `male` / `male-us` → `en-US-GuyNeural` (Energetic male tech & product narrator)
- `male-warm` → `en-US-BrianNeural` (Warm, conversational YouTube creator)
- `male-casual` → `en-US-AndrewNeural` (Natural, relaxed storytelling)
- `male-deep` → `en-US-ChristopherNeural` (Deep, confident cinematic voice)
- `male-crisp` → `en-US-SteffanNeural` (Sharp news/demo cadence)
- `male-uk` → `en-GB-RyanNeural` (British English)
- `male-in` → `en-IN-PrabhatNeural` (Indian English)
- `male-au` → `en-AU-WilliamMultilingualNeural` (Australian English)
- `male-ca` → `en-CA-LiamNeural` (Canadian English)

## Discover All 318+ Live Voices

```bash
# List all English voices
uv run --with edge-tts python3 skills/kinetic-short-video/scripts/generate_video.py --list-voices --locale en-

# List only Male US voices
uv run --with edge-tts python3 skills/kinetic-short-video/scripts/generate_video.py --list-voices --locale en-US --gender Male

# List Spanish or Hindi voices
uv run --with edge-tts python3 skills/kinetic-short-video/scripts/generate_video.py --list-voices --locale es-
uv run --with edge-tts python3 skills/kinetic-short-video/scripts/generate_video.py --list-voices --locale hi-
```

## Pacing & Multi-Voice Dialogue Tips
- **YouTube Shorts pacing:** `--rate "+6%"` to `"+10%"` feels punchy and prevents viewer drop-off.
- **Per-scene character switching:** Add `"voice": "kid"` (or `"male-uk"`, `"female-warm"`) inside any individual object in `"scenes"` to switch speakers mid-video. Note: passing `--voice` on the CLI overrides the top-level default voice unless `--override-all-voices` is also passed (which forces every scene to use the CLI voice).
