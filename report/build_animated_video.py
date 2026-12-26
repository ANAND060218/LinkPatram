"""Deterministically render the animated 1080p LinkPatram walkthrough video into docs/demo-walkthrough.mp4."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "dist" / "video_v2"
TIMELINE = WORK / "timeline.json"
AUDIO = WORK / "audio" / "master_audio.wav"
STAGE = ROOT / "report" / "demo_stage.html"
OUT_MP4 = ROOT / "docs" / "demo-walkthrough.mp4"

FPS = 24
WIDTH = 1920
HEIGHT = 1080


def render():
    tl = json.loads(TIMELINE.read_text(encoding="utf-8"))
    total_dur = float(tl["total_dur"])
    total_frames = int(round(total_dur * FPS))
    print(f"Rendering {total_frames} frames ({total_dur:.2f}s @ {FPS}fps, {WIDTH}x{HEIGHT})...")

    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe",
        "-vcodec", "mjpeg",
        "-framerate", str(FPS),
        "-i", "-",
        "-i", str(AUDIO),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.perf_counter()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page.goto(STAGE.as_uri(), wait_until="networkidle")
        page.evaluate("tl => window.setTimeline(tl)", tl)
        page.wait_for_timeout(200)

        for i in range(total_frames):
            t = i / FPS
            page.evaluate(f"window.renderAt({t:.4f})")
            jpg = page.screenshot(type="jpeg", quality=92)
            assert proc.stdin is not None
            proc.stdin.write(jpg)
            if (i + 1) % 240 == 0 or i + 1 == total_frames:
                elapsed = time.perf_counter() - t0
                fps_eff = (i + 1) / max(0.01, elapsed)
                eta = (total_frames - (i + 1)) / max(0.1, fps_eff)
                print(f"  frame {i+1:4d}/{total_frames} ({(i+1)/total_frames*100:5.1f}%) | {fps_eff:4.1f} f/s | ETA {eta:4.0f}s")

        browser.close()

    assert proc.stdin is not None
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg exited with {rc}")

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"COMPLETE: {OUT_MP4} ({size_mb:.2f} MB) in {time.perf_counter()-t0:.1f}s")


if __name__ == "__main__":
    render()
