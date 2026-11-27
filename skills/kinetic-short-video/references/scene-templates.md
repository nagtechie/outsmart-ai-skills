# Kinetic Scene Templates Reference

Every scene in a storyboard JSON has common fields:
- `type`: one of the 7 animated templates below
- `eyebrow`: top pill text
- `eyebrow_bg` / `eyebrow_color`: hex colors for the pill
- `headline`: big kinetic title (supports `<br>`)
- `sub`: optional subtitle (supports simple HTML `<strong>`, `<code>`)
- `bg`: CSS gradient string
- `narration`: exact voiceover text spoken for this scene (drives exact scene duration + word-synced karaoke captions!)
- `voice` *(optional)*: override narrator voice for just this scene (e.g., `"kid"`, `"male-uk"`, `"female-warm"`)

## The 7 Built-In Animated Templates

1. **`contrast_hook`**:
   - Fields: `bad_kicker`, `bad_text`, `good_kicker`, `good_text`, `meter_label`
   - Animation: Spring headline pop → red `✕` slams onto bad card → good card slides up and charges gradient bar from 12% → 100%.
2. **`terminal_flow`**:
   - Fields: `window_title`, `command`, `check_lines` (array of strings), `left_host` (`{title, sub}`), `right_host` (`{title, sub}`)
   - Animation: Live letter-by-letter terminal typing with blinking cursor → sequential green checkmarks → animated golden data pulses riding dashed SVG wires into two pulsing host cards.
3. **`image_spotlight`**:
   - Fields: `image` (path relative to JSON file or absolute), `handwriting_text` (optional), `handwriting_top` (px, default 325), `ring_top` (px, default 472), `ring_height` (px, default 76), `stamp_text` (e.g., `"🔍 BUG CAUGHT!"`), `stamp_top` (px, default 422)
   - Animation: Smooth Ken Burns zoom/pan across your real PDF/screenshot → animated handwriting stroke → hand-drawn red SVG ellipse → slamming detective stamp.
4. **`paper_flip`**:
   - Fields: `image`, `reveal_badge` (e.g., `"🔄 3-TIER HINT REVEALED!"`)
   - Animation: Smooth 180° rotation flipping the sheet upside-down to reveal hidden content, holding cleanly, then flipping back upright.
5. **`cursor_demo`**:
   - Fields: `app_title`, `typed_guess`, `option_a`, `option_b`, `reply_a`, `reply_b`, `banner_emoji`, `banner_kicker`, `banner_text`
   - Animation: Animated mouse cursor types a prediction → unlocks gate → clicks Option A (amber warning reply) → clicks Option B (green success reply) + bobbing character banner.
6. **`card_slot_reveal`**:
   - Fields: `cards` (array of 5 strings, e.g., `["Case #1\n🐞 2 Bugs", ..., "Case #5\n★ 0 BUGS!"]`), `winner_index` (0–4), `image`
   - Animation: Sequential 5-card sweep lighting up the gold winner card above a gently zooming visual preview.
7. **`rank_cta`**:
   - Fields: `items` (array of `{label, icon}`), `cta_text`
   - Animation: Cascading spring-loaded checklist/rank bars + bouncing glowing CTA pill.
