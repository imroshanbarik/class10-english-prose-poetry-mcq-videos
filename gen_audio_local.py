# -*- coding: utf-8 -*-
"""
Blazing-fast local ONNX male Indian English voiceover generator
using sulabhkatiyar/indic-tiny-tts-english (24 kHz, RTF ~0.10).
"""
import argparse, os, sys, time
import numpy as np
import soundfile as sf

MODEL_DIR = "/home/antigravity/.cache/huggingface/hub/models--sulabhkatiyar--indic-tiny-tts-english/snapshots/c2b1dd7607a2198483a7373a4d861e6663cc1c7c"
REPO_DIR = "/home/antigravity/imroshanbarik/class10-english-prose-poetry-mcq-videos"
sys.path.insert(0, MODEL_DIR)
sys.path.insert(0, REPO_DIR)

from indic_tiny_tts import TinyTTSOnnx
from build_all_chapters import (
    load_all_chapters, CHAPTER_META, WORK_ROOT, SR,
    clean_tts, make_intro_tts, make_outro_tts, normalize_audio, make_sfx,
)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", default="3,4,5,6,7,8,9,10")
    args = ap.parse_args()
    ch_nums = [int(x) for x in args.chapters.split(",") if x.strip()]
    chapters = load_all_chapters()
    make_sfx(os.path.join(WORK_ROOT, "_shared_sfx"))

    t0 = time.time()
    print(f"Loading TinyTTSOnnx (sulabhkatiyar/indic-tiny-tts-english, male)...", flush=True)
    tts = TinyTTSOnnx.from_pretrained(MODEL_DIR)

    for num in ch_nums:
        ch = chapters[num]
        meta = CHAPTER_META[num]
        adir = os.path.join(WORK_ROOT, meta["slug"], "audio")
        os.makedirs(adir, exist_ok=True)
        jobs = [("intro", make_intro_tts(num, ch, meta), 42 + num)]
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
                100 + num * 100 + qid,
            ))
            jobs.append((
                f"a{qid:02d}",
                f"The correct answer is Option {q['answer']}, {clean_tts(o[q['answer']])}. "
                f"{clean_tts(q['explanation'])}",
                5000 + num * 100 + qid,
            ))
        jobs.append(("outro", make_outro_tts(num, ch, meta), 9000 + num))

        ct = time.time()
        total_sec = 0.0
        for key, text, seed in jobs:
            fp = os.path.join(adir, f"{key}.wav")
            if os.path.exists(fp) and os.path.getsize(fp) > 4000:
                total_sec += sf.info(fp).duration
                continue
            wav = normalize_audio(tts.synthesize(text, voice="male", speed=0.95, seed=seed))
            sf.write(fp, wav, SR, subtype="PCM_16")
            total_sec += len(wav) / float(SR)
        print(f"[AUDIO] Ch {num:02d}: {len(jobs)} clips, {total_sec/60:.2f} min speech in {time.time()-ct:.1f}s (total {time.time()-t0:.1f}s)", flush=True)

if __name__ == "__main__":
    main()
