"""Surgically re-render only Scene 8 (s8_close) with updated 31 tests + new prototypes and splice cleanly."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "dist" / "video_v2"
TIMELINE_PATH = WORK / "timeline.json"
STAGE = ROOT / "report" / "demo_stage.html"
MP4 = ROOT / "docs" / "demo-walkthrough.mp4"

FPS = 24
VOICE = "en-US-AndrewNeural"
NEW_S8_TEXT = (
    "We also added a unit-tested cited calculator and eleven-script Indic routing — GPU rerun pending. "
    "Explore recorded cases on GitHub Pages, or run python run underscore evaluation dot py to verify all thirty-one tests locally. "
    "LinkPatram. Connect the pages. Recover the context. Verify the answer."
)


def probe(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)], text=True
    ).strip())


async def synth_s8(pause: float = 0.7):
    mp3 = WORK / "audio" / "s8_close_v3.mp3"
    wav = WORK / "audio" / "s8_close_v3.wav"
    await edge_tts.Communicate(NEW_S8_TEXT, VOICE, rate="+14%").save(str(mp3))
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(wav)],
        check=True,
    )
    speech_dur = probe(wav)
    return wav, speech_dur, round(speech_dur + pause, 3)


def main():
    tl = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    s8_idx = next(i for i, s in enumerate(tl["scenes"]) if s["id"] == "s8_close")
    s8_start = float(tl["scenes"][s8_idx]["start"])

    wav, speech_dur, s8_dur = asyncio.run(synth_s8(pause=0.65))
    new_total = round(s8_start + s8_dur, 3)
    print(f"s8_close new speech={speech_dur:.2f}s scene={s8_dur:.2f}s | total={new_total:.2f}s ({new_total/60:.2f} min)")

    tl["scenes"][s8_idx]["text"] = NEW_S8_TEXT
    tl["scenes"][s8_idx]["speech_dur"] = round(speech_dur, 3)
    tl["scenes"][s8_idx]["pause"] = 0.65
    tl["scenes"][s8_idx]["dur"] = s8_dur
    tl["scenes"][s8_idx]["end"] = new_total
    tl["scenes"][s8_idx]["wav"] = str(wav)
    tl["total_dur"] = new_total
    TIMELINE_PATH.write_text(json.dumps(tl, indent=2), encoding="utf-8")

    # 1. Trim existing video strictly up to s8_start (frame-accurate re-encode of short tail join)
    head_mp4 = WORK / "head_s1_s7.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(MP4),
         "-t", f"{s8_start:.4f}",
         "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         str(head_mp4)],
        check=True,
    )

    # 2. Render only Scene 8 frames with padded audio
    s8_mp4 = WORK / "s8_patch.mp4"
    frames = int(round(s8_dur * FPS))
    print(f"Rendering Scene 8 patch: {frames} frames...")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-i", str(wav),
        "-af", "apad=pad_dur=0.65",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(s8_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(STAGE.as_uri(), wait_until="networkidle")
        page.evaluate("tl => window.setTimeline(tl)", tl)
        page.wait_for_timeout(150)
        for i in range(frames):
            t = s8_start + i / FPS
            page.evaluate(f"window.renderAt({t:.4f})")
            assert proc.stdin is not None
            proc.stdin.write(page.screenshot(type="jpeg", quality=92))
            if i == int(frames * 0.85):
                prev = WORK / "s8_patch_preview.jpg"
                page.screenshot(path=str(prev), type="jpeg", quality=88)
        b.close()
    assert proc.stdin is not None
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg s8 render failed")

    # 3. Concatenate head + s8_patch into final MP4
    concat_txt = WORK / "concat_patch.txt"
    concat_txt.write_text(f"file '{head_mp4.as_posix()}'\nfile '{s8_mp4.as_posix()}'\n", encoding="utf-8")
    out_tmp = WORK / "demo_updated.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(out_tmp)],
        check=True,
    )
    out_tmp.replace(MP4)
    print(f"UPDATED MP4: {MP4} ({MP4.stat().st_size/(1024*1024):.2f} MB, duration={probe(MP4):.2f}s)")


if __name__ == "__main__":
    main()
