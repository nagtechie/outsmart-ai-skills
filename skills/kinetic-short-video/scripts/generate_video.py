#!/usr/bin/env python3
"""Universal Kinetic Short & Explainer Video Generator.

Builds 30fps animated 9:16 (1080x1920) or 16:9 (1920x1080) MP4 videos from an
editable JSON storyboard with:
  - Neural voiceovers (male, female, kid, regional accents, or any of 318 Edge-TTS voices)
  - Optional per-scene multi-voice switching
  - Exact WordBoundary karaoke captions
  - Royalty-free synthesized ambient backing music + transition chimes
  - Playable interactive HTML5 preview player

Usage:
    uv run --with edge-tts python3 generate_video.py --list-voices --locale en-
    uv run --with edge-tts --with playwright --with pillow python3 generate_video.py \
        --config examples/kids_ai_skills_short.json --voice male --output out/short_male.mp4
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from xml.sax.saxutils import escape

VOICE_PRESETS: dict[str, tuple[str, str]] = {
    # Female voices
    "female": ("en-US-AriaNeural", "Female · US · Crisp energetic creator (default)"),
    "female-us": ("en-US-AriaNeural", "Female · US · Crisp energetic creator"),
    "female-warm": ("en-US-AvaNeural", "Female · US · Warm modern storyteller"),
    "female-friendly": ("en-US-JennyNeural", "Female · US · Bright upbeat educator"),
    "female-calm": ("en-US-MichelleNeural", "Female · US · Calm clear explainer"),
    "kid": ("en-US-AnaNeural", "Female · US · Authentic young kid narrator"),
    "female-kid": ("en-US-AnaNeural", "Female · US · Authentic young kid narrator"),
    "female-uk": ("en-GB-SoniaNeural", "Female · UK · Clear British narrator"),
    "female-uk-bright": ("en-GB-LibbyNeural", "Female · UK · Upbeat British narrator"),
    "female-in": ("en-IN-NeerjaExpressiveNeural", "Female · India · Expressive Indian English"),
    "female-au": ("en-AU-NatashaNeural", "Female · Australia · Warm Australian English"),
    "female-ca": ("en-CA-ClaraNeural", "Female · Canada · Natural Canadian English"),
    # Male voices
    "male": ("en-US-GuyNeural", "Male · US · Energetic tech & explainer host"),
    "male-us": ("en-US-GuyNeural", "Male · US · Energetic tech & explainer host"),
    "male-warm": ("en-US-BrianNeural", "Male · US · Warm conversational creator"),
    "male-casual": ("en-US-AndrewNeural", "Male · US · Natural friendly storyteller"),
    "male-deep": ("en-US-ChristopherNeural", "Male · US · Deep authoritative cinematic"),
    "male-crisp": ("en-US-SteffanNeural", "Male · US · Crisp fast-paced demo voice"),
    "male-uk": ("en-GB-RyanNeural", "Male · UK · Crisp British narrator"),
    "male-in": ("en-IN-PrabhatNeural", "Male · India · Clear Indian English"),
    "male-au": ("en-AU-WilliamMultilingualNeural", "Male · Australia · Expressive Australian English"),
    "male-ca": ("en-CA-LiamNeural", "Male · Canada · Natural Canadian English"),
}

ASPECT_DIMENSIONS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
}


def resolve_voice(voice_spec: str) -> str:
    """Resolve a friendly alias (male, female, kid, male-uk, ...) or exact Edge-TTS ShortName."""
    key = voice_spec.strip().lower()
    if key in VOICE_PRESETS:
        return VOICE_PRESETS[key][0]
    return voice_spec.strip()


async def list_live_voices(locale_prefix: str = "", gender_filter: str = "") -> list[dict]:
    import edge_tts

    voices = await edge_tts.list_voices()
    out = []
    for v in voices:
        if locale_prefix and not v["Locale"].lower().startswith(locale_prefix.lower()):
            continue
        if gender_filter and v["Gender"].lower() != gender_filter.lower():
            continue
        out.append(v)
    return out


def cmd_list_voices(args: argparse.Namespace) -> int:
    print("=== Curated Voice Presets (use with --voice <alias>) ===")
    for alias, (short_name, desc) in VOICE_PRESETS.items():
        if args.gender and args.gender.lower() not in desc.lower():
            continue
        print(f"  {alias:18s} -> {short_name:34s} | {desc}")

    if args.presets_only:
        return 0

    print("\n=== Live Edge-TTS Neural Voices ===")
    try:
        voices = asyncio.run(list_live_voices(args.locale, args.gender))
    except Exception as exc:
        print(f"(Could not query live voices: {exc})", file=sys.stderr)
        return 0

    print(f"Matched {len(voices)} voices (filter locale='{args.locale or '*'}', gender='{args.gender or '*'}'):")
    for v in voices:
        print(f"  {v['ShortName']:38s} | {v['Gender']:6s} | {v['Locale']}")
    return 0


def probe_duration(media_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        text=True,
    ).strip()
    return float(out)


async def generate_scene_voiceover(
    text: str, voice_name: str, rate: str, pitch: str, mp3_path: Path
) -> list[dict]:
    import edge_tts

    comm = edge_tts.Communicate(
        text=text, voice=voice_name, rate=rate, pitch=pitch, boundary="WordBoundary"
    )
    words: list[dict] = []
    with open(mp3_path, "wb") as fh:
        async for msg in comm.stream():
            if msg["type"] == "audio":
                fh.write(msg["data"])
            elif msg["type"] == "WordBoundary":
                start_s = msg["offset"] / 10_000_000.0
                dur_s = msg["duration"] / 10_000_000.0
                words.append({"word": msg["text"], "start": start_s, "end": start_s + dur_s})
    return words


def synthesize_ambient_and_sfx(
    total_dur: float, scene_starts: list[float], wav_path: Path, mood: str = "upbeat", sr: int = 44100
) -> None:
    """Generate a royalty-free synthesized chord bed + subtle scene chimes."""
    n_samples = int(total_dur * sr)
    if mood == "none":
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(b"\x00\x00" * n_samples)
        return

    chords = (
        [(261.63, 329.63, 392.00), (196.00, 293.66, 392.00), (220.00, 261.63, 329.63), (174.61, 261.63, 349.23)]
        if mood == "upbeat"
        else [(220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (196.00, 246.94, 293.66), (164.81, 196.00, 246.94)]
    )
    pulse_hz = 2.0 if mood == "upbeat" else 1.0
    chime_times = scene_starts[1:]

    buf = bytearray()
    for i in range(n_samples):
        t = i / sr
        chord = chords[int(t / 4.0) % len(chords)]
        pulse = 0.74 + 0.26 * math.sin(2.0 * math.pi * pulse_hz * t)
        pad = sum(math.sin(2.0 * math.pi * f * t) for f in chord) / 3.0
        bass = 0.42 * math.sin(2.0 * math.pi * (chord[0] * 0.5) * t)
        val = (pad * 0.55 + bass * 0.45) * pulse * 0.10

        for ct in chime_times:
            dt = t - ct
            if 0.0 <= dt < 0.28:
                env = math.exp(-dt * 14.0)
                val += env * 0.16 * (
                    math.sin(2.0 * math.pi * 880.0 * dt) + 0.5 * math.sin(2.0 * math.pi * 1318.5 * dt)
                )

        if t < 0.4:
            val *= t / 0.4
        elif t > total_dur - 0.8:
            val *= max(0.0, (total_dur - t) / 0.8)

        s16 = max(-32767, min(32767, int(val * 32767)))
        buf.extend(struct.pack("<h", s16))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))


def resolve_scene_images(cfg: dict, config_dir: Path, player_dir: Path) -> dict:
    """Resolve image paths in scenes relative to the JSON config so they render cleanly."""
    cloned = json.loads(json.dumps(cfg))
    for sc in cloned.get("scenes", []):
        img = sc.get("image")
        if img and not img.startswith(("http://", "https://", "file://", "data:")):
            abs_img = (config_dir / img).resolve()
            try:
                sc["image"] = os.path.relpath(abs_img, player_dir)
            except ValueError:
                sc["image"] = f"file://{abs_img}"
    return cloned


def build_player_html(cfg: dict, width: int, height: int, audio_rel: str, timeline_rel: str) -> str:
    """Generate a self-contained kinetic HTML5 renderer + voiced browser player."""
    is_landscape = width > height
    title = cfg.get("title", "Kinetic Short Video")
    cfg_json = json.dumps(cfg).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{escape(title)} — Kinetic Video Player</title>
<style>
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; background: #020617; color: #f8fafc;
    font-family: "Segoe UI", system-ui, -apple-system, "DejaVu Sans", Arial, sans-serif;
    overflow: hidden;
  }}
  body {{ display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }}
  .viewport-wrap {{
    position: relative;
    width: {"min(95vw, 960px)" if is_landscape else "min(100vw, 410px)"};
    aspect-ratio: {width} / {height};
    border-radius: 22px; overflow: hidden; border: 3px solid #334155;
    box-shadow: 0 24px 80px rgba(0,0,0,0.75); background: #090d1f;
  }}
  body.capture-mode .viewport-wrap {{
    width: {width}px; height: {height}px; max-width: none; border-radius: 0; border: none; box-shadow: none;
  }}
  body.capture-mode .controls {{ display: none !important; }}
  #stage {{
    position: absolute; top: 0; left: 0; width: {width}px; height: {height}px;
    transform-origin: top left; overflow: hidden; background: #090d1f;
  }}
  .bg-layer {{ position: absolute; inset: 0; }}
  .orb {{ position: absolute; border-radius: 50%; filter: blur(110px); opacity: 0.45; }}
  .grid-overlay {{
    position: absolute; inset: 0;
    background-image: linear-gradient(rgba(148,163,184,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.06) 1px, transparent 1px);
    background-size: 64px 64px;
  }}
  .progress-bar {{
    position: absolute; top: 28px; left: 44px; right: 44px;
    display: flex; gap: 12px; z-index: 40;
  }}
  .seg-bar {{ flex: 1; height: 9px; border-radius: 99px; background: rgba(255,255,255,0.2); overflow: hidden; }}
  .seg-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, #fbbf24, #38bdf8); border-radius: 99px; }}

  .scene {{
    position: absolute; inset: 0;
    padding: {"72px 84px 200px" if is_landscape else "92px 62px 296px"};
    display: flex; flex-direction: column; opacity: 0; pointer-events: none;
  }}
  .scene.active {{ opacity: 1; }}
  .eyebrow {{
    display: inline-flex; align-self: flex-start; padding: 12px 26px; border-radius: 999px;
    font-size: {"22px" if is_landscape else "26px"}; font-weight: 900; letter-spacing: 1.4px; text-transform: uppercase;
  }}
  .headline {{
    font-size: {"62px" if is_landscape else "78px"}; font-weight: 900; line-height: 1.06;
    letter-spacing: -1.6px; margin: 20px 0 12px; text-shadow: 0 8px 28px rgba(0,0,0,0.45);
  }}
  .sub {{
    font-size: {"28px" if is_landscape else "34px"}; font-weight: 600; color: #cbd5e1;
    line-height: 1.32; margin: 0 0 22px;
  }}
  .stage-body {{
    flex: 1; position: relative; display: flex; flex-direction: column;
    align-items: center; justify-content: center; width: 100%; min-height: 0;
  }}
  .caption-wrap {{
    position: absolute; left: 48px; right: 48px; bottom: {"40px" if is_landscape else "88px"};
    z-index: 50; display: flex; justify-content: center;
  }}
  .caption-box {{
    background: rgba(2, 6, 23, 0.88); border: 3px solid rgba(251, 191, 36, 0.72);
    border-radius: 24px; padding: {"16px 32px" if is_landscape else "22px 34px"};
    text-align: center; box-shadow: 0 18px 50px rgba(0,0,0,0.6);
    max-width: {"1500px" if is_landscape else "980px"}; min-height: 98px;
    display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 18px;
  }}
  .cap-word {{
    font-size: {"38px" if is_landscape else "44px"}; font-weight: 900; color: #f8fafc;
    display: inline-block; transition: transform 0.08s ease;
  }}
  .cap-word.spoken {{ color: #94a3b8; }}
  .cap-word.active {{
    color: #fde047; margin: 0 6px; transform: scale(1.12) translateY(-3px);
    text-shadow: 0 0 24px rgba(250, 204, 21, 0.65);
  }}
  .compare-card {{ width: 100%; border-radius: 26px; padding: 30px 34px; margin-bottom: 22px; position: relative; overflow: hidden; }}
  .compare-card.bad {{ background: rgba(69, 10, 10, 0.9); border: 3px solid #f87171; }}
  .compare-card.good {{ background: rgba(5, 46, 22, 0.92); border: 3px solid #4ade80; box-shadow: 0 18px 50px rgba(34,197,94,0.22); }}
  .card-kicker {{ font-size: 24px; font-weight: 900; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 10px; }}
  .card-text {{ font-size: 34px; font-weight: 700; line-height: 1.3; }}
  .strike-x {{ position: absolute; right: 28px; top: 20px; font-size: 88px; font-weight: 900; color: #ef4444; }}
  .meter-track {{ width: 100%; height: 24px; background: rgba(255,255,255,0.14); border-radius: 99px; margin-top: 18px; overflow: hidden; }}
  .meter-fill {{ height: 100%; border-radius: 99px; background: linear-gradient(90deg, #22c55e, #38bdf8, #fde047); }}

  .term-box {{ width: 100%; background: #020617; border: 3px solid #38bdf8; border-radius: 24px; overflow: hidden; }}
  .term-bar {{ background: #1e293b; padding: 14px 22px; display: flex; align-items: center; gap: 10px; }}
  .dot {{ width: 16px; height: 16px; border-radius: 50%; }}
  .term-body {{ padding: 24px 28px; font-family: "DejaVu Sans Mono", ui-monospace, monospace; font-size: 28px; line-height: 1.5; color: #86efac; }}
  .skill-row {{ display: flex; align-items: center; gap: 14px; margin-top: 8px; font-size: 27px; color: #e2e8f0; }}
  .hosts-row {{ width: 100%; display: flex; gap: 22px; margin-top: 6px; }}
  .host-card {{ flex: 1; border-radius: 22px; padding: 22px; text-align: center; border: 3px solid; }}

  .camera-window {{
    width: {"1120px" if is_landscape else "930px"}; height: {"580px" if is_landscape else "960px"};
    border-radius: 26px; overflow: hidden; position: relative; border: 4px solid rgba(255,255,255,0.28);
    background: #0f172a; box-shadow: 0 26px 76px rgba(0,0,0,0.62);
    display: flex; align-items: center; justify-content: center;
  }}
  .sheet-plane {{ position: relative; width: {"620px" if is_landscape else "810px"}; transform-origin: center center; }}
  .sheet-plane img {{ width: 100%; height: auto; border-radius: 14px; display: block; }}
  .handwriting-overlay {{
    position: absolute; left: 68px; font-family: "Comic Sans MS", "Segoe Print", "DejaVu Sans", cursive;
    font-size: 25px; font-weight: 700; color: #1d4ed8; white-space: nowrap; overflow: hidden;
  }}
  .bug-ring {{ position: absolute; left: 48px; width: 715px; pointer-events: none; }}
  .bug-stamp {{
    position: absolute; right: 54px; background: rgba(220,38,38,0.94); color: #ffffff;
    border: 5px solid #fecaca; border-radius: 16px; padding: 12px 24px;
    font-size: 35px; font-weight: 900; box-shadow: 0 14px 36px rgba(220,38,38,0.55);
  }}
  .app-mock {{
    width: 100%; background: #f8fafc; color: #0f172a; border-radius: 26px;
    padding: 26px; border: 4px solid #38bdf8; position: relative;
  }}
  .app-header {{
    display: flex; justify-content: space-between; align-items: center; background: #e0f2fe;
    border: 3px solid #0284c7; border-radius: 16px; padding: 14px 20px; margin-bottom: 16px;
  }}
  .mock-input {{
    background: #fffbeb; border: 3px solid #f59e0b; border-radius: 14px;
    padding: 14px 18px; font-size: 27px; font-weight: 700; color: #78350f; margin-bottom: 14px;
  }}
  .mock-btn {{
    border-radius: 14px; padding: 16px 20px; font-size: 25px; font-weight: 800;
    margin-bottom: 12px; border: 3px solid #cbd5e1; background: #ffffff;
  }}
  .mock-reply {{ border-radius: 14px; padding: 16px 20px; font-size: 26px; font-weight: 800; margin-top: 10px; }}
  .cursor-svg {{ position: absolute; width: 64px; height: 64px; z-index: 30; filter: drop-shadow(0 6px 12px rgba(0,0,0,0.45)); pointer-events: none; }}
  .zorp-banner {{
    margin-top: 20px; width: 100%; background: linear-gradient(90deg, #3b0764, #1e1b4b);
    border: 3px solid #c084fc; border-radius: 22px; padding: 20px 24px;
    display: flex; align-items: center; gap: 18px; font-size: 27px; font-weight: 700; color: #f3e8ff;
  }}
  .slot-row {{ display: flex; gap: 14px; width: 100%; margin-bottom: 22px; }}
  .slot-card {{
    flex: 1; border-radius: 18px; padding: 18px 10px; text-align: center;
    font-size: 23px; font-weight: 900; border: 3px solid #475569; background: #1e293b; white-space: pre-line;
  }}
  .slot-card.gold {{
    background: linear-gradient(145deg, #f59e0b, #fde047); color: #451a03;
    border-color: #ffffff; box-shadow: 0 0 40px rgba(251,191,36,0.8);
  }}
  .rank-stack {{ width: 100%; display: flex; flex-direction: column; gap: 14px; }}
  .rank-item {{
    display: flex; align-items: center; justify-content: space-between; padding: 20px 28px;
    border-radius: 18px; font-size: 32px; font-weight: 900; border: 3px solid #6366f1;
    background: rgba(30,27,75,0.88);
  }}
  .cta-pill {{
    margin-top: 28px; background: linear-gradient(90deg, #22c55e, #0ea5e9); color: #020617;
    border-radius: 999px; padding: 22px 42px; font-size: 36px; font-weight: 900;
    box-shadow: 0 18px 50px rgba(34,197,94,0.45);
  }}
  .controls {{
    margin-top: 14px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap; justify-content: center;
  }}
  .controls button {{
    background: #7c3aed; color: #ffffff; border: 1.5px solid #a78bfa; border-radius: 10px;
    padding: 8px 16px; font-weight: 800; cursor: pointer;
  }}
  .controls input[type="range"] {{ width: 200px; }}
</style>
</head>
<body>
<div class="viewport-wrap" id="viewportWrap">
  <div id="stage">
    <div class="bg-layer" id="bgLayer"></div>
    <div class="orb" id="orb1" style="width:520px;height:520px;background:#7c3aed;top:-120px;left:-100px;"></div>
    <div class="orb" id="orb2" style="width:560px;height:560px;background:#0ea5e9;bottom:120px;right:-140px;"></div>
    <div class="grid-overlay"></div>
    <div class="progress-bar" id="progressBar"></div>
    <div id="scenesMount"></div>
    <div class="caption-wrap"><div class="caption-box" id="captionBox"></div></div>
  </div>
</div>
<div class="controls">
  <button id="playBtn" onclick="togglePlay()">▶ Play With Voiceover</button>
  <input type="range" id="scrubber" min="0" max="1000" value="0" oninput="onScrub(this.value)" />
  <span id="timeLbl" style="font-family:monospace;font-weight:800;color:#94a3b8;">0.0s</span>
</div>
<audio id="voAudio" src="{escape(audio_rel)}" preload="auto"></audio>

<script>
const STORYBOARD = {cfg_json};
const NATIVE_W = {width};
const params = new URLSearchParams(window.location.search);
const captureMode = params.get("capture") === "1";
if (captureMode) document.body.classList.add("capture-mode");

function fitStage() {{
  const wrap = document.getElementById("viewportWrap");
  const stage = document.getElementById("stage");
  stage.style.transform = `scale(${{captureMode ? 1 : wrap.clientWidth / NATIVE_W}})`;
}}
window.addEventListener("resize", fitStage);
fitStage();

function clamp(v, lo = 0, hi = 1) {{ return Math.max(lo, Math.min(hi, v)); }}
function easeOutCubic(x) {{ const c = clamp(x); return 1 - Math.pow(1 - c, 3); }}
function easeInOutCubic(x) {{ const c = clamp(x); return c < 0.5 ? 4*c*c*c : 1 - Math.pow(-2*c + 2, 3) / 2; }}
function spring(x) {{ const c = clamp(x); return 1 - Math.exp(-6.5 * c) * Math.cos(10 * c); }}
function esc(s) {{ return String(s ?? "").replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c])); }}

function buildScenesDOM() {{
  const mount = document.getElementById("scenesMount");
  mount.innerHTML = "";
  (STORYBOARD.scenes || []).forEach((s, i) => {{
    const el = document.createElement("div");
    el.className = "scene";
    el.id = "scene-" + i;
    const subHtml = s.sub ? `<p class="sub">${{s.sub}}</p>` : "";
    let bodyHtml = "";

    if (s.type === "contrast_hook") {{
      bodyHtml = `
        <div class="compare-card bad" id="s_${{i}}_bad">
          <div class="card-kicker" style="color:#fca5a5;">${{esc(s.bad_kicker || "BEFORE")}}</div>
          <div class="card-text">${{esc(s.bad_text || "")}}</div>
          <div class="strike-x" id="s_${{i}}_x">✕</div>
        </div>
        <div class="compare-card good" id="s_${{i}}_good">
          <div class="card-kicker" style="color:#86efac;">${{esc(s.good_kicker || "AFTER")}}</div>
          <div class="card-text">${{esc(s.good_text || "")}}</div>
          <div class="meter-track"><div class="meter-fill" id="s_${{i}}_meter" style="width:10%;"></div></div>
          <div style="margin-top:12px;font-size:25px;font-weight:800;color:#bbf7d0;" id="s_${{i}}_mlbl"></div>
        </div>`;
    }} else if (s.type === "terminal_flow") {{
      const rows = (s.check_lines || []).map((line, r) =>
        `<div class="skill-row" id="s_${{i}}_r_${{r}}"><span style="color:#4ade80;">✓</span> ${{esc(line)}}</div>`
      ).join("");
      const lh = s.left_host || {{title:"Host A", sub:""}};
      const rh = s.right_host || {{title:"Host B", sub:""}};
      bodyHtml = `
        <div class="term-box">
          <div class="term-bar">
            <span class="dot" style="background:#ef4444;"></span>
            <span class="dot" style="background:#f59e0b;"></span>
            <span class="dot" style="background:#22c55e;"></span>
            <span style="margin-left:10px;font-family:monospace;font-size:23px;color:#94a3b8;">${{esc(s.window_title || "terminal")}}</span>
          </div>
          <div class="term-body">
            <div><span style="color:#38bdf8;">$</span> <span id="s_${{i}}_typed"></span><span id="s_${{i}}_cur" style="color:#fde047;">▋</span></div>
            ${{rows}}
          </div>
        </div>
        <svg viewBox="0 0 940 110" width="940" height="110" style="margin:4px 0;">
          <path d="M 470 5 C 470 60, 220 35, 220 104" fill="none" stroke="#38bdf8" stroke-width="6" stroke-dasharray="14 10" id="s_${{i}}_wl"/>
          <path d="M 470 5 C 470 60, 720 35, 720 104" fill="none" stroke="#2dd4bf" stroke-width="6" stroke-dasharray="14 10" id="s_${{i}}_wr"/>
          <circle id="s_${{i}}_pl" cx="470" cy="5" r="12" fill="#fde047"/>
          <circle id="s_${{i}}_pr" cx="470" cy="5" r="12" fill="#fde047"/>
        </svg>
        <div class="hosts-row">
          <div class="host-card" id="s_${{i}}_hl" style="background:#172554;border-color:#38bdf8;">
            <div style="font-size:38px;font-weight:900;">${{esc(lh.title)}}</div>
            <div style="font-size:23px;color:#bfdbfe;margin-top:6px;">${{esc(lh.sub)}}</div>
          </div>
          <div class="host-card" id="s_${{i}}_hr" style="background:#042f2e;border-color:#2dd4bf;">
            <div style="font-size:38px;font-weight:900;">${{esc(rh.title)}}</div>
            <div style="font-size:23px;color:#99f6e4;margin-top:6px;">${{esc(rh.sub)}}</div>
          </div>
        </div>`;
    }} else if (s.type === "image_spotlight") {{
      const hwTop = s.handwriting_top ?? 325;
      const rTop = s.ring_top ?? 472;
      const rH = s.ring_height ?? 76;
      const stTop = s.stamp_top ?? 422;
      bodyHtml = `
        <div class="camera-window">
          <div class="sheet-plane" id="s_${{i}}_sheet">
            <img src="${{esc(s.image || "")}}" alt="Preview"/>
            <div class="handwriting-overlay" id="s_${{i}}_hw" style="top:${{hwTop}}px;"></div>
            <svg class="bug-ring" style="top:${{rTop}}px;height:${{rH}}px;" viewBox="0 0 715 82">
              <ellipse id="s_${{i}}_ring" cx="357" cy="41" rx="348" ry="35" fill="none" stroke="#dc2626" stroke-width="7" stroke-dasharray="1600" stroke-dashoffset="1600"/>
            </svg>
            <div class="bug-stamp" id="s_${{i}}_stamp" style="top:${{stTop}}px;">${{esc(s.stamp_text || "SPOTTED!")}}</div>
          </div>
        </div>`;
    }} else if (s.type === "paper_flip") {{
      bodyHtml = `
        <div class="camera-window" style="background:#1e1b4b;">
          <div class="sheet-plane" id="s_${{i}}_sheet">
            <img src="${{esc(s.image || "")}}" alt="Flip Sheet"/>
            <div id="s_${{i}}_badge" style="position:absolute;bottom:22px;left:50%;transform:translateX(-50%) rotate(180deg);background:#f59e0b;color:#451a03;font-size:27px;font-weight:900;padding:8px 22px;border-radius:99px;box-shadow:0 8px 24px rgba(0,0,0,0.4);">
              ${{esc(s.reveal_badge || "REVEALED!")}}
            </div>
          </div>
        </div>`;
    }} else if (s.type === "cursor_demo") {{
      bodyHtml = `
        <div class="app-mock">
          <div class="app-header">
            <strong style="font-size:29px;color:#0c4a6e;">${{esc(s.app_title || "Interactive Lab")}}</strong>
            <span id="s_${{i}}_lock" style="background:#fef3c7;border:2px solid #d97706;color:#92400e;padding:6px 15px;border-radius:99px;font-size:21px;font-weight:900;">🔒 Predict First</span>
          </div>
          <div class="mock-input">My Guess: <span id="s_${{i}}_typed"></span></div>
          <div class="mock-btn" id="s_${{i}}_ba">${{esc(s.option_a || "")}}</div>
          <div class="mock-btn" id="s_${{i}}_bb">${{esc(s.option_b || "")}}</div>
          <div class="mock-reply" id="s_${{i}}_rep" style="opacity:0;"></div>
          <svg class="cursor-svg" id="s_${{i}}_cur" viewBox="0 0 36 36">
            <polygon points="4,2 4,30 12,23 18,33 23,30 17,20 28,20" fill="#0f172a" stroke="#ffffff" stroke-width="2.5"/>
          </svg>
        </div>
        <div class="zorp-banner" id="s_${{i}}_ban">
          <div style="font-size:62px;" id="s_${{i}}_emo">${{esc(s.banner_emoji || "🛸")}}</div>
          <div>
            <div style="color:#fde047;font-size:23px;font-weight:900;">${{esc(s.banner_kicker || "")}}</div>
            <div>${{esc(s.banner_text || "")}}</div>
          </div>
        </div>`;
    }} else if (s.type === "card_slot_reveal") {{
      const cardsHtml = (s.cards || []).map((c, idx) =>
        `<div class="slot-card" id="s_${{i}}_c_${{idx}}">${{esc(c)}}</div>`
      ).join("");
      bodyHtml = `
        <div class="slot-row">${{cardsHtml}}</div>
        <div class="camera-window" style="height:{"440px" if is_landscape else "660px"};">
          <div class="sheet-plane" id="s_${{i}}_map" style="width:{"540px" if is_landscape else "760px"};">
            <img src="${{esc(s.image || "")}}" alt="Preview"/>
          </div>
        </div>`;
    }} else if (s.type === "rank_cta") {{
      const itemsHtml = (s.items || []).map((it, idx) => {{
        const hl = it.highlight ? "border-color:#fbbf24;background:rgba(120,53,15,0.85);" : "";
        return `<div class="rank-item" id="s_${{i}}_it_${{idx}}" style="${{hl}}"><span>${{esc(it.label)}}</span><span>${{esc(it.icon || "★")}}</span></div>`;
      }}).join("");
      bodyHtml = `
        <div class="rank-stack">${{itemsHtml}}</div>
        <div class="cta-pill" id="s_${{i}}_cta">${{esc(s.cta_text || "Link Below 👇")}}</div>`;
    }}

    el.innerHTML = `
      <span class="eyebrow" style="background:${{esc(s.eyebrow_bg || "#f59e0b")}};color:${{esc(s.eyebrow_color || "#0f172a")}};">${{s.eyebrow || ""}}</span>
      <h1 class="headline" id="s_${{i}}_hl_txt">${{s.headline || ""}}</h1>
      ${{subHtml}}
      <div class="stage-body">${{bodyHtml}}</div>`;
    mount.appendChild(el);
  }});
}}

let TIMELINE = {{
  total_duration: (STORYBOARD.scenes || []).length * 6.0,
  scenes: (STORYBOARD.scenes || []).map((s, i) => ({{ id: i, start: i*6.0, end: (i+1)*6.0, bg: s.bg, text: s.narration }})),
  words: []
}};

function initProgressBars() {{
  const bar = document.getElementById("progressBar");
  bar.innerHTML = "";
  TIMELINE.scenes.forEach((_, idx) => {{
    const seg = document.createElement("div");
    seg.className = "seg-bar";
    seg.innerHTML = `<div class="seg-fill" id="segFill-${{idx}}"></div>`;
    bar.appendChild(seg);
  }});
}}

function renderCaptions(t, sceneMeta) {{
  const box = document.getElementById("captionBox");
  const words = (TIMELINE.words || []).filter(w => w.scene === sceneMeta.id);
  if (!words.length) {{
    const tokens = (sceneMeta.text || "").split(/\\s+/).filter(Boolean);
    const localP = clamp((t - sceneMeta.start) / Math.max(0.1, sceneMeta.end - sceneMeta.start));
    const activeIdx = Math.min(tokens.length - 1, Math.floor(localP * tokens.length));
    const chunkStart = Math.floor(activeIdx / 6) * 6;
    const chunk = tokens.slice(chunkStart, chunkStart + 6);
    box.innerHTML = chunk.map((tok, idx) => {{
      const gi = chunkStart + idx;
      const cls = gi === activeIdx ? "cap-word active" : (gi < activeIdx ? "cap-word spoken" : "cap-word");
      return `<span class="${{cls}}">${{esc(tok)}}</span>`;
    }}).join("");
    return;
  }}
  let activeIdx = words.findIndex(w => t >= w.start && t <= w.end);
  if (activeIdx === -1) activeIdx = words.reduce((acc, w, i) => (t >= w.start ? i : acc), 0);
  const chunkStart = Math.floor(activeIdx / 6) * 6;
  const chunk = words.slice(chunkStart, chunkStart + 6);
  box.innerHTML = chunk.map((w, idx) => {{
    const gi = chunkStart + idx;
    const cls = gi === activeIdx ? "cap-word active" : (gi < activeIdx ? "cap-word spoken" : "cap-word");
    return `<span class="${{cls}}">${{esc(w.word)}}</span>`;
  }}).join("");
}}

window.setTimeline = function(tl) {{
  TIMELINE = tl;
  initProgressBars();
}};

window.renderAtTime = function(t) {{
  const total = TIMELINE.total_duration || 30.0;
  t = clamp(t, 0, total - 0.001);
  document.getElementById("orb1").style.transform = `translate(${{Math.sin(t*0.7)*45}}px, ${{Math.cos(t*0.5)*35}}px)`;
  document.getElementById("orb2").style.transform = `translate(${{Math.cos(t*0.6)*50}}px, ${{Math.sin(t*0.8)*40}}px)`;

  let i = TIMELINE.scenes.findIndex(s => t >= s.start && t < s.end);
  if (i === -1) i = TIMELINE.scenes.length - 1;
  const meta = TIMELINE.scenes[i];
  const s = STORYBOARD.scenes[i];
  const localT = t - meta.start;
  const dur = Math.max(0.1, meta.end - meta.start);
  const p = clamp(localT / dur);

  document.getElementById("bgLayer").style.background = s.bg || "#090d1f";
  TIMELINE.scenes.forEach((_, idx) => {{
    document.getElementById("scene-" + idx).classList.toggle("active", idx === i);
    const fill = document.getElementById("segFill-" + idx);
    fill.style.width = idx < i ? "100%" : (idx > i ? "0%" : `${{(p * 100).toFixed(1)}}%`);
  }});

  if (s.type === "contrast_hook") {{
    document.getElementById(`s_${{i}}_hl_txt`).style.transform = `scale(${{0.88 + 0.12 * spring(localT / 0.6)}})`;
    const xp = spring((localT - 1.1) / 0.55);
    const sx = document.getElementById(`s_${{i}}_x`);
    sx.style.opacity = localT > 1.1 ? 1 : 0;
    sx.style.transform = `scale(${{(2.0 - xp).toFixed(3)}}) rotate(${{(-14 + 6*xp).toFixed(1)}}deg)`;
    document.getElementById(`s_${{i}}_bad`).style.opacity = localT > 1.8 ? 0.55 : 1;
    const gIn = easeOutCubic((localT - 1.6) / 0.7);
    const good = document.getElementById(`s_${{i}}_good`);
    good.style.opacity = gIn;
    good.style.transform = `translateY(${{((1 - gIn) * 60).toFixed(1)}}px)`;
    const pct = Math.round(12 + 88 * easeOutCubic((localT - 2.1) / 1.8));
    document.getElementById(`s_${{i}}_meter`).style.width = `${{pct}}%`;
    document.getElementById(`s_${{i}}_mlbl`).textContent = `${{s.meter_label || "Score"}}: ${{pct}}%`;
  }} else if (s.type === "terminal_flow") {{
    const cmd = s.command || "";
    document.getElementById(`s_${{i}}_typed`).textContent = cmd.slice(0, Math.floor(clamp(localT / 1.35) * cmd.length));
    document.getElementById(`s_${{i}}_cur`).style.opacity = Math.floor(t * 5) % 2 === 0 ? 1 : 0;
    (s.check_lines || []).forEach((_, r) => {{
      const rp = spring((localT - (1.4 + r * 0.35)) / 0.45);
      const row = document.getElementById(`s_${{i}}_r_${{r}}`);
      row.style.opacity = localT > 1.4 + r * 0.35 ? 1 : 0;
      row.style.transform = `translateX(${{((1 - rp) * -45).toFixed(1)}}px)`;
    }});
    const off = -(t * 70);
    document.getElementById(`s_${{i}}_wl`).setAttribute("stroke-dashoffset", off);
    document.getElementById(`s_${{i}}_wr`).setAttribute("stroke-dashoffset", off);
    const pp = (t * 0.9) % 1;
    const lx = (1-pp)*(1-pp)*470 + 2*(1-pp)*pp*330 + pp*pp*220;
    const rx = (1-pp)*(1-pp)*470 + 2*(1-pp)*pp*610 + pp*pp*720;
    const py = 5 + 99 * pp;
    document.getElementById(`s_${{i}}_pl`).setAttribute("cx", lx);
    document.getElementById(`s_${{i}}_pl`).setAttribute("cy", py);
    document.getElementById(`s_${{i}}_pr`).setAttribute("cx", rx);
    document.getElementById(`s_${{i}}_pr`).setAttribute("cy", py);
    const sc = 0.85 + 0.15 * spring((localT - 2.6) / 0.6);
    document.getElementById(`s_${{i}}_hl`).style.transform = `scale(${{sc}})`;
    document.getElementById(`s_${{i}}_hr`).style.transform = `scale(${{sc}})`;
  }} else if (s.type === "image_spotlight") {{
    const sheet = document.getElementById(`s_${{i}}_sheet`);
    let scale = 1.0, ty = 0;
    if (p < 0.45) {{
      const k = easeInOutCubic(p / 0.45);
      scale = 1.0 + 0.24 * k; ty = 105 * k;
    }} else {{
      const k = easeInOutCubic((p - 0.45) / 0.35);
      scale = 1.24 + 0.08 * k; ty = 105 - 210 * k;
    }}
    sheet.style.transform = `scale(${{scale.toFixed(3)}}) translateY(${{ty.toFixed(1)}}px)`;
    const hw = s.handwriting_text || "";
    document.getElementById(`s_${{i}}_hw`).textContent = hw.slice(0, Math.floor(clamp((p - 0.14) / 0.28) * hw.length));
    const ringP = easeOutCubic((p - 0.54) / 0.22);
    document.getElementById(`s_${{i}}_ring`).setAttribute("stroke-dashoffset", String(Math.round(1600 * (1 - ringP))));
    const st = document.getElementById(`s_${{i}}_stamp`);
    const sp = spring((p - 0.68) / 0.18);
    st.style.opacity = p > 0.68 ? 1 : 0;
    st.style.transform = `scale(${{(1.85 - 0.85 * sp).toFixed(3)}}) rotate(-9deg)`;
  }} else if (s.type === "paper_flip") {{
    const sheet = document.getElementById(`s_${{i}}_sheet`);
    let rot = 0, scale = 1.0, ty = 0;
    if (p < 0.28) {{
      const k = easeInOutCubic(p / 0.28);
      rot = 180 * k; scale = 1.0 + 0.14 * k; ty = 135 * k;
    }} else if (p < 0.65) {{
      rot = 180; scale = 1.14; ty = 135;
    }} else {{
      const k = easeInOutCubic((p - 0.65) / 0.25);
      rot = 180 * (1 - k); scale = 1.14 + 0.06 * k; ty = 135 - 260 * k;
    }}
    sheet.style.transform = `translateY(${{ty.toFixed(1)}}px) scale(${{scale.toFixed(3)}}) rotate(${{rot.toFixed(1)}}deg)`;
    document.getElementById(`s_${{i}}_badge`).style.opacity = (p > 0.25 && p < 0.68) ? 1 : 0;
  }} else if (s.type === "cursor_demo") {{
    const guess = s.typed_guess || "";
    document.getElementById(`s_${{i}}_typed`).textContent = guess.slice(0, Math.floor(clamp((p - 0.05) / 0.22) * guess.length));
    const lockEl = document.getElementById(`s_${{i}}_lock`);
    const ba = document.getElementById(`s_${{i}}_ba`);
    const bb = document.getElementById(`s_${{i}}_bb`);
    const rep = document.getElementById(`s_${{i}}_rep`);
    const cur = document.getElementById(`s_${{i}}_cur`);
    if (p < 0.28) {{
      lockEl.textContent = "🔒 Predict First";
      cur.style.left = `${{220 + 270 * easeInOutCubic(p / 0.28)}}px`;
      cur.style.top = "140px";
      ba.style.background = "#ffffff"; bb.style.background = "#ffffff"; rep.style.opacity = 0;
    }} else if (p < 0.62) {{
      lockEl.textContent = "🔓 Unlocked!";
      lockEl.style.background = "#dcfce7"; lockEl.style.color = "#14532d";
      const k = easeInOutCubic((p - 0.28) / 0.14);
      cur.style.left = `${{490 - 105 * k}}px`; cur.style.top = `${{140 + 95 * k}}px`;
      ba.style.background = "#fef3c7"; ba.style.borderColor = "#f59e0b";
      bb.style.background = "#ffffff";
      rep.style.opacity = p > 0.38 ? 1 : 0;
      rep.style.background = "#fef3c7"; rep.style.color = "#92400e"; rep.style.border = "3px solid #f59e0b";
      rep.textContent = s.reply_a || "";
    }} else {{
      lockEl.textContent = "🏆 Verified!";
      const k = easeInOutCubic((p - 0.62) / 0.14);
      cur.style.left = `${{385 + 40 * k}}px`; cur.style.top = `${{235 + 90 * k}}px`;
      ba.style.background = "#ffffff"; ba.style.borderColor = "#cbd5e1";
      bb.style.background = "#dcfce7"; bb.style.borderColor = "#22c55e";
      rep.style.opacity = 1;
      rep.style.background = "#dcfce7"; rep.style.color = "#14532d"; rep.style.border = "3px solid #22c55e";
      rep.textContent = s.reply_b || "";
    }}
    const zin = easeOutCubic((p - 0.48) / 0.22);
    const ban = document.getElementById(`s_${{i}}_ban`);
    ban.style.opacity = zin;
    ban.style.transform = `translateY(${{((1 - zin) * 40).toFixed(1)}}px)`;
    document.getElementById(`s_${{i}}_emo`).style.transform = `translateY(${{(Math.sin(t*7)*8).toFixed(1)}}px) rotate(${{(Math.sin(t*4)*6).toFixed(1)}}deg)`;
  }} else if (s.type === "card_slot_reveal") {{
    const winIdx = s.winner_index ?? 4;
    (s.cards || []).forEach((_, idx) => {{
      const el = document.getElementById(`s_${{i}}_c_${{idx}}`);
      const hit = p > 0.08 + idx * 0.10;
      el.classList.toggle("gold", idx === winIdx && hit);
      el.style.transform = `translateY(${{(idx === winIdx && hit) ? -14 : (hit ? -4 : 0)}}px) scale(${{(idx === winIdx && hit) ? 1.12 : 1.0}})`;
      el.style.opacity = hit ? 1 : 0.45;
    }});
    document.getElementById(`s_${{i}}_map`).style.transform = `scale(${{(1.0 + 0.12 * easeInOutCubic((p - 0.35) / 0.55)).toFixed(3)}})`;
  }} else if (s.type === "rank_cta") {{
    (s.items || []).forEach((_, idx) => {{
      const el = document.getElementById(`s_${{i}}_it_${{idx}}`);
      const rp = spring((p - idx * 0.11) / 0.25);
      el.style.opacity = p > idx * 0.11 ? 1 : 0;
      el.style.transform = `translateX(${{((1 - rp) * -70).toFixed(1)}}px)`;
    }});
    document.getElementById(`s_${{i}}_cta`).style.transform = `translateY(${{(Math.sin(t*8)*10).toFixed(1)}}px)`;
  }}

  renderCaptions(t, meta);
  if (!captureMode) {{
    document.getElementById("scrubber").value = Math.round((t / total) * 1000);
    document.getElementById("timeLbl").textContent = `${{t.toFixed(1)}}s / ${{total.toFixed(1)}}s`;
  }}
}};

let rafId = null, playing = false, simTime = 0, lastWall = 0;
const audio = document.getElementById("voAudio");
function tick(now) {{
  if (!playing) return;
  if (audio && audio.readyState >= 2 && !audio.paused) simTime = audio.currentTime;
  else simTime += (now - lastWall) / 1000;
  lastWall = now;
  if (simTime >= TIMELINE.total_duration) {{ simTime = 0; if (audio && audio.readyState >= 2) audio.currentTime = 0; }}
  window.renderAtTime(simTime);
  rafId = requestAnimationFrame(tick);
}}
function togglePlay() {{
  playing = !playing;
  document.getElementById("playBtn").textContent = playing ? "⏸ Pause" : "▶ Play With Voiceover";
  if (playing) {{
    lastWall = performance.now();
    if (audio) {{ audio.currentTime = simTime; audio.play().catch(() => {{}}); }}
    rafId = requestAnimationFrame(tick);
  }} else {{
    if (audio) audio.pause();
    if (rafId) cancelAnimationFrame(rafId);
  }}
}}
function onScrub(v) {{
  simTime = (v / 1000) * TIMELINE.total_duration;
  if (audio && audio.readyState >= 2) audio.currentTime = simTime;
  window.renderAtTime(simTime);
}}

buildScenesDOM();
initProgressBars();
if (!captureMode) {{
  fetch("{escape(timeline_rel)}")
    .then(r => r.ok ? r.json() : null)
    .then(tl => {{ if (tl) window.setTimeline(tl); window.renderAtTime(0); }})
    .catch(() => window.renderAtTime(0));
}} else {{
  window.renderAtTime(0);
}}
</script>
</body>
</html>
"""


def build_voiceover_and_timeline(
    cfg: dict,
    out_dir: Path,
    default_voice: str,
    rate: str,
    pitch: str,
    override_all_voices: bool,
) -> tuple[dict, Path]:
    audio_dir = out_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    pause_gap = float(cfg.get("scene_pause", 0.36))

    scenes_out = []
    all_words = []
    cursor = 0.0
    padded_wavs: list[Path] = []

    for idx, sc in enumerate(cfg.get("scenes", [])):
        raw_voice = default_voice if override_all_voices else (sc.get("voice") or default_voice)
        voice_name = resolve_voice(raw_voice)
        text = sc.get("narration", "").strip()
        mp3_path = audio_dir / f"scene_{idx:02d}.mp3"

        raw_words = asyncio.run(generate_scene_voiceover(text, voice_name, rate, pitch, mp3_path))
        dur = probe_duration(mp3_path)
        scene_dur = round(dur + pause_gap, 3)

        wav_path = audio_dir / f"scene_{idx:02d}.wav"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(mp3_path),
                "-af", f"apad=pad_dur={pause_gap}",
                "-t", f"{scene_dur:.3f}",
                "-ar", "44100", "-ac", "1",
                str(wav_path),
            ],
            check=True,
            capture_output=True,
        )
        padded_wavs.append(wav_path)

        scenes_out.append({
            "id": idx,
            "start": round(cursor, 3),
            "end": round(cursor + scene_dur, 3),
            "voice": voice_name,
            "bg": sc.get("bg", "#090d1f"),
            "text": text,
        })
        for w in raw_words:
            all_words.append({
                "scene": idx,
                "word": w["word"],
                "start": round(cursor + w["start"], 3),
                "end": round(cursor + w["end"], 3),
            })
        cursor += scene_dur
        print(f"Voiceover scene {idx} [{voice_name}]: {scene_dur:.2f}s ({len(raw_words)} words)")

    total_dur = round(cursor, 3)
    concat_txt = audio_dir / "vo_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in padded_wavs) + "\n", encoding="utf-8")
    vo_only = audio_dir / "voiceover_only.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vo_only)],
        check=True,
        capture_output=True,
    )

    bed_wav = audio_dir / "bed.wav"
    synthesize_ambient_and_sfx(total_dur, [s["start"] for s in scenes_out], bed_wav, mood=cfg.get("music", "upbeat"))

    mix_mp3 = out_dir / "voiceover_mix.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(vo_only),
            "-i", str(bed_wav),
            "-filter_complex", "[0:a]volume=1.15[v];[1:a]volume=0.55[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[m]",
            "-map", "[m]",
            "-c:a", "libmp3lame", "-b:a", "192k",
            str(mix_mp3),
        ],
        check=True,
        capture_output=True,
    )

    timeline = {
        "total_duration": total_dur,
        "default_voice": resolve_voice(default_voice),
        "scenes": scenes_out,
        "words": all_words,
    }
    (out_dir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return timeline, mix_mp3


def render_mp4_stream(
    player_html: Path, timeline: dict, mix_mp3: Path, mp4_path: Path, width: int, height: int, fps: int
) -> None:
    from playwright.sync_api import sync_playwright

    chrome_bin = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome_bin:
        raise RuntimeError("google-chrome or chromium not found in PATH.")

    total_frames = int(math.ceil(timeline["total_duration"] * fps))
    print(f"Rendering {total_frames} kinetic frames at {fps}fps ({width}x{height}) -> {mp4_path.name}...")

    ff_proc = subprocess.Popen(
        [
            "ffmpeg", "-y",
            "-f", "image2pipe",
            "-vcodec", "mjpeg",
            "-framerate", str(fps),
            "-i", "-",
            "-i", str(mix_mp3),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(mp4_path),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chrome_bin, args=["--no-sandbox", "--disable-gpu"])
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(f"file://{player_html.resolve()}?capture=1", wait_until="load")
        page.evaluate("tl => window.setTimeline(tl)", timeline)

        kf_dir = mp4_path.parent / "keyframes"
        kf_dir.mkdir(parents=True, exist_ok=True)
        mid_frames = {int(((s["start"] + s["end"]) * 0.55) * fps): s["id"] for s in timeline["scenes"]}

        assert ff_proc.stdin is not None
        for f_idx in range(total_frames):
            t = f_idx / fps
            page.evaluate("t => window.renderAtTime(t)", t)
            jpg = page.screenshot(type="jpeg", quality=92)
            ff_proc.stdin.write(jpg)
            if f_idx in mid_frames:
                (kf_dir / f"scene_{mid_frames[f_idx]:02d}_mid.jpg").write_bytes(jpg)
            if (f_idx + 1) % (fps * 5) == 0 or f_idx == total_frames - 1:
                print(f"  progress: {f_idx + 1}/{total_frames} frames ({t:.1f}s)")
        browser.close()

    ff_proc.stdin.close()
    err = ff_proc.stderr.read().decode("utf-8", errors="replace") if ff_proc.stderr else ""
    ret = ff_proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed (code {ret}):\n{err[-1500:]}")
    print(f"SUCCESS! Rendered MP4: {mp4_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Kinetic Short & Explainer Video Generator with Multi-Voice Neural TTS.")
    parser.add_argument("--list-voices", action="store_true", help="List curated presets and live Edge-TTS neural voices.")
    parser.add_argument("--presets-only", action="store_true", help="With --list-voices, print curated presets offline.")
    parser.add_argument("--locale", default="", help="Filter --list-voices by locale prefix (e.g., en-, en-US, en-GB, es-).")
    parser.add_argument("--gender", default="", help="Filter --list-voices by gender (Male or Female).")
    parser.add_argument("--config", help="Path to storyboard JSON config.")
    parser.add_argument("--output", help="Output path for the MP4 video (e.g., output/short.mp4).")
    parser.add_argument("--voice", help="Voice preset alias (male, female, kid, male-uk, female-in...) or exact Edge-TTS ShortName.")
    parser.add_argument("--override-all-voices", action="store_true", help="Force CLI --voice onto scenes that specify their own voice.")
    parser.add_argument("--rate", help="Speech rate (e.g., +6%, +0%, -5%).")
    parser.add_argument("--pitch", default="+0Hz", help="Speech pitch adjustment (e.g., +0Hz, +4Hz, -3Hz).")
    parser.add_argument("--aspect", choices=["9:16", "16:9"], help="Override aspect ratio (9:16 vertical or 16:9 horizontal).")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30).")
    parser.add_argument("--audio-only", action="store_true", help="Fast ~3s audition: build voiceover_mix.mp3 + HTML player without encoding MP4.")
    args = parser.parse_args()

    if args.list_voices:
        return cmd_list_voices(args)

    if not args.config or not args.output:
        parser.error("--config and --output are required unless --list-voices is set.")

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ERROR: ffmpeg and ffprobe are required in PATH.", file=sys.stderr)
        return 1

    cfg_path = Path(args.config).resolve()
    with open(cfg_path, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    mp4_path = Path(args.output).resolve()
    out_dir = mp4_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    aspect = args.aspect or cfg.get("aspect", "9:16")
    width, height = ASPECT_DIMENSIONS[aspect]
    default_voice = args.voice or cfg.get("voice", "female")
    rate = args.rate or cfg.get("rate", "+6%")
    pitch = args.pitch or cfg.get("pitch", "+0Hz")

    resolved_cfg = resolve_scene_images(cfg, cfg_path.parent, out_dir)
    player_html = out_dir / f"{mp4_path.stem}_player.html"
    player_html.write_text(
        build_player_html(resolved_cfg, width, height, "voiceover_mix.mp3", "timeline.json"),
        encoding="utf-8",
    )
    print(f"Generated interactive voiced player: {player_html}")

    timeline, mix_mp3 = build_voiceover_and_timeline(
        resolved_cfg,
        out_dir,
        default_voice=default_voice,
        rate=rate,
        pitch=pitch,
        override_all_voices=bool(args.override_all_voices),
    )

    if args.audio_only:
        print(f"Audio-only audition complete ({timeline['total_duration']:.1f}s): {mix_mp3}")
        return 0

    render_mp4_stream(player_html, timeline, mix_mp3, mp4_path, width=width, height=height, fps=args.fps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
