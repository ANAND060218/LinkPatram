"""Generate high-quality neural male voiceover + real PDF & UI assets for the LinkPatram demo video."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts
import pymupdf
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "dist" / "video_v2"
AUDIO_DIR = WORK / "audio"
ASSET_DIR = WORK / "assets"

VOICE = "en-US-AndrewNeural"
RATE = "-1%"

# Punchy, natural, researcher-style narration — zero robotic filler, every number verified.
SCENES = [
    {
        "id": "s1_hook",
        "pause": 0.9,
        "text": (
            "In Indian government PDFs, the paragraph asking the rule can live on page twelve, "
            "while the actual answer sits in an annexure twenty-two pages later. "
            "Standard RAG grabs the two highest-scoring pages independently, and drops the annexure. "
            "This is LinkPatram — structure-aware, multilingual document retrieval built on BharatGen."
        ),
    },
    {
        "id": "s2_arch",
        "pause": 0.8,
        "text": (
            "Here is how the pipeline works. "
            "Patram 1.5-7B reads every page image. "
            "Next, we build a strict same-document cross-reference graph — keeping only unambiguous links. "
            "Param2-Embedding-1.4B fuses with BM25 in a hybrid index. "
            "And finally, Patram re-reads the paired page images and returns verified citations. "
            "Across four Kaggle iterations, we evaluated thirteen full PDFs, one hundred and eighty-five pages, "
            "ninety-three questions, and five hundred and fifty-eight GPU predictions."
        ),
    },
    {
        "id": "s3_rbi",
        "pause": 0.9,
        "text": (
            "Watch this real RBI Master Direction example at a fixed two-page budget. "
            "The standard hybrid baseline retrieves pages seven and six — missing Annex I, and returning Not Found. "
            "LinkPatram follows the explicit reference from page seven straight to page twelve. "
            "Same two-page budget, completely different outcome: Patram reads the exact unit — rupees crore — "
            "marked Supported, with a verified citation to Image two."
        ),
    },
    {
        "id": "s4_tamil",
        "pause": 0.9,
        "text": (
            "Now ask a question in Tamil over an English Union Budget Speech. "
            "The baseline lands on pages twelve and forty-one — missing the annexure and returning the wrong text. "
            "Our script-adaptive retriever weights Param2 at eighty percent, follows the twenty-two-page jump "
            "from paragraph thirty-seven on page twelve to Annexure E on page thirty-four, "
            "and returns the exact count: five."
        ),
    },
    {
        "id": "s5_fix",
        "pause": 0.8,
        "text": (
            "In Version Two, our strict validator rejected twelve to twenty answers per system "
            "because Patram visually read the printed page number — twenty-nine — instead of the physical PDF page, thirty-three. "
            "In Version Three, we switched to deterministic one-based image indices mapped safely back to physical pages. "
            "Zero invented citations. Errors dropped from twenty down to zero across all five hundred and fifty-eight rows, "
            "and hybrid structural exact match more than doubled — from thirty point eight to sixty-three point five percent."
        ),
    },
    {
        "id": "s6_metrics",
        "pause": 0.9,
        "text": (
            "Here are the audited BharatCrossRef-v2 numbers across fifty-two answerable questions at a fixed two-page budget. "
            "Complete evidence recall climbed from thirty-six point five percent with BM25, "
            "to fifty-seven point seven with hybrid flat, sixty-three point five with the graph, "
            "and sixty-nine point two with adaptive retrieval. "
            "On cross-reference queries alone, it hit eighty-seven point five percent. "
            "On Tamil queries over English PDFs, it jumped from fifteen point four to seventy-three point one percent. "
            "And graph expansion lifted every reader we tested fairly — PyMuPDF, Tesseract, and Patram — by three point eight to five point eight points."
        ),
    },
    {
        "id": "s7_unseen",
        "pause": 0.9,
        "text": (
            "To test unseen documents, we ran Version Four on two ISRO brochures — twenty pages, fourteen questions, "
            "eleven hundred and seven seconds on dual T4 GPUs. "
            "When the text layer was removed via rasterization, PyMuPDF collapsed to twenty-five percent complete evidence. "
            "Tesseract tied retrieval, while Patram with our graph achieved one hundred percent evidence recall, "
            "ninety-one point seven percent exact match, perfect one point zero abstention F1, and zero errors. "
            "And we are honest about limits: one cross-document addition missed, V3 header inheritance stayed at zero pages, "
            "MMLongBench strict EM was zero of eleven, and six pages overlap across splits."
        ),
    },
    {
        "id": "s8_close",
        "pause": 1.2,
        "text": (
            "Judges can explore every recorded case right now in the live Evidence Studio or on GitHub Pages — "
            "side-by-side PDFs, method comparisons, and local CPU upload for new documents. "
            "Run python run underscore evaluation dot py to verify all twenty-three tests and recompute every metric locally. "
            "LinkPatram. Connect the pages. Recover the context. Verify the answer."
        ),
    },
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_all():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    meta = []
    t_cursor = 0.0
    for sc in SCENES:
        mp3 = AUDIO_DIR / f"{sc['id']}.mp3"
        wav = AUDIO_DIR / f"{sc['id']}.wav"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate=RATE)
        await comm.save(str(mp3))
        # Convert to 48kHz stereo WAV with subtle loudness normalization
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(mp3),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ar", "48000", "-ac", "2",
                str(wav),
            ],
            check=True,
        )
        speech_dur = probe_duration(wav)
        scene_dur = round(speech_dur + sc["pause"], 3)
        meta.append({
            "id": sc["id"],
            "text": sc["text"],
            "speech_dur": round(speech_dur, 3),
            "pause": sc["pause"],
            "dur": scene_dur,
            "start": round(t_cursor, 3),
            "end": round(t_cursor + scene_dur, 3),
            "wav": str(wav),
        })
        print(f"  {sc['id']:12s} speech={speech_dur:5.2f}s  scene={scene_dur:5.2f}s  [{t_cursor:6.2f} -> {t_cursor+scene_dur:6.2f}]")
        t_cursor += scene_dur

    # Concatenate with exact silence padding into master_audio.wav
    concat_inputs = []
    filter_parts = []
    for i, m in enumerate(meta):
        concat_inputs += ["-i", m["wav"]]
        pad_ms = int(round(m["pause"] * 1000))
        filter_parts.append(f"[{i}:a]apad=pad_dur={m['pause']:.3f}[a{i}]")
    chain = "".join(f"[a{i}]" for i in range(len(meta)))
    filter_str = ";".join(filter_parts) + f";{chain}concat=n={len(meta)}:v=0:a=1[aout]"
    master = AUDIO_DIR / "master_audio.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *concat_inputs, "-filter_complex", filter_str, "-map", "[aout]", "-ar", "48000", "-ac", "2", str(master)],
        check=True,
    )
    total_dur = probe_duration(master)
    print(f"Master audio: {total_dur:.2f}s ({total_dur/60:.2f} min)")
    (WORK / "timeline.json").write_text(
        json.dumps({"voice": VOICE, "total_dur": round(total_dur, 3), "scenes": meta}, indent=2),
        encoding="utf-8",
    )


def render_pdf_assets():
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("data/bharatcrossref_v2/pdfs/rbi_msme_master_direction_2026.pdf", 6, "rbi_p6.jpg"),
        ("data/bharatcrossref_v2/pdfs/rbi_msme_master_direction_2026.pdf", 7, "rbi_p7.jpg"),
        ("data/bharatcrossref_v2/pdfs/rbi_msme_master_direction_2026.pdf", 12, "rbi_p12.jpg"),
        ("data/bharatcrossref_v2/pdfs/budget_speech_2025_26.pdf", 12, "budget_p12.jpg"),
        ("data/bharatcrossref_v2/pdfs/budget_speech_2025_26.pdf", 33, "budget_p33.jpg"),
        ("data/bharatcrossref_v2/pdfs/budget_speech_2025_26.pdf", 34, "budget_p34.jpg"),
        ("data/bharatcrossref_v2/pdfs/budget_speech_2025_26.pdf", 41, "budget_p41.jpg"),
        ("data/unseen_v4/pdfs/aditya_l1.pdf", 2, "aditya_p2.jpg"),
        ("data/unseen_v4/pdfs/chandrayaan3.pdf", 8, "chandrayaan_p8.jpg"),
    ]
    for rel, pg, name in targets:
        with pymupdf.open(ROOT / rel) as d:
            pix = d[pg - 1].get_pixmap(dpi=130, colorspace=pymupdf.csRGB)
            (ASSET_DIR / name).write_bytes(pix.tobytes("jpeg", jpg_quality=88))
            print(f"  Asset: {name} ({pix.width}x{pix.height})")


def capture_live_ui():
    demo_html = ROOT / "docs" / "index.html"
    out_img = ASSET_DIR / "live_demo.jpg"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
        page.goto(demo_html.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(400)
        page.screenshot(path=str(out_img), type="jpeg", quality=90)
        browser.close()
    print(f"  Asset: live_demo.jpg ({out_img.stat().st_size//1024} KB)")


if __name__ == "__main__":
    print("1/3 Rendering real PDF page assets...")
    render_pdf_assets()
    print("2/3 Capturing real Evidence Demo screenshot...")
    capture_live_ui()
    print(f"3/3 Synthesizing neural male voiceover ({VOICE})...")
    asyncio.run(synth_all())
    print("DONE!")
