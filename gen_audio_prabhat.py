# -*- coding: utf-8 -*-
"""
Generates 100% genuine Microsoft Neural TTS `en-IN-PrabhatNeural` audio clips
(exact same male Indian English teacher voice used in Ch 1 & Ch 2!) for
Class 10 English Prose & Poetry Chapters 3-10.

Features:
- Clears/guards against mixing with old indic-tiny-tts-english clips via .voice_engine marker
- Serial concurrency=1 with polite spacing to minimize close-code 1006 drops
- Up to 20 retries with smooth backoff per clip
- Skips already-completed valid WAVs so any interrupted run resumes seamlessly
"""
import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
import numpy as np
import soundfile as sf
import edge_tts

REPO_DIR = "/home/antigravity/imroshanbarik/class10-english-prose-poetry-mcq-videos"
sys.path.insert(0, REPO_DIR)
from build_all_chapters import (
    load_all_chapters, CHAPTER_META, WORK_ROOT, SR,
    clean_tts, make_intro_tts, make_outro_tts, normalize_audio, make_sfx,
)

VOICE = "en-IN-PrabhatNeural"
RATE = "-4%"
PITCH = "+0Hz"


async def synth_clip(adir: str, key: str, text: str) -> float:
    mp3_path = os.path.join(adir, f"{key}.mp3")
    wav_path = os.path.join(adir, f"{key}.wav")
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
        return sf.info(wav_path).duration

    for attempt in range(20):
        try:
            if os.path.exists(mp3_path):
                os.remove(mp3_path)
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
            await comm.save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 1000:
                break
            raise RuntimeError("Empty/tiny mp3 returned")
        except Exception as e:
            if attempt == 19:
                raise
            wait_s = min(15.0, 1.8 + attempt * 1.1)
            print(f"    [retry {attempt+1}/20] {key} (wait {wait_s:.1f}s): {type(e).__name__}", flush=True)
            await asyncio.sleep(wait_s)

    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_path, "-ar", str(SR), "-ac", "1", "-f", "wav", wav_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    os.remove(mp3_path)
    data, _ = sf.read(wav_path, dtype="float32")
    wav = normalize_audio(data)
    sf.write(wav_path, wav, SR, subtype="PCM_16")
    await asyncio.sleep(0.8)
    return len(wav) / float(SR)


async def run_chapter(chapters, num: int):
    ch = chapters[num]
    meta = CHAPTER_META[num]
    adir = os.path.join(WORK_ROOT, meta["slug"], "audio")
    os.makedirs(adir, exist_ok=True)
    marker = os.path.join(adir, ".voice_engine")
    if not (os.path.exists(marker) and open(marker).read().strip() == VOICE):
        # Remove any old non-Prabhat audio so zero mixing ever happens
        for fn in os.listdir(adir):
            if fn.endswith((".wav", ".mp3", ".json")):
                os.remove(os.path.join(adir, fn))
        with open(marker, "w", encoding="utf-8") as f:
            f.write(VOICE + "\n")
        print(f"[INIT] Cleared old audio for Ch {num:02d}; locked marker to {VOICE}", flush=True)

    jobs = [("intro", make_intro_tts(num, ch, meta))]
    for q in ch["questions"]:
        qid = q["id"]
        o = q["options"]
        jobs.append((
            f"q{qid:02d}",
            f"Question number {qid}. {clean_tts(q['question'])} "
            f"Your options are: Option A, {clean_tts(o['A'])}. "
            f"Option B, {clean_tts(o['B'])}. "
            f"Option C, {clean_tts(o['C'])}. "
            f"Option D, {clean_tts(o['D'])}.",
        ))
        jobs.append((
            f"a{qid:02d}",
            f"The correct answer is Option {q['answer']}, {clean_tts(o[q['answer']])}. "
            f"{clean_tts(q['explanation'])}",
        ))
    jobs.append(("outro", make_outro_tts(num, ch, meta)))

    t0 = time.time()
    durs = {}
    for i, (key, txt) in enumerate(jobs, 1):
        d = await synth_clip(adir, key, txt)
        durs[key] = round(d, 3)
        if i % 5 == 0 or i == 1 or i == len(jobs):
            print(f"  [Ch {num:02d}] {i}/{len(jobs)} ({key}={d:.1f}s) elapsed={time.time()-t0:.1f}s", flush=True)
    with open(os.path.join(adir, "durations.json"), "w", encoding="utf-8") as f:
        json.dump(durs, f, indent=2)
    print(f"[DONE] Ch {num:02d}: {len(jobs)}/{len(jobs)} {VOICE} clips, {sum(durs.values())/60:.2f} min speech in {time.time()-t0:.1f}s", flush=True)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", required=True)
    args = ap.parse_args()
    ch_nums = [int(x) for x in args.chapters.split(",") if x.strip()]
    chapters = load_all_chapters()
    make_sfx(os.path.join(WORK_ROOT, "_shared_sfx"))
    for num in ch_nums:
        await run_chapter(chapters, num)


if __name__ == "__main__":
    asyncio.run(main())
