#!/usr/bin/env python3
"""Render editable 9:16 YouTube Short scenes from short-9x16.html into PNGs,
an animated WebP preview (via Pillow), and an upload-ready MP4 (if ffmpeg is installed).

Usage:
    python3 docs/video/render_short.py [--out-dir docs/video/out] [--fps 30]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

SCENE_DURATIONS = [4.5, 5.5, 6.0, 5.5, 5.5, 5.5, 5.5]
WIDTH, HEIGHT = 1080, 1920


def find_chrome() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(candidate)
        if found:
            return found
    raise RuntimeError("No Chrome/Chromium binary found in PATH.")


def capture_scenes(html_path: Path, frames_dir: Path) -> list[Path]:
    chrome = find_chrome()
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths: list[Path] = []
    for idx in range(len(SCENE_DURATIONS)):
        out_png = frames_dir / f"scene_{idx:02d}.png"
        url = f"file://{html_path.resolve()}?capture=1&scene={idx}"
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                f"--window-size={WIDTH},{HEIGHT}",
                f"--screenshot={out_png}",
                url,
            ],
            check=True,
            capture_output=True,
        )
        frame_paths.append(out_png)
        print(f"Captured {out_png.name} ({WIDTH}x{HEIGHT})")
    return frame_paths


def build_animated_webp(frame_paths: list[Path], webp_path: Path, scale: float = 0.5) -> None:
    """Build a crisp, lightweight animated WebP preview with smooth crossfades."""
    target_size = (int(WIDTH * scale), int(HEIGHT * scale))
    slides = [Image.open(p).convert("RGB").resize(target_size, Image.Resampling.LANCZOS) for p in frame_paths]
    frames: list[Image.Image] = []
    durations_ms: list[int] = []

    for i, img in enumerate(slides):
        hold_ms = int((SCENE_DURATIONS[i] - 0.3) * 1000)
        frames.append(img)
        durations_ms.append(max(500, hold_ms))
        if i + 1 < len(slides):
            nxt = slides[i + 1]
            for step in (0.33, 0.66):
                frames.append(Image.blend(img, nxt, step))
                durations_ms.append(120)

    frames[0].save(
        webp_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations_ms,
        loop=0,
        quality=82,
        method=4,
    )
    print(f"Exported animated WebP preview: {webp_path}")


def build_mp4_with_ffmpeg(frame_paths: list[Path], mp4_path: Path, fps: int = 30) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print(
            "NOTE: 'ffmpeg' not installed — skipped MP4 encode. "
            "Install with `sudo apt install -y ffmpeg` and re-run to export a 1080x1920 YouTube Short MP4.",
            file=sys.stderr,
        )
        return False

    concat_file = mp4_path.parent / "concat.txt"
    lines = []
    for p, dur in zip(frame_paths, SCENE_DURATIONS):
        lines.append(f"file '{p.resolve()}'")
        lines.append(f"duration {dur}")
    lines.append(f"file '{frame_paths[-1].resolve()}'")
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-vf", f"fps={fps},format=yuv420p",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(mp4_path),
        ],
        check=True,
        capture_output=True,
    )
    print(f"Exported YouTube Short MP4: {mp4_path}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 9:16 YouTube Short assets from short-9x16.html.")
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "out"))
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    html_path = Path(__file__).resolve().parent / "short-9x16.html"
    out_dir = Path(args.out_dir)
    frames = capture_scenes(html_path, out_dir / "frames")
    build_animated_webp(frames, out_dir / "kids_ai_skills_short_preview.webp")
    build_mp4_with_ffmpeg(frames, out_dir / "kids_ai_skills_short.mp4", fps=args.fps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
