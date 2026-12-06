#!/usr/bin/env python3
"""Render a 30fps, 1080x1920 kinetic animated YouTube Short MP4 WITH neural voiceover,
word-synced karaoke captions, and royalty-free synthesized SFX/ambient bed.

Usage:
    uv run --with edge-tts --with playwright --with pillow python3 docs/video/render_short.py
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

WIDTH, HEIGHT = 1080, 1920

SCENE_SPECS = [
    {
        "id": 0,
        "bg": "linear-gradient(160deg,#1e1b4b 0%,#090d1f 62%,#451a03 100%)",
        "text": "Stop letting AI make your kid lazy. I built four free AI skills that make kids outsmart the AI instead.",
    },
    {
        "id": 1,
        "bg": "linear-gradient(160deg,#0c4a6e 0%,#090d1f 100%)",
        "text": "One sync command installs all four skills straight into Claude Code, Antigravity, and OpenCode, on cloud or local models.",
    },
    {
        "id": 2,
        "bg": "linear-gradient(160deg,#172554 0%,#090d1f 100%)",
        "text": "Skill one prints a two-page mystery where kids write their own prediction before catching the robot's hidden science bugs.",
    },
    {
        "id": 3,
        "bg": "linear-gradient(160deg,#3b0764 0%,#090d1f 100%)",
        "text": "Stuck on a clue? Flip the paper upside down for a three-tier hint, then defend your fix aloud to a parent in sixty seconds.",
    },
    {
        "id": 4,
        "bg": "linear-gradient(160deg,#134e4a 0%,#090d1f 100%)",
        "text": "Skills two and three let kids trap a flattering Yes-Bot in the browser and teach a clueless alien named Zorp Nine.",
    },
    {
        "id": 5,
        "bg": "linear-gradient(160deg,#78350f 0%,#090d1f 100%)",
        "text": "And here is the twist: one in five sheets has zero AI errors, so kids learn real judgment, not blind doubt.",
    },
    {
        "id": 6,
        "bg": "linear-gradient(160deg,#4c1d95 0%,#090d1f 55%,#064e3b 100%)",
        "text": "It is free, zero P-I-I, and open source. Grab the kids AI skills repo and live playground in the link below!",
    },
]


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


async def generate_scene_voiceover(text: str, voice: str, rate: str, mp3_path: Path) -> list[dict]:
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, boundary="WordBoundary")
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


def synthesize_ambient_and_sfx(total_dur: float, scene_starts: list[float], wav_path: Path, sr: int = 44100) -> None:
    """Synthesize a warm, upbeat, royalty-free lo-fi synth chord bed + subtle scene chimes."""
    n_samples = int(total_dur * sr)
    # Uplifting I-V-vi-IV chord progression in C major (frequencies in Hz)
    chords = [
        (261.63, 329.63, 392.00),  # C major
        (196.00, 293.66, 392.00),  # G major
        (220.00, 261.63, 329.63),  # A minor
        (174.61, 261.63, 349.23),  # F major
    ]
    chime_times = scene_starts[1:]

    buf = bytearray()
    for i in range(n_samples):
        t = i / sr
        chord = chords[int(t / 4.0) % len(chords)]
        # Soft warm pad + subtle rhythmic pulse at 120 BPM
        pulse = 0.72 + 0.28 * math.sin(2.0 * math.pi * 2.0 * t)
        pad = sum(math.sin(2.0 * math.pi * f * t) for f in chord) / 3.0
        # Gentle bass root one octave below
        bass = 0.45 * math.sin(2.0 * math.pi * (chord[0] * 0.5) * t)
        val = (pad * 0.55 + bass * 0.45) * pulse * 0.10

        # Subtle bright chime at each scene transition
        for ct in chime_times:
            dt = t - ct
            if 0.0 <= dt < 0.28:
                env = math.exp(-dt * 14.0)
                val += env * 0.16 * (math.sin(2.0 * math.pi * 880.0 * dt) + 0.5 * math.sin(2.0 * math.pi * 1318.5 * dt))

        # Smooth fade in/out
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


def build_voiceover_and_timeline(out_dir: Path, voice: str, rate: str) -> tuple[dict, Path]:
    audio_dir = out_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    pause_gap = 0.38

    scenes_out = []
    all_words = []
    cursor = 0.0
    padded_wavs: list[Path] = []

    for spec in SCENE_SPECS:
        mp3_path = audio_dir / f"scene_{spec['id']:02d}.mp3"
        raw_words = asyncio.run(generate_scene_voiceover(spec["text"], voice, rate, mp3_path))
        dur = probe_duration(mp3_path)
        scene_dur = round(dur + pause_gap, 3)

        # Convert scene MP3 to normalized 44.1kHz WAV with exact trailing silence
        wav_path = audio_dir / f"scene_{spec['id']:02d}.wav"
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
            "id": spec["id"],
            "start": round(cursor, 3),
            "end": round(cursor + scene_dur, 3),
            "bg": spec["bg"],
            "text": spec["text"],
        })
        for w in raw_words:
            all_words.append({
                "scene": spec["id"],
                "word": w["word"],
                "start": round(cursor + w["start"], 3),
                "end": round(cursor + w["end"], 3),
            })
        cursor += scene_dur
        print(f"Voiceover scene {spec['id']}: {scene_dur:.2f}s ({len(raw_words)} words)")

    total_dur = round(cursor, 3)

    # Concatenate voiceover track
    concat_txt = audio_dir / "vo_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in padded_wavs) + "\n", encoding="utf-8")
    vo_only = audio_dir / "voiceover_only.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vo_only)],
        check=True,
        capture_output=True,
    )

    # Synthesize subtle ambient music bed + scene chimes
    bed_wav = audio_dir / "bed.wav"
    synthesize_ambient_and_sfx(total_dur, [s["start"] for s in scenes_out], bed_wav)

    # Mix voiceover (loud, crisp) + background bed (subtle) -> voiceover_mix.mp3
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

    timeline = {"total_duration": total_dur, "voice": voice, "scenes": scenes_out, "words": all_words}
    (out_dir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return timeline, mix_mp3


def render_mp4_stream(html_path: Path, timeline: dict, mix_mp3: Path, mp4_path: Path, fps: int) -> None:
    from playwright.sync_api import sync_playwright

    chrome_bin = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome_bin:
        raise RuntimeError("google-chrome or chromium not found in PATH.")

    total_frames = int(math.ceil(timeline["total_duration"] * fps))
    print(f"Rendering {total_frames} kinetic frames at {fps}fps ({WIDTH}x{HEIGHT}) into {mp4_path.name}...")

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
        browser = pw.chromium.launch(
            executable_path=chrome_bin,
            args=["--no-sandbox", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        page.goto(f"file://{html_path.resolve()}?capture=1", wait_until="load")
        page.evaluate("tl => window.setTimeline(tl)", timeline)

        # Save 1 representative keyframe per scene for quick visual QA too
        keyframe_dir = mp4_path.parent / "keyframes"
        keyframe_dir.mkdir(parents=True, exist_ok=True)
        mid_frames = {int(((s["start"] + s["end"]) * 0.52) * fps): s["id"] for s in timeline["scenes"]}

        assert ff_proc.stdin is not None
        for frame_idx in range(total_frames):
            t = frame_idx / fps
            page.evaluate("t => window.renderAtTime(t)", t)
            jpg_bytes = page.screenshot(type="jpeg", quality=92)
            ff_proc.stdin.write(jpg_bytes)
            if frame_idx in mid_frames:
                (keyframe_dir / f"scene_{mid_frames[frame_idx]:02d}_mid.jpg").write_bytes(jpg_bytes)
            if (frame_idx + 1) % (fps * 5) == 0 or frame_idx == total_frames - 1:
                print(f"  progress: {frame_idx + 1}/{total_frames} frames ({t:.1f}s)")

        browser.close()

    ff_proc.stdin.close()
    stderr_out = ff_proc.stderr.read().decode("utf-8", errors="replace") if ff_proc.stderr else ""
    ret = ff_proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed (code {ret}):\n{stderr_out[-1500:]}")
    print(f"SUCCESS! Rendered voiced kinetic YouTube Short MP4: {mp4_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 30fps kinetic animated YouTube Short MP4 with neural voiceover.")
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "out"))
    parser.add_argument("--voice", default="en-US-AriaNeural", help="Edge TTS neural voice (e.g., en-US-AriaNeural, en-US-GuyNeural).")
    parser.add_argument("--rate", default="+6%", help="Speech rate adjustment (e.g., +0%, +6%, +10%).")
    parser.add_argument("--fps", type=int, default=30, help="Output video frame rate (default: 30).")
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ERROR: ffmpeg and ffprobe are required in PATH.", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = Path(__file__).resolve().parent / "short-9x16.html"

    timeline, mix_mp3 = build_voiceover_and_timeline(out_dir, args.voice, args.rate)
    mp4_path = out_dir / "kids_ai_skills_short.mp4"
    render_mp4_stream(html_path, timeline, mix_mp3, mp4_path, fps=args.fps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
