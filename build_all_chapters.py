# -*- coding: utf-8 -*-
"""
Unified 1080p MCQ Video Pipeline for ALL 10 BSE Odisha Class 10 English (SLE)
Prose & Poetry Chapters (265 verified MCQs) — Roshan Barik (@roshanbarik).

Stages:
  python3 build_all_chapters.py --stage thumbs
  python3 build_all_chapters.py --stage slides --chapters 3,4,5,6,7,8,9,10
  python3 build_all_chapters.py --stage audio  --chapters 3,4,5,6
  python3 build_all_chapters.py --stage video  --chapters 3,4,5,6,7,8,9,10
"""
import argparse
import asyncio
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import numpy as np
import soundfile as sf

REPO_DIR = "/home/antigravity/imroshanbarik/class10-english-prose-poetry-mcq-videos"
SRC_TS = "/home/antigravity/imroshanbarik/english10-roshan/src/data/prosePoetryChapters.ts"
ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c1c6ed58-e1d0-475a-9195-c1a4c0b8608f"
WORK_ROOT = "/home/antigravity/.cache/eng10_videos_build"
OUT_ROOT = os.path.join(REPO_DIR, "chapters")
os.makedirs(WORK_ROOT, exist_ok=True)
os.makedirs(OUT_ROOT, exist_ok=True)

sys.path.insert(0, REPO_DIR)
from exp_part1 import EXPLANATIONS as EXP1
from exp_part2 import EXPLANATIONS as EXP2
ALL_EXP = {**EXP1, **EXP2}

VOICE = "en-IN-PrabhatNeural"
RATE = "-4%"
PITCH = "+0Hz"
SR = 24000
LETTERS = ["A", "B", "C", "D"]

CHAPTER_META = {
    3: {
        "slug": "ch03_at_the_high_school",
        "mp4": "ch03_at_the_high_school_26_mcq_1080p.mp4",
        "genre": "PROSE",
        "short_author": "M.K. Gandhi",
        "bg": os.path.join(ART_DIR, "ch3_high_school_bg_1798602226472.jpg"),
        "thumb_title": 'At the<br><span class="accent">High School</span>',
        "thumb_sub": "M.K. Gandhi • Prose • BSE Odisha",
        "accent": "#FBBF24",
        "glow": "rgba(251,191,36,0.55)",
        "tts_author": "M. K. Gandhi",
        "tts_title": "At the High School",
        "next_label": "Chapter 4, The Solitary Reaper, by William Wordsworth",
        "next_short": "Chapter 4, The Solitary Reaper!",
    },
    4: {
        "slug": "ch04_the_solitary_reaper",
        "mp4": "ch04_the_solitary_reaper_27_mcq_1080p.mp4",
        "genre": "POETRY",
        "short_author": "William Wordsworth",
        "bg": os.path.join(ART_DIR, "ch4_solitary_reaper_bg_1798602225023.jpg"),
        "thumb_title": 'The Solitary<br><span class="accent">Reaper</span>',
        "thumb_sub": "William Wordsworth • Poetry • BSE Odisha",
        "accent": "#4ADE80",
        "glow": "rgba(74,222,128,0.55)",
        "tts_author": "William Wordsworth",
        "tts_title": "The Solitary Reaper",
        "next_label": "Chapter 5, Festivals of North-East India",
        "next_short": "Chapter 5, Festivals of North-East India!",
    },
    5: {
        "slug": "ch05_festivals_of_northeast_india",
        "mp4": "ch05_festivals_of_northeast_india_30_mcq_1080p.mp4",
        "genre": "PROSE",
        "short_author": "Cultural Heritage",
        "bg": os.path.join(ART_DIR, "ch5_ne_festivals_bg_1798602231575.jpg"),
        "thumb_title": 'Festivals of<br><span class="accent">North-East</span><br>India',
        "thumb_sub": "Cultural Heritage • Prose • BSE Odisha",
        "accent": "#FB923C",
        "glow": "rgba(251,146,60,0.55)",
        "tts_author": "Cultural Heritage",
        "tts_title": "Festivals of North-East India",
        "next_label": "Chapter 6, Air Pollution: A Hidden Menace",
        "next_short": "Chapter 6, Air Pollution: A Hidden Menace!",
    },
    6: {
        "slug": "ch06_air_pollution",
        "mp4": "ch06_air_pollution_28_mcq_1080p.mp4",
        "genre": "PROSE",
        "short_author": "Environment",
        "bg": os.path.join(ART_DIR, "ch6_air_pollution_bg_1798602225556.jpg"),
        "thumb_title": 'Air <span class="accent">Pollution</span><br><span style="font-size:66px;color:#E2E8F0;">A Hidden Menace</span>',
        "thumb_sub": "Environmental Awareness • Prose • BSE Odisha",
        "accent": "#38BDF8",
        "glow": "rgba(56,189,248,0.55)",
        "tts_author": "Environmental Awareness",
        "tts_title": "Air Pollution, A Hidden Menace",
        "next_label": "Chapter 7, Village Song, by Sarojini Naidu",
        "next_short": "Chapter 7, Village Song!",
    },
    7: {
        "slug": "ch07_village_song",
        "mp4": "ch07_village_song_25_mcq_1080p.mp4",
        "genre": "POETRY",
        "short_author": "Sarojini Naidu",
        "bg": os.path.join(ART_DIR, "ch7_village_song_bg_1798602313327.jpg"),
        "thumb_title": 'Village<br><span class="accent">Song</span>',
        "thumb_sub": "Sarojini Naidu • Poetry • BSE Odisha",
        "accent": "#F472B6",
        "glow": "rgba(244,114,182,0.55)",
        "tts_author": "Sarojini Naidu",
        "tts_title": "Village Song",
        "next_label": "Chapter 8, The Flower School, by Rabindranath Tagore",
        "next_short": "Chapter 8, The Flower School!",
    },
    8: {
        "slug": "ch08_the_flower_school",
        "mp4": "ch08_the_flower_school_24_mcq_1080p.mp4",
        "genre": "POETRY",
        "short_author": "Rabindranath Tagore",
        "bg": os.path.join(ART_DIR, "ch8_flower_school_bg_1798602309737.jpg"),
        "thumb_title": 'The Flower<br><span class="accent">School</span>',
        "thumb_sub": "Rabindranath Tagore • Poetry • BSE Odisha",
        "accent": "#FACC15",
        "glow": "rgba(250,204,21,0.55)",
        "tts_author": "Rabindranath Tagore",
        "tts_title": "The Flower School",
        "next_label": "Chapter 9, From the Formalin Jar, by Doctor Reeta S. Mani",
        "next_short": "Chapter 9, From the Formalin Jar!",
    },
    9: {
        "slug": "ch09_from_the_formalin_jar",
        "mp4": "ch09_from_the_formalin_jar_25_mcq_1080p.mp4",
        "genre": "POETRY",
        "short_author": "Dr. Reeta S. Mani",
        "bg": os.path.join(ART_DIR, "ch9_formalin_jar_bg_1798602317764.jpg"),
        "thumb_title": 'From the<br><span class="accent">Formalin Jar</span>',
        "thumb_sub": "Dr. Reeta S. Mani • Poetry • BSE Odisha",
        "accent": "#38BDF8",
        "glow": "rgba(56,189,248,0.55)",
        "tts_author": "Doctor Reeta S. Mani",
        "tts_title": "From the Formalin Jar",
        "next_label": "Chapter 10, School's Goodbye, by Lord Eustace Percy",
        "next_short": "Chapter 10, School's Goodbye!",
    },
    10: {
        "slug": "ch10_schools_goodbye",
        "mp4": "ch10_schools_goodbye_25_mcq_1080p.mp4",
        "genre": "PROSE",
        "short_author": "Lord Eustace Percy",
        "bg": os.path.join(ART_DIR, "ch10_schools_goodbye_bg_1798602309929.jpg"),
        "thumb_title": 'School’s<br><span class="accent">Goodbye</span>',
        "thumb_sub": "Lord Eustace Percy • Prose • BSE Odisha",
        "accent": "#FBBF24",
        "glow": "rgba(251,191,36,0.55)",
        "tts_author": "Lord Eustace Percy",
        "tts_title": "School's Goodbye",
        "next_label": "the Non-Detailed chapters starting with A Tiger in the House",
        "next_short": "Non-Detailed Ch 1, A Tiger in the House!",
    },
}


def load_all_chapters():
    ts = open(SRC_TS, encoding="utf-8").read()
    chunks = re.split(r"\n  \{\s*\n    id:\s*", ts)[1:]
    result = {}
    for ch in chunks:
        num = int(re.search(r"number:\s*(\d+)", ch).group(1))
        title = re.search(r"title:\s*(['\"])(.*?)\1", ch).group(2)
        subtitle = re.search(r"subtitle:\s*(['\"])(.*?)\1", ch).group(2)
        qs = []
        for idx, qb in enumerate(re.split(r"\{\s*\n\s*id:\s*", ch)[1:], 1):
            qid = re.match(r"['\"]([^'\"]+)['\"]", qb).group(1)
            pm = re.search(r"prompt:\s*(['\"])((?:\\.|(?!\1).)*?)\1,", qb, re.S)
            om = re.search(r"options:\s*\[(.*?)\],", qb, re.S)
            cm = re.search(r"correctIndex:\s*(\d)", qb)
            prompt = pm.group(2).replace("\\'", "'").replace('\\"', '"')
            opts = [m.group(2).replace("\\'", "'").replace('\\"', '"') for m in re.finditer(r"(['\"])((?:\\.|(?!\1).)*?)\1", om.group(1), re.S)]
            assert len(opts) == 4, (qid, opts)
            ci = int(cm.group(1))
            qobj = {
                "id": idx,
                "source_id": qid,
                "question": prompt,
                "options": {LETTERS[j]: opts[j] for j in range(4)},
                "answer": LETTERS[ci],
                "explanation": ALL_EXP.get(qid, ""),
            }
            if num >= 3:
                assert len(qobj["explanation"]) > 15, f"Missing explanation for {qid}"
            qs.append(qobj)
        result[num] = {"number": num, "title": title, "subtitle": subtitle, "questions": qs}
    return result


SHARED_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px; overflow: hidden;
  background: #090C1B; color: #F1F5F9;
  font-family: "Noto Sans", "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  position: relative; width: 1920px; height: 1080px;
  background-color: #090C1B;
  background-image:
    radial-gradient(ellipse 75% 48% at 50% -10%, rgba(139, 92, 246, 0.24), transparent 65%),
    radial-gradient(ellipse 55% 40% at 92% 8%, rgba(245, 158, 11, 0.17), transparent 60%),
    radial-gradient(ellipse 50% 45% at 8% 95%, rgba(20, 184, 166, 0.15), transparent 60%),
    linear-gradient(to right, rgba(148, 163, 184, 0.055) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148, 163, 184, 0.055) 1px, transparent 1px);
  background-size: 100% 100%, 100% 100%, 100% 100%, 54px 54px, 54px 54px;
  display: flex; flex-direction: column;
}
.top-stripe { height: 7px; width: 100%; background: linear-gradient(90deg, #A855F7 0%, #F59E0B 50%, #10B981 100%); flex-shrink: 0; }
.header { display: flex; align-items: center; justify-content: space-between; padding: 22px 60px 18px 60px; border-bottom: 1.5px solid rgba(148,163,184,0.16); background: rgba(14,18,36,0.78); flex-shrink: 0; }
.header-left { display: flex; align-items: center; gap: 22px; }
.chapter-pill { background: linear-gradient(135deg, rgba(168,85,247,0.28), rgba(245,158,11,0.14)); border: 1.5px solid rgba(192,132,252,0.58); color: #E9D5FF; font-size: 20px; font-weight: 700; letter-spacing: 0.04em; padding: 10px 22px; line-height: 1.2; border-radius: 999px; white-space: nowrap; }
.header-title { font-size: 32px; font-weight: 800; color: #FFFFFF; line-height: 1.25; }
.header-sub { font-size: 19px; color: #CBD5E1; line-height: 1.35; margin-top: 2px; }
.header-right { display: flex; align-items: center; gap: 20px; }
.teacher-pill { display: flex; align-items: center; gap: 14px; background: rgba(30,34,62,0.9); border: 1.5px solid rgba(251,191,36,0.42); padding: 9px 24px 9px 12px; border-radius: 999px; }
.teacher-avatar { width: 48px; height: 48px; border-radius: 50%; background: linear-gradient(135deg, #A855F7, #F59E0B); display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 800; color: white; }
.teacher-info { display: flex; flex-direction: column; line-height: 1.25; }
.teacher-role { font-size: 13px; color: #FCD34D; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
.teacher-name { font-size: 21px; color: #FFFFFF; font-weight: 700; }
.counter-pill { background: linear-gradient(135deg, rgba(168,85,247,0.30), rgba(245,158,11,0.25)); border: 1.5px solid rgba(251,191,36,0.58); color: #FEF3C7; font-size: 26px; font-weight: 800; padding: 12px 26px; line-height: 1.2; border-radius: 16px; min-width: 195px; text-align: center; white-space: nowrap; }
.progress-track { height: 7px; width: 100%; background: rgba(30,34,62,0.92); flex-shrink: 0; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #A855F7 0%, #F59E0B 55%, #10B981 100%); }
.main { flex: 1; display: flex; flex-direction: column; padding: 30px 64px 22px 64px; gap: 24px; min-height: 0; }
.q-card { background: linear-gradient(180deg, rgba(22,26,54,0.95) 0%, rgba(14,18,40,0.96) 100%); border: 2px solid rgba(168,85,247,0.40); border-radius: 26px; padding: 28px 42px 34px 42px; box-shadow: 0 18px 48px rgba(0,0,0,0.38); display: flex; flex-direction: column; gap: 18px; }
.q-meta-row { display: flex; align-items: center; justify-content: space-between; }
.q-badges { display: flex; align-items: center; gap: 14px; }
.q-badge { background: rgba(168,85,247,0.22); border: 1.5px solid rgba(192,132,252,0.58); color: #E9D5FF; font-size: 22px; font-weight: 700; padding: 8px 22px; line-height: 1.2; border-radius: 999px; }
.poem-badge { background: rgba(245,158,11,0.18); border: 1.5px solid rgba(251,191,36,0.48); color: #FDE68A; font-size: 19px; font-weight: 700; padding: 8px 20px; line-height: 1.2; border-radius: 999px; }
.status-chip { font-size: 20px; font-weight: 700; padding: 9px 24px; line-height: 1.2; border-radius: 999px; }
.status-ask { background: rgba(99,102,241,0.22); border: 1.5px solid rgba(129,140,248,0.55); color: #C7D2FE; }
.status-think { background: rgba(245,158,11,0.24); border: 1.5px solid rgba(251,191,36,0.68); color: #FDE68A; }
.status-ans { background: rgba(16,185,129,0.24); border: 1.5px solid rgba(52,211,153,0.68); color: #6EE7B7; }
.q-text { font-size: 44px; font-weight: 700; line-height: 1.36; color: #FFFFFF; }
.q-text.compact { font-size: 37px; line-height: 1.34; }
.q-text.xcompact { font-size: 32px; line-height: 1.30; }
.options-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }
.opt { display: flex; align-items: center; gap: 22px; background: rgba(17,22,46,0.92); border: 2px solid rgba(148,163,184,0.28); border-radius: 22px; padding: 20px 26px; min-height: 116px; box-shadow: 0 8px 22px rgba(0,0,0,0.22); }
.opt.compact { padding: 16px 22px; min-height: 106px; gap: 18px; }
.opt-key { width: 66px; height: 66px; border-radius: 16px; background: rgba(30,34,64,0.96); border: 2px solid rgba(251,191,36,0.52); color: #FCD34D; font-size: 33px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.opt-text { font-size: 32px; font-weight: 600; color: #E2E8F0; line-height: 1.30; flex: 1; }
.opt-text.compact { font-size: 27px; line-height: 1.26; }
.opt-text.xcompact { font-size: 23px; line-height: 1.24; }
.opt.correct { background: linear-gradient(135deg, rgba(6,78,59,0.95) 0%, rgba(4,120,87,0.70) 100%); border: 3.5px solid #34D399; box-shadow: 0 0 38px rgba(16,185,129,0.36); }
.opt.correct .opt-key { background: #10B981; border-color: #6EE7B7; color: #022C22; }
.opt.correct .opt-text { color: #FFFFFF; font-weight: 700; }
.opt-check { width: 48px; height: 48px; border-radius: 50%; background: #10B981; color: #022C22; display: flex; align-items: center; justify-content: center; font-size: 29px; font-weight: 900; flex-shrink: 0; }
.opt.dim { opacity: 0.40; border-color: rgba(148,163,184,0.14); }
.bottom-zone { flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }
.prompt-bar { width: 100%; background: rgba(15,20,42,0.80); border: 2px dashed rgba(192,132,252,0.48); border-radius: 22px; padding: 30px 44px; display: flex; align-items: center; justify-content: space-between; color: #E2E8F0; font-size: 29px; font-weight: 600; }
.prompt-wave { display: flex; align-items: center; gap: 9px; }
.wave-bar { width: 9px; border-radius: 5px; background: linear-gradient(180deg, #C084FC, #F59E0B); }
.timer-card { width: 100%; background: linear-gradient(135deg, rgba(120,53,15,0.48), rgba(15,20,42,0.92)); border: 3px solid rgba(251,191,36,0.65); border-radius: 24px; padding: 22px 48px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 0 38px rgba(245,158,11,0.22); }
.timer-left { display: flex; flex-direction: column; gap: 8px; }
.timer-heading { font-size: 36px; font-weight: 800; color: #FDE68A; }
.timer-sub { font-size: 24px; color: #E2E8F0; }
.timer-circle { position: relative; width: 126px; height: 126px; }
.timer-circle svg { transform: rotate(-90deg); }
.timer-num { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 56px; font-weight: 800; color: #FEF08A; }
.exp-card { width: 100%; background: linear-gradient(135deg, rgba(14,22,46,0.96) 0%, rgba(16,40,52,0.95) 100%); border: 2px solid rgba(45,212,191,0.54); border-left: 10px solid #10B981; border-radius: 22px; padding: 24px 38px 28px 38px; display: flex; flex-direction: column; gap: 12px; }
.exp-header { display: flex; align-items: center; justify-content: space-between; gap: 18px; }
.exp-title { font-size: 24px; font-weight: 800; color: #5EEAD4; letter-spacing: 0.04em; text-transform: uppercase; white-space: nowrap; }
.ans-tag { background: rgba(16,185,129,0.24); border: 1.5px solid rgba(52,211,153,0.62); color: #A7F3D0; font-size: 22px; font-weight: 700; padding: 8px 22px; border-radius: 999px; max-width: 1180px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.exp-body { font-size: 28px; line-height: 1.46; color: #F1F5F9; font-weight: 500; }
.footer { height: 62px; padding: 0 64px; border-top: 1.5px solid rgba(148,163,184,0.14); background: rgba(6,9,20,0.88); display: flex; align-items: center; justify-content: space-between; font-size: 19px; color: #94A3B8; flex-shrink: 0; }
.footer strong { color: #E2E8F0; }
.hero-canvas { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 44px 110px; text-align: center; }
.hero-badge { display: inline-block; background: rgba(168,85,247,0.24); border: 2px solid rgba(192,132,252,0.62); color: #E9D5FF; font-size: 25px; font-weight: 700; letter-spacing: 0.05em; padding: 12px 36px; border-radius: 999px; margin-bottom: 28px; }
.hero-title { font-size: 86px; font-weight: 800; color: #FFFFFF; line-height: 1.12; text-shadow: 0 8px 46px rgba(168,85,247,0.48); margin-bottom: 20px; }
.hero-sub { font-size: 34px; color: #FCD34D; font-weight: 600; margin-bottom: 42px; }
.hero-cards { display: flex; gap: 30px; margin-bottom: 40px; }
.hero-stat { background: rgba(17,22,46,0.88); border: 2px solid rgba(148,163,184,0.30); border-radius: 24px; padding: 24px 46px; min-width: 310px; }
.hero-stat-num { font-size: 50px; font-weight: 800; color: #34D399; }
.hero-stat-label { font-size: 22px; color: #CBD5E1; margin-top: 8px; }
.hero-bottom-row { display: flex; align-items: center; gap: 28px; }
.hero-teacher { display: inline-flex; align-items: center; gap: 20px; background: rgba(30,34,64,0.92); border: 2px solid rgba(251,191,36,0.48); padding: 14px 40px 14px 18px; border-radius: 999px; }
.hero-teacher-av { width: 66px; height: 66px; border-radius: 50%; background: linear-gradient(135deg, #A855F7, #F59E0B); display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 800; color: #FFFFFF; }
.hero-teacher-text { text-align: left; line-height: 1.25; }
.hero-teacher-role { font-size: 15px; color: #FCD34D; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
.hero-teacher-name { font-size: 29px; color: #FFFFFF; font-weight: 800; }
.sub-cta { display: inline-flex; align-items: center; gap: 14px; background: linear-gradient(90deg, #DC2626 0%, #EF4444 100%); border: 2.5px solid #FCA5A5; color: #FFFFFF; font-size: 25px; font-weight: 800; padding: 20px 36px; border-radius: 999px; box-shadow: 0 10px 32px rgba(239,68,68,0.42); }
.outro-tips { background: rgba(17,22,46,0.90); border: 2px solid rgba(192,132,252,0.46); border-radius: 28px; padding: 36px 58px; margin-bottom: 44px; text-align: left; max-width: 1500px; }
.outro-tip-line { font-size: 29px; color: #E2E8F0; line-height: 1.85; font-weight: 500; }
"""


def make_thumb_html(num, ch_data, meta):
    b64 = "data:image/jpeg;base64," + base64.b64encode(open(meta["bg"], "rb").read()).decode("ascii")
    cnt = len(ch_data["questions"])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1280px; height: 720px; overflow: hidden; font-family: "Noto Sans", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; background: #090C1B; }}
.stage {{ position: relative; width: 1280px; height: 720px; background-image: url("{b64}"); background-size: cover; background-position: center; }}
.scrim {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(7,10,24,0.92) 0%, rgba(7,10,24,0.78) 38%, rgba(7,10,24,0.18) 68%, rgba(7,10,24,0.04) 100%); }}
.vignette {{ position: absolute; inset: 0; box-shadow: inset 0 0 90px rgba(0,0,0,0.45); pointer-events: none; }}
.top-bar {{ position: absolute; top: 0; left: 0; right: 0; height: 8px; background: linear-gradient(90deg, #A855F7 0%, #F59E0B 50%, #10B981 100%); }}
.corner-badge {{ position: absolute; top: 28px; right: 32px; background: rgba(12,16,36,0.82); border: 2px solid rgba(251,191,36,0.72); color: #FEF3C7; font-size: 20px; font-weight: 800; padding: 9px 22px; border-radius: 999px; letter-spacing: 0.03em; box-shadow: 0 8px 24px rgba(0,0,0,0.45); }}
.content {{ position: relative; z-index: 2; width: 800px; height: 100%; padding: 44px 0 40px 58px; display: flex; flex-direction: column; justify-content: space-between; }}
.chapter-pill {{ display: inline-block; align-self: flex-start; background: linear-gradient(90deg, #F59E0B 0%, #FBBF24 100%); color: #0F172A; font-size: 21px; font-weight: 900; padding: 10px 24px; border-radius: 999px; letter-spacing: 0.05em; box-shadow: 0 8px 24px rgba(245,158,11,0.42); }}
.title {{ font-size: 86px; font-weight: 900; color: #FFFFFF; line-height: 0.99; letter-spacing: -0.02em; text-shadow: 0 10px 30px rgba(0,0,0,0.85), 0 3px 0 rgba(0,0,0,0.55); }}
.title .accent {{ color: {meta['accent']}; text-shadow: 0 0 36px {meta['glow']}, 0 10px 28px rgba(0,0,0,0.85); }}
.subtitle {{ margin-top: 16px; font-size: 26px; font-weight: 700; color: #FDE68A; text-shadow: 0 4px 16px rgba(0,0,0,0.9); }}
.badges-row {{ display: flex; align-items: center; gap: 14px; margin-top: 22px; }}
.stat-main {{ background: linear-gradient(135deg, #059669 0%, #10B981 100%); color: #FFFFFF; font-size: 28px; font-weight: 900; padding: 12px 26px; border-radius: 14px; border: 2.5px solid #6EE7B7; box-shadow: 0 8px 24px rgba(16,185,129,0.42); }}
.stat-sub {{ background: rgba(15,20,44,0.88); border: 2.5px solid #FBBF24; color: #FEF08A; font-size: 23px; font-weight: 800; padding: 13px 22px; border-radius: 14px; }}
.teacher-bar {{ display: inline-flex; align-items: center; gap: 14px; align-self: flex-start; background: rgba(15,20,44,0.88); border: 2px solid rgba(251,191,36,0.60); padding: 10px 26px 10px 12px; border-radius: 999px; }}
.av {{ width: 50px; height: 50px; border-radius: 50%; background: linear-gradient(135deg, #A855F7, #F59E0B); display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 900; color: #FFFFFF; }}
.t-meta {{ display: flex; flex-direction: column; line-height: 1.15; }}
.t-role {{ font-size: 13px; color: #FCD34D; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase; }}
.t-name {{ font-size: 24px; color: #FFFFFF; font-weight: 800; }}
.t-handle {{ color: #C084FC; font-weight: 700; font-size: 18px; margin-left: 8px; }}
</style></head><body><div class="stage"><div class="scrim"></div><div class="vignette"></div><div class="top-bar"></div>
<div class="corner-badge">FULL HD • 1080p</div>
<div class="content">
  <div class="chapter-pill">CLASS 10 ENGLISH • CHAPTER {num}</div>
  <div>
    <div class="title">{meta['thumb_title']}</div>
    <div class="subtitle">{html.escape(meta['thumb_sub'])}</div>
    <div class="badges-row"><div class="stat-main">✓ {cnt} MCQs</div><div class="stat-sub">★ ANSWERS + TIPS</div></div>
  </div>
  <div class="teacher-bar"><div class="av">RB</div><div class="t-meta"><div class="t-role">Teacher &amp; Guide</div><div class="t-name">Roshan Barik <span class="t-handle">@roshanbarik</span></div></div></div>
</div></div></body></html>"""


def stage_thumbs(chapters):
    from playwright.sync_api import sync_playwright
    # Copy Ch 1 & Ch 2 already-built attractive thumbnails into OUT_ROOT
    for num, src_dir in [
        (1, "/home/antigravity/imroshanbarik/all-things-bright-and-beautiful-25-mcq-1080p"),
        (2, "/home/antigravity/imroshanbarik/a-letter-to-god-30-mcq-1080p"),
    ]:
        out_dir = os.path.join(OUT_ROOT, f"ch{num:02d}")
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy2(os.path.join(src_dir, "thumbnail_1280x720.jpg"), os.path.join(out_dir, f"ch{num:02d}_thumbnail_1280x720.jpg"))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        for num in sorted(CHAPTER_META):
            meta = CHAPTER_META[num]
            out_dir = os.path.join(OUT_ROOT, f"ch{num:02d}")
            os.makedirs(out_dir, exist_ok=True)
            out_jpg = os.path.join(out_dir, f"ch{num:02d}_thumbnail_1280x720.jpg")
            pg.set_content(make_thumb_html(num, chapters[num], meta), wait_until="domcontentloaded")
            pg.wait_for_timeout(120)
            pg.screenshot(path=out_jpg, type="jpeg", quality=93)
            print(f"[THUMB] Ch {num:02d} -> {out_jpg} ({os.path.getsize(out_jpg)//1024} KB)", flush=True)
        b.close()


def build_intro_html(num, ch, meta):
    cnt = len(ch["questions"])
    t_size = "74px" if len(ch["title"]) > 24 else "88px"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div><div class="hero-canvas">
  <div class="hero-badge">CLASS X ENGLISH (SLE) • CHAPTER {num} • BSE ODISHA</div>
  <h1 class="hero-title" style="font-size:{t_size};">{html.escape(ch['title'])}</h1>
  <div class="hero-sub">{html.escape(ch['subtitle'])} • {cnt} Exam-Important MCQs</div>
  <div class="hero-cards">
    <div class="hero-stat"><div class="hero-stat-num">{cnt} MCQs</div><div class="hero-stat-label">Complete Q &amp; A Practice</div></div>
    <div class="hero-stat"><div class="hero-stat-num" style="color:#FCD34D;">3 Seconds</div><div class="hero-stat-label">Thinking Timer Per Question</div></div>
    <div class="hero-stat"><div class="hero-stat-num" style="color:#67E8F9;">Teacher Voice</div><div class="hero-stat-label">Clear Explanations</div></div>
  </div>
  <div class="hero-bottom-row">
    <div class="hero-teacher"><div class="hero-teacher-av">RB</div><div class="hero-teacher-text"><div class="hero-teacher-role">Teacher &amp; Creator • @roshanbarik</div><div class="hero-teacher-name">Roshan Barik</div></div></div>
    <div class="sub-cta">▶ SUBSCRIBE • @roshanbarik</div>
  </div>
</div><div class="footer"><div><strong>{html.escape(ch['title'])}</strong> — {cnt} Important MCQs with Answers &amp; Explanations</div><div>1080p Full HD • BSE Odisha Class X</div></div></div></body></html>"""


def build_outro_html(num, ch, meta):
    cnt = len(ch["questions"])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div><div class="hero-canvas">
  <div class="hero-badge" style="border-color:#34D399;color:#A7F3D0;background:rgba(16,185,129,0.22);">✓ LESSON COMPLETED — {cnt} / {cnt} MCQs</div>
  <h1 class="hero-title" style="font-size:80px;">Great Job, Students!</h1>
  <div class="hero-sub" style="margin-bottom:36px;">“{html.escape(ch['title'])}” — Full Practice Complete</div>
  <div class="outro-tips">
    <div class="outro-tip-line">1. Comment your score out of {cnt} below and revise any question you missed.</div>
    <div class="outro-tip-line">2. Like &amp; share this class with friends preparing for the Class 10 board exam.</div>
    <div class="outro-tip-line">3. Subscribe to @roshanbarik — next video: {html.escape(meta['next_short'])}</div>
  </div>
  <div class="hero-bottom-row">
    <div class="hero-teacher"><div class="hero-teacher-av">RB</div><div class="hero-teacher-text"><div class="hero-teacher-role">All the Best for Your Board Exam!</div><div class="hero-teacher-name">Roshan Barik (@roshanbarik)</div></div></div>
    <div class="sub-cta">▶ SUBSCRIBE • @roshanbarik</div>
  </div>
</div><div class="footer"><div><strong>{html.escape(ch['title'])}</strong> — Keep revising, success is yours!</div><div>BSE Odisha Class X • English (SLE)</div></div></div></body></html>"""


def build_q_html(num, ch, meta, q, mode, countdown=0):
    cnt = len(ch["questions"])
    qid = q["id"]
    pct = (qid / float(cnt)) * 100.0
    ans = q["answer"]
    qlen = len(q["question"])
    qcls = "q-text xcompact" if qlen > 86 else ("q-text compact" if qlen > 58 else "q-text")
    mlen = max(len(v) for v in q["options"].values())
    oe, ot = (" compact", "opt-text xcompact") if mlen > 44 else ((" compact", "opt-text compact") if mlen > 28 else ("", "opt-text"))
    st = '<span class="status-chip status-ask">● Listen Carefully</span>' if mode == "ask" else (f'<span class="status-chip status-think">⏱ Think! ({countdown}s)</span>' if mode == "think" else '<span class="status-chip status-ans">✓ Correct Answer</span>')
    opts = []
    for k in LETTERS:
        v = html.escape(q["options"][k])
        if mode == "ans":
            cls, chk = (f"opt correct{oe}", '<div class="opt-check">✓</div>') if k == ans else (f"opt dim{oe}", "")
        else:
            cls, chk = f"opt{oe}", ""
        opts.append(f'<div class="{cls}"><div class="opt-key">{k}</div><div class="{ot}">{v}</div>{chk}</div>')
    if mode == "ask":
        bars = "".join(f'<div class="wave-bar" style="height:{h}px;"></div>' for h in [22, 42, 28, 48, 34, 20])
        bot = f'<div class="prompt-bar"><div>Listen to the question &amp; think of your answer...</div><div class="prompt-wave">{bars}</div></div>'
    elif mode == "think":
        c = 2 * 3.14159 * 52
        off = c * (1.0 - countdown / 3.0)
        bot = f'<div class="timer-card"><div class="timer-left"><div class="timer-heading">Choose the Correct Option!</div><div class="timer-sub">Think carefully — is it Option A, B, C, or D?</div></div><div class="timer-circle"><svg width="126" height="126" viewBox="0 0 126 126"><circle cx="63" cy="63" r="52" fill="none" stroke="rgba(251,191,36,0.22)" stroke-width="10"/><circle cx="63" cy="63" r="52" fill="none" stroke="#FBBF24" stroke-width="10" stroke-linecap="round" stroke-dasharray="{c:.2f}" stroke-dashoffset="{off:.2f}"/></svg><div class="timer-num">{countdown}</div></div></div>'
    else:
        bot = f'<div class="exp-card"><div class="exp-header"><div class="exp-title">★ Teacher’s Explanation</div><div class="ans-tag">Answer: {ans}) {html.escape(q["options"][ans])}</div></div><div class="exp-body">{html.escape(q["explanation"])}</div></div>'
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div>
<header class="header"><div class="header-left"><div class="chapter-pill">CLASS 10 • {meta['genre']}</div><div><div class="header-title">{html.escape(ch['title'])}</div><div class="header-sub">{html.escape(ch['subtitle'])} • {cnt} Exam-Important MCQs</div></div></div>
<div class="header-right"><div class="teacher-pill"><div class="teacher-avatar">RB</div><div class="teacher-info"><span class="teacher-role">Teacher</span><span class="teacher-name">Roshan Barik</span></div></div><div class="counter-pill">Q {qid:02d} / {cnt}</div></div></header>
<div class="progress-track"><div class="progress-fill" style="width: {pct:.2f}%;"></div></div>
<main class="main"><div class="q-card"><div class="q-meta-row"><div class="q-badges"><span class="q-badge">Question {qid:02d}</span><span class="poem-badge">Chapter {num} • {html.escape(meta['short_author'])}</span></div>{st}</div><div class="{qcls}">{html.escape(q["question"])}</div></div>
<div class="options-grid">{''.join(opts)}</div><div class="bottom-zone">{bot}</div></main>
<footer class="footer"><div><strong>{html.escape(ch['title'])}</strong> — {cnt} MCQs &amp; Explanations</div><div>Roshan Barik (@roshanbarik) • 1080p HD</div></footer></div></body></html>"""


def stage_slides(chapters, ch_nums):
    from playwright.sync_api import sync_playwright
    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for num in ch_nums:
            ch = chapters[num]
            meta = CHAPTER_META[num]
            sdir = os.path.join(WORK_ROOT, meta["slug"], "slides")
            os.makedirs(sdir, exist_ok=True)
            jobs = [("intro.png", build_intro_html(num, ch, meta))]
            for q in ch["questions"]:
                qid = q["id"]
                jobs += [
                    (f"q{qid:02d}_ask.png", build_q_html(num, ch, meta, q, "ask")),
                    (f"q{qid:02d}_t3.png", build_q_html(num, ch, meta, q, "think", 3)),
                    (f"q{qid:02d}_t2.png", build_q_html(num, ch, meta, q, "think", 2)),
                    (f"q{qid:02d}_t1.png", build_q_html(num, ch, meta, q, "think", 1)),
                    (f"q{qid:02d}_ans.png", build_q_html(num, ch, meta, q, "ans")),
                ]
            jobs.append(("outro.png", build_outro_html(num, ch, meta)))
            ct = time.time()
            for fn, h in jobs:
                fp = os.path.join(sdir, fn)
                if os.path.exists(fp) and os.path.getsize(fp) > 5000:
                    continue
                pg.set_content(h, wait_until="domcontentloaded")
                pg.screenshot(path=fp, type="png")
            print(f"[SLIDES] Ch {num:02d} ({len(jobs)} slides) done in {time.time()-ct:.1f}s (total {time.time()-t0:.1f}s)", flush=True)
        b.close()


def normalize_audio(wav, target_rms=0.145, peak_limit=0.92):
    wav = np.asarray(wav, dtype=np.float32)
    rms = np.sqrt(np.mean(wav ** 2)) + 1e-8
    wav = wav * (target_rms / rms)
    peak = np.max(np.abs(wav))
    if peak > peak_limit:
        wav = wav * (peak_limit / peak)
    fade = int(SR * 0.015)
    if len(wav) > 2 * fade:
        wav[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        wav[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return wav


def make_sfx(adir):
    os.makedirs(adir, exist_ok=True)
    def tick(f, d=0.14):
        t = np.linspace(0, d, int(SR * d), endpoint=False)
        return (0.30 * (np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*2*f*t)) * np.exp(-t*32.0)*(1-np.exp(-t*400.0))).astype(np.float32)
    def reveal():
        t = np.linspace(0, 0.85, int(SR * 0.85), endpoint=False)
        s = np.zeros_like(t)
        for f, st, a in [(523.25, 0.0, 0.16), (659.25, 0.09, 0.16), (783.99, 0.18, 0.20)]:
            m = t >= st; dt = t[m] - st
            s[m] += a * (np.sin(2*np.pi*f*dt) + 0.2*np.sin(2*np.pi*2*f*dt)) * np.exp(-dt*4.8)*(1-np.exp(-dt*180.0))
        return (s * (0.55 / (np.max(np.abs(s)) + 1e-8))).astype(np.float32)
    def intro():
        t = np.linspace(0, 1.6, int(SR * 1.6), endpoint=False)
        s = np.zeros_like(t)
        for f, st, a in [(261.63, 0.0, 0.13), (392.0, 0.1, 0.11), (523.25, 0.22, 0.12), (659.25, 0.36, 0.09)]:
            m = t >= st; dt = t[m] - st
            s[m] += a * (np.sin(2*np.pi*f*dt) + 0.18*np.sin(2*np.pi*2*f*dt)) * np.exp(-dt*2.2)*(1-np.exp(-dt*45.0))
        return np.clip(s, -0.6, 0.6).astype(np.float32)
    def whoosh():
        t = np.linspace(0, 0.28, int(SR * 0.28), endpoint=False)
        return (0.12 * np.sin(2*np.pi*np.cumsum(420.0 + 180.0*(t/0.28))/SR) * (np.sin(np.pi*t/0.28)**1.5)).astype(np.float32)
    for fn, arr in [("sfx_tick_3.wav", tick(620.0)), ("sfx_tick_2.wav", tick(690.0)), ("sfx_tick_1.wav", tick(780.0)),
                    ("sfx_reveal.wav", reveal()), ("sfx_intro.wav", intro()), ("sfx_next.wav", whoosh())]:
        fp = os.path.join(adir, fn)
        if not os.path.exists(fp):
            sf.write(fp, arr, SR, subtype="PCM_16")


def clean_tts(text: str) -> str:
    t = re.sub(r"_+", " blank ", text)
    t = t.replace("%", " percent")
    t = t.replace("López", "Lopez").replace("M.K.", "M. K.").replace("L.E.", "L. E.").replace("Dr.", "Doctor")
    t = t.replace("C.F.", "C. F.").replace("U.S.A.", "U. S. A.")
    t = t.replace("...", ". ").replace("—", ", ").replace("–", ", ")
    t = t.replace("‘", "").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def make_intro_tts(num, ch, meta):
    cnt = len(ch["questions"])
    g = "Poetry" if meta["genre"] == "POETRY" else "Prose"
    by_phrase = f"by {meta['tts_author']}" if meta["short_author"] not in ("Cultural Heritage", "Environment") else "from our Class 10 syllabus"
    return (
        f"Hello dear students! I am Roshan Barik, and welcome back to my channel. "
        f"Before we begin today's class, please subscribe to my channel, Roshan Barik, "
        f"and turn on the bell icon so you never miss any Class 10 English chapter revision. "
        f"Today we are going to practice Chapter {num} {g}, {meta['tts_title']}, {by_phrase}. "
        f"In this lesson, I will guide you through {cnt} very important multiple choice questions for your board exam. "
        f"After I read each question and all four options, you will get 3 seconds to think and choose your answer. "
        f"Count your score out of {cnt} and share it in the comments at the end. Let's begin!"
    )


def make_outro_tts(num, ch, meta):
    cnt = len(ch["questions"])
    return (
        f"Excellent work, dear students! You have completed all {cnt} MCQs from Chapter {num}, "
        f"{meta['tts_title']}. Write your score out of {cnt} in the comments below. "
        f"If this class helped you revise well, please like the video, share it with your classmates, "
        f"and subscribe to my channel at roshan barik for {meta['next_label']}. "
        f"Keep studying with confidence, and all the best for your board exam!"
    )


async def stage_audio_async(chapters, ch_nums):
    import edge_tts
    t0 = time.time()
    sfx_dir = os.path.join(WORK_ROOT, "_shared_sfx")
    make_sfx(sfx_dir)

    async def synth_one(adir, key, text):
        mp3_path = os.path.join(adir, f"{key}.mp3")
        wav_path = os.path.join(adir, f"{key}.wav")
        if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
            return
        for attempt in range(14):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
                await comm.save(mp3_path)
                if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 500:
                    break
                raise RuntimeError("Empty mp3")
            except Exception as e:
                if attempt == 13:
                    raise
                ws = min(14.0, 1.4 + attempt * 1.1)
                print(f"    Retry {attempt+1} {os.path.basename(os.path.dirname(adir))}/{key} ({ws:.1f}s): {type(e).__name__}", flush=True)
                await asyncio.sleep(ws)
        await asyncio.sleep(0.35)
        subprocess.run(["ffmpeg", "-y", "-i", mp3_path, "-ar", str(SR), "-ac", "1", "-f", "wav", wav_path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        os.remove(mp3_path)
        data, _ = sf.read(wav_path, dtype="float32")
        sf.write(wav_path, normalize_audio(data), SR, subtype="PCM_16")

    for num in ch_nums:
        ch = chapters[num]
        meta = CHAPTER_META[num]
        adir = os.path.join(WORK_ROOT, meta["slug"], "audio")
        os.makedirs(adir, exist_ok=True)
        jobs = [("intro", make_intro_tts(num, ch, meta))]
        for q in ch["questions"]:
            qid = q["id"]
            o = q["options"]
            jobs.append((f"q{qid:02d}", f"Question number {qid}. {clean_tts(q['question'])} Your options are: Option A, {clean_tts(o['A'])}. Option B, {clean_tts(o['B'])}. Option C, {clean_tts(o['C'])}. Option D, {clean_tts(o['D'])}."))
            jobs.append((f"a{qid:02d}", f"The correct answer is Option {q['answer']}, {clean_tts(o[q['answer']])}. {clean_tts(q['explanation'])}"))
        jobs.append(("outro", make_outro_tts(num, ch, meta)))
        ct = time.time()
        for i, (k, txt) in enumerate(jobs, 1):
            await synth_one(adir, k, txt)
            if i % 15 == 0 or i == len(jobs):
                print(f"  [AUDIO Ch {num:02d}] {i}/{len(jobs)} ({time.time()-ct:.1f}s)", flush=True)
        print(f"[AUDIO] Ch {num:02d} COMPLETE in {time.time()-ct:.1f}s (total {time.time()-t0:.1f}s)", flush=True)


def fmt_ts(sec: float) -> str:
    s = int(sec)
    m, ss = divmod(s, 60)
    return f"{m:02d}:{ss:02d}"


def stage_video(chapters, ch_nums):
    sfx_dir = os.path.join(WORK_ROOT, "_shared_sfx")
    make_sfx(sfx_dir)
    def load_w(p):
        d, _ = sf.read(p, dtype="float32")
        return d.mean(axis=1) if d.ndim > 1 else d
    def sil(sec):
        return np.zeros(int(round(sec * SR)), dtype=np.float32)

    sfx_i, sfx_n, sfx_r = load_w(os.path.join(sfx_dir, "sfx_intro.wav")), load_w(os.path.join(sfx_dir, "sfx_next.wav")), load_w(os.path.join(sfx_dir, "sfx_reveal.wav"))
    sfx_t = [(3, load_w(os.path.join(sfx_dir, "sfx_tick_3.wav"))), (2, load_w(os.path.join(sfx_dir, "sfx_tick_2.wav"))), (1, load_w(os.path.join(sfx_dir, "sfx_tick_1.wav")))]

    for num in ch_nums:
        t0 = time.time()
        ch = chapters[num]
        meta = CHAPTER_META[num]
        wdir = os.path.join(WORK_ROOT, meta["slug"])
        adir, sdir = os.path.join(wdir, "audio"), os.path.join(wdir, "slides")
        out_dir = os.path.join(OUT_ROOT, f"ch{num:02d}")
        os.makedirs(out_dir, exist_ok=True)
        out_mp4 = os.path.join(out_dir, meta["mp4"])
        master_wav = os.path.join(wdir, "master_audio.wav")
        concat_txt = os.path.join(wdir, "slides_concat.txt")

        chunks, tl = [], []
        def push(fn, arr):
            chunks.append(np.clip(arr, -0.98, 0.98).astype(np.float32))
            tl.append((fn, len(arr) / float(SR)))

        intro = np.concatenate([sil(0.80), load_w(os.path.join(adir, "intro.wav")), sil(0.70)])
        e = min(len(intro), len(sfx_i)); intro[:e] += sfx_i[:e] * 0.72; push("intro.png", intro)

        for q in ch["questions"]:
            qid = q["id"]
            ask = np.concatenate([sil(0.30), load_w(os.path.join(adir, f"q{qid:02d}.wav")), sil(0.40)])
            e = min(len(ask), len(sfx_n)); ask[:e] += sfx_n[:e] * 0.80; push(f"q{qid:02d}_ask.png", ask)
            for sn, sx in sfx_t:
                bt = sil(1.0); e = min(len(bt), len(sx)); bt[:e] += sx[:e] * 0.85; push(f"q{qid:02d}_t{sn}.png", bt)
            ans = np.concatenate([sil(0.26), load_w(os.path.join(adir, f"a{qid:02d}.wav")), sil(0.80)])
            e = min(len(ans), len(sfx_r)); ans[:e] += sfx_r[:e] * 0.72; push(f"q{qid:02d}_ans.png", ans)

        ov = load_w(os.path.join(adir, "outro.wav"))
        outro = np.concatenate([sil(0.40), ov, sil(1.80)])
        cs = int(round((0.40 + len(ov)/float(SR) + 0.05)*SR)); ce = min(len(outro), cs + len(sfx_i))
        outro[cs:ce] += sfx_i[:ce-cs] * 0.72; push("outro.png", outro)

        master = np.concatenate(chunks)
        sf.write(master_wav, master, SR, subtype="PCM_16")
        total_sec = len(master) / float(SR)

        with open(concat_txt, "w", encoding="utf-8") as f:
            for fn, dur in tl:
                f.write(f"file '{os.path.join(sdir, fn)}'\nduration {dur:.6f}\n")
            f.write(f"file '{os.path.join(sdir, tl[-1][0])}'\n")

        cur = 0.0
        ts_lines = [f"# {ch['title']} — YouTube Timestamps (@roshanbarik)", "", "## Video Chapters", ""]
        for fn, dur in tl:
            if fn == "intro.png":
                ts_lines.append(f"{fmt_ts(cur)} Intro — Class 10 English Chapter {num} ({ch['title']})")
            elif fn.endswith("_ask.png"):
                qid = int(fn[1:3])
                sq = ch["questions"][qid-1]["question"].replace("_______", "___")
                if len(sq) > 58: sq = sq[:55].rstrip() + "..."
                ts_lines.append(f"{fmt_ts(cur)} Q{qid:02d}: {sq}")
            elif fn == "outro.png":
                ts_lines.append(f"{fmt_ts(cur)} Outro & Score Check — Roshan Barik")
            cur += dur
        with open(os.path.join(out_dir, f"ch{num:02d}_youtube_timestamps.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(ts_lines) + "\n")

        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-i", master_wav,
            "-map", "0:v:0", "-map", "1:a:0", "-vf", "fps=10,format=yuv420p",
            "-c:v", "libx264", "-preset", "superfast", "-tune", "stillimage", "-crf", "25",
            "-g", "20", "-keyint_min", "10", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            "-movflags", "+faststart", "-shortest", out_mp4,
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if proc.returncode != 0:
            print(proc.stdout[-2000:], flush=True)
            raise RuntimeError(f"FFmpeg failed on Ch {num}")
        mb = os.path.getsize(out_mp4) / (1024 * 1024)
        print(f"[VIDEO] Ch {num:02d} -> {out_mp4} ({mb:.2f} MB, {total_sec/60:.2f} min) in {time.time()-t0:.1f}s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["thumbs", "slides", "audio", "video"], required=True)
    ap.add_argument("--chapters", default="3,4,5,6,7,8,9,10")
    args = ap.parse_args()
    ch_nums = [int(x) for x in args.chapters.split(",") if x.strip()]
    chapters = load_all_chapters()
    print(f"Loaded {len(chapters)} chapters ({sum(len(c['questions']) for c in chapters.values())} MCQs)", flush=True)
    if args.stage == "thumbs":
        stage_thumbs(chapters)
    elif args.stage == "slides":
        stage_slides(chapters, ch_nums)
    elif args.stage == "audio":
        asyncio.run(stage_audio_async(chapters, ch_nums))
    elif args.stage == "video":
        stage_video(chapters, ch_nums)


if __name__ == "__main__":
    main()
