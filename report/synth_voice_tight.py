"""Synthesize crisp, under-3-minute neural male voiceover + timeline for LinkPatram demo video."""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "dist" / "video_v2"
AUDIO_DIR = WORK / "audio"

VOICE = "en-US-AndrewNeural"
RATE = "+10%"

# Tight, energetic, strictly-under-3-minute (~160s) researcher narration. Every metric verified.
SCENES = [
    {
        "id": "s1_hook",
        "pause": 0.55,
        "text": (
            "In Indian government PDFs, the rule sits on page twelve, while the answer hides in an annexure twenty-two pages later. "
            "Flat RAG grabs nearby pages and drops the annexure. "
            "This is LinkPatram — structure-aware multilingual retrieval built on BharatGen."
        ),
    },
    {
        "id": "s2_arch",
        "pause": 0.55,
        "text": (
            "Four isolated stages on dual T4 GPUs. "
            "Patram 1.5-7B reads every page image. "
            "We link unambiguous same-document cross-references into a graph. "
            "Param2-Embedding-1.4B fuses with BM25. "
            "And Patram re-reads the two paired images for verified citations. "
            "Across four runs — thirteen PDFs, one hundred eighty-five pages, ninety-three questions, "
            "and five hundred fifty-eight audited GPU predictions."
        ),
    },
    {
        "id": "s3_rbi",
        "pause": 0.55,
        "text": (
            "Look at this real RBI Master Direction query at a fixed two-page budget. "
            "The hybrid baseline picks pages seven and six — missing Annex I, and returning Not Found. "
            "LinkPatram follows the reference from page seven to page twelve. "
            "Same two-page budget: Patram reads the exact unit — rupees crore — Supported, citing Image two."
        ),
    },
    {
        "id": "s4_tamil",
        "pause": 0.55,
        "text": (
            "Now ask in Tamil over an English Budget Speech. "
            "The baseline pulls pages twelve and forty-one — returning the wrong text. "
            "Adaptive fusion weights Param2 at eighty percent, jumps twenty-two pages from page twelve to Annexure E on page thirty-four, "
            "and nails the exact count: five."
        ),
    },
    {
        "id": "s5_fix",
        "pause": 0.55,
        "text": (
            "Version Two rejected up to twenty answers per system because Patram read the printed page number, twenty-nine, "
            "instead of physical PDF page thirty-three. "
            "Version Three uses deterministic one-based image indices mapped back to physical pages. "
            "Zero invented citations. Errors fell from twenty to zero across all five hundred fifty-eight rows, "
            "lifting exact match from thirty point eight to sixty-three point five percent."
        ),
    },
    {
        "id": "s6_metrics",
        "pause": 0.55,
        "text": (
            "On BharatCrossRef-v2, complete evidence recall rose from thirty-six point five percent with BM25, "
            "to fifty-seven point seven hybrid flat, sixty-three point five with the graph, and sixty-nine point two adaptive. "
            "Cross-reference queries hit eighty-seven point five percent. "
            "Tamil over English PDFs jumped from fifteen point four to seventy-three point one. "
            "And the graph boosted PyMuPDF, Tesseract, and Patram alike — by three point eight to five point eight points."
        ),
    },
    {
        "id": "s7_unseen",
        "pause": 0.55,
        "text": (
            "On two unseen ISRO brochures — rasterized with zero text layer — Version Four ran in eleven hundred and seven seconds on T4 GPUs. "
            "PyMuPDF collapsed to twenty-five percent. "
            "Tesseract tied retrieval, while Patram plus our graph scored one hundred percent recall, ninety-one point seven exact match, "
            "perfect one point zero abstention F1, and zero errors. "
            "We also report limits honestly: one arithmetic miss on ISRO-12, zero V3 header inheritances, and zero of eleven strict EM on MMLongBench."
        ),
    },
    {
        "id": "s8_close",
        "pause": 0.85,
        "text": (
            "Explore every recorded case on GitHub Pages or in the local Evidence Studio with live CPU PDF upload. "
            "Run python run underscore evaluation dot py to verify all twenty-three tests locally. "
            "LinkPatram. Connect the pages. Recover the context. Verify the answer."
        ),
    },
]


def probe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
        ).strip()
    )


async def synth_all():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    meta = []
    t_cursor = 0.0
    for sc in SCENES:
        mp3 = AUDIO_DIR / f"{sc['id']}_v2.mp3"
        wav = AUDIO_DIR / f"{sc['id']}_v2.wav"
        comm = edge_tts.Communicate(sc["text"], VOICE, rate=RATE)
        await comm.save(str(mp3))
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

    concat_inputs = []
    filter_parts = []
    for i, m in enumerate(meta):
        concat_inputs += ["-i", m["wav"]]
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
        json.dumps({"voice": VOICE, "rate": RATE, "total_dur": round(total_dur, 3), "scenes": meta}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    print(f"Synthesizing crisp under-3-min male voiceover ({VOICE} @ {RATE})...")
    asyncio.run(synth_all())
