# -*- coding: utf-8 -*-
"""
Uploads Class 10 English Prose & Poetry Chapters 3-10 (1080p MP4s) to @roshanbarik
with full YouTube SEO boost metadata (high-CTR title, keyword-rich description,
playlist links, exact 00:00 chapters, hashtags, targeted tags, custom 1280x720
thumbnails, and placement in both Class 10 playlists).

100% resumable via youtube_upload_results.json and stops cleanly on quotaExceeded.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Reuse robust resumable uploader helpers from uploaded yt_upload.py
sys.path.insert(0, "/home/antigravity/upload")
from importlib.machinery import SourceFileLoader
yt = SourceFileLoader("yt_upload", "/home/antigravity/upload/YouTube Uploader CLI (yt_upload.py)").load_module()

REPO_DIR = "/home/antigravity/imroshanbarik/class10-english-prose-poetry-mcq-videos"
RESULTS_PATH = os.path.join(REPO_DIR, "youtube_upload_results.json")
PL_ENGLISH = "PLV3B0hxPQcbco7pZR_AYsyWoR7QU6168q"
PL_ALL10 = "PLV3B0hxPQcbeMTsP8iXhi_zJDKADkZ6XO"
PL_ENGLISH_URL = f"https://www.youtube.com/playlist?list={PL_ENGLISH}"
PL_ALL10_URL = f"https://www.youtube.com/playlist?list={PL_ALL10}"

CHAPTERS = [
    {
        "ch": 3,
        "slug": "ch03",
        "mp4": "ch03_at_the_high_school_26_mcq_1080p.mp4",
        "chapter": "At the High School",
        "author": "M.K. Gandhi",
        "genre": "Prose",
        "mcqs": 26,
        "title": "At the High School | 26 MCQs with Answers | Class 10 English Ch 3 | BSE Odisha 2027",
        "hook": (
            "Practice all 26 exam-important MCQs from Class 10 English (SLE) Chapter 3 Prose: "
            "\"At the High School\" by M.K. Gandhi for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers Gandhi's school life, Dorabji Edulji Gimi, gymnastics & cricket, good handwriting, "
            "Sanskrit vs Persian, Geometry, scholarships, and key vocabulary/grammar MCQs."
        ),
        "next_line": "Next Chapter: Chapter 4 — The Solitary Reaper (William Wordsworth)",
        "tags": [
            "At the High School MCQ",
            "Class 10 English Chapter 3",
            "At the High School question answer",
            "MK Gandhi At the High School",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Prose",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
            "Dorabji Edulji Gimi",
        ],
        "hashtags": "#AtTheHighSchool #Class10English #BSEOdisha #AHSC2027 #MKGandhi #EnglishMCQ #RoshanBarik #OdishaBoard",
    },
    {
        "ch": 4,
        "slug": "ch04",
        "mp4": "ch04_the_solitary_reaper_27_mcq_1080p.mp4",
        "chapter": "The Solitary Reaper",
        "author": "William Wordsworth",
        "genre": "Poetry",
        "mcqs": 27,
        "title": "The Solitary Reaper | 27 MCQs with Answers | Class 10 English Ch 4 | BSE Odisha 2027",
        "hook": (
            "Master all 27 exam-important MCQs from Class 10 English (SLE) Chapter 4 Poetry: "
            "\"The Solitary Reaper\" by William Wordsworth for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers Highland Lass, melancholy strain, Arabian sands & nightingale, cuckoo-bird & Hebrides, "
            "plaintive numbers, humble lay, sickle, and poetic vocabulary MCQs."
        ),
        "next_line": "Next Chapter: Chapter 5 — Festivals of North-East India",
        "tags": [
            "The Solitary Reaper MCQ",
            "Class 10 English Chapter 4",
            "The Solitary Reaper question answer",
            "William Wordsworth Solitary Reaper",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Poetry",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#TheSolitaryReaper #Class10English #BSEOdisha #AHSC2027 #WilliamWordsworth #EnglishMCQ #RoshanBarik #OdishaBoard",
    },
    {
        "ch": 5,
        "slug": "ch05",
        "mp4": "ch05_festivals_of_northeast_india_30_mcq_1080p.mp4",
        "chapter": "Festivals of North-East India",
        "author": "Cultural Heritage",
        "genre": "Prose",
        "mcqs": 30,
        "title": "Festivals of North-East India | 30 MCQs with Answers | Class 10 English Ch 5 | BSE Odisha",
        "hook": (
            "Revise all 30 exam-important MCQs from Class 10 English (SLE) Chapter 5 Prose: "
            "\"Festivals of North-East India\" for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers the Seven Sisters & Sikkim, Siliguri Corridor, Rongali/Kongali/Bhogali Bihu, Losar, Mopin, "
            "Popir, Ziro, Ningol Chakouba, Cheiraoba, Chapchar Kut, Wangala, Kharchi Puja, Moatsu, Hornbill, Saga Dawa, Chaam & Tihaar."
        ),
        "next_line": "Next Chapter: Chapter 6 — Air Pollution: A Hidden Menace",
        "tags": [
            "Festivals of North East India MCQ",
            "Class 10 English Chapter 5",
            "Festivals of North East India QA",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Seven Sisters Bihu Hornbill Wangala",
            "Class 10 SLE English Prose",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#FestivalsOfNorthEastIndia #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #SevenSisters #OdishaBoard",
    },
    {
        "ch": 6,
        "slug": "ch06",
        "mp4": "ch06_air_pollution_28_mcq_1080p.mp4",
        "chapter": "Air Pollution: A Hidden Menace",
        "author": "Environmental Awareness",
        "genre": "Prose",
        "mcqs": 28,
        "title": "Air Pollution: A Hidden Menace | 28 MCQs | Class 10 English Ch 6 | BSE Odisha 2027",
        "hook": (
            "Prepare all 28 exam-important MCQs from Class 10 English (SLE) Chapter 6 Prose: "
            "\"Air Pollution: A Hidden Menace\" for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers Bhopal gas tragedy, daily air/water/food intake, Kolkata pollution, Sweden acid rain, "
            "Dipper bird, Athens vs Krakow, carbon monoxide, CFCs, nitrogen 78%, and control measures."
        ),
        "next_line": "Next Chapter: Chapter 7 — Village Song (Sarojini Naidu)",
        "tags": [
            "Air Pollution A Hidden Menace MCQ",
            "Class 10 English Chapter 6",
            "Air Pollution question answer",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Prose",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#AirPollution #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #AHSCExam #OdishaBoard",
    },
    {
        "ch": 7,
        "slug": "ch07",
        "mp4": "ch07_village_song_25_mcq_1080p.mp4",
        "chapter": "Village Song",
        "author": "Sarojini Naidu",
        "genre": "Poetry",
        "mcqs": 25,
        "title": "Village Song | 25 MCQs with Answers | Class 10 English Ch 7 | BSE Odisha 2027",
        "hook": (
            "Practice all 25 exam-important MCQs from Class 10 English (SLE) Chapter 7 Poetry: "
            "\"Village Song\" by Sarojini Naidu for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers The Golden Threshold, Honey child, Nightingale of India, silver and saffron bridal robes, "
            "champa boughs, koil-haunted river-isles, lotus & lilies, cradle songs, and key poetic meanings."
        ),
        "next_line": "Next Chapter: Chapter 8 — The Flower School (Rabindranath Tagore)",
        "tags": [
            "Village Song MCQ",
            "Class 10 English Chapter 7",
            "Village Song Sarojini Naidu",
            "Village Song question answer",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Poetry",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#VillageSong #SarojiniNaidu #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #OdishaBoard",
    },
    {
        "ch": 8,
        "slug": "ch08",
        "mp4": "ch08_the_flower_school_24_mcq_1080p.mp4",
        "chapter": "The Flower School",
        "author": "Rabindranath Tagore",
        "genre": "Poetry",
        "mcqs": 24,
        "title": "The Flower School | 24 MCQs with Answers | Class 10 English Ch 8 | BSE Odisha 2027",
        "hook": (
            "Learn all 24 exam-important MCQs from Class 10 English (SLE) Chapter 8 Poetry: "
            "\"The Flower School\" by Rabindranath Tagore for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers June monsoon clouds, moist east wind, underground school, strict master, holidays when rains come, "
            "pink/yellow/white flower children, thunder-clouds, and home in the sky."
        ),
        "next_line": "Next Chapter: Chapter 9 — From the Formalin Jar (Dr. Reeta S. Mani)",
        "tags": [
            "The Flower School MCQ",
            "Class 10 English Chapter 8",
            "The Flower School Tagore",
            "The Flower School question answer",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Poetry",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#TheFlowerSchool #RabindranathTagore #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #OdishaBoard",
    },
    {
        "ch": 9,
        "slug": "ch09",
        "mp4": "ch09_from_the_formalin_jar_25_mcq_1080p.mp4",
        "chapter": "From the Formalin Jar",
        "author": "Dr. Reeta S. Mani",
        "genre": "Poetry",
        "mcqs": 25,
        "title": "From the Formalin Jar | 25 MCQs with Answers | Class 10 English Ch 9 | BSE Odisha 2027",
        "hook": (
            "Revise all 25 exam-important MCQs from Class 10 English (SLE) Chapter 9 Poetry: "
            "\"From the Formalin Jar\" by Dr. Reeta S. Mani for BSE Odisha Matric / AHSC Board Exam 2027!"
        ),
        "keywords_line": (
            "Covers Vicky's brain personified, Computers & Mathematics, 'No pain, no gain', grandmother, "
            "wet monsoon day accident, helmet road-safety message, formalin composition, chagrin, mundane & Lorraine."
        ),
        "next_line": "Next Chapter: Chapter 10 — School's Goodbye (Lord Eustace Percy)",
        "tags": [
            "From the Formalin Jar MCQ",
            "Class 10 English Chapter 9",
            "From the Formalin Jar question answer",
            "Dr Reeta S Mani poem",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Poetry",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#FromTheFormalinJar #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #RoadSafety #OdishaBoard",
    },
    {
        "ch": 10,
        "slug": "ch10",
        "mp4": "ch10_schools_goodbye_25_mcq_1080p.mp4",
        "chapter": "School's Goodbye",
        "author": "Lord Eustace Percy",
        "genre": "Prose",
        "mcqs": 25,
        "title": "School's Goodbye | 25 MCQs with Answers | Class 10 English Ch 10 | BSE Odisha 2027",
        "hook": (
            "Complete the full Prose & Poetry series! Practice all 25 exam-important MCQs from Class 10 English "
            "(SLE) Chapter 10 Prose: \"School's Goodbye\" by Lord Eustace Percy (BSE Odisha / AHSC 2027)."
        ),
        "keywords_line": (
            "Covers good health, company one keeps, priceless character, loyalty, drinking & smoking warnings, "
            "gambling, wise use of leisure hours, untarnished character, and key phrases/meanings."
        ),
        "next_line": "Watch all 10 chapters in the Class 10 English Playlist linked below!",
        "tags": [
            "Schools Goodbye MCQ",
            "Class 10 English Chapter 10",
            "Schools Goodbye question answer",
            "Lord Eustace Percy",
            "BSE Odisha Class 10 English",
            "AHSC Exam 2027 English MCQ",
            "Odisha Matric Exam English 2027",
            "Class 10 SLE English Prose",
            "Roshan Barik",
            "@roshanbarik",
            "Class 10 English objective questions",
        ],
        "hashtags": "#SchoolsGoodbye #Class10English #BSEOdisha #AHSC2027 #EnglishMCQ #RoshanBarik #LordEustacePercy #OdishaBoard",
    },
]


def load_results():
    if os.path.exists(RESULTS_PATH):
        return json.load(open(RESULTS_PATH, encoding="utf-8"))
    return {
        "ch01": {"videoId": "jt6OiXyGsY4", "watchUrl": "https://youtu.be/jt6OiXyGsY4", "title": "All Things Bright and Beautiful", "status": "already_public"},
        "ch02": {"videoId": "5lMTF25lJTM", "watchUrl": "https://youtu.be/5lMTF25lJTM", "title": "A Letter to God", "status": "already_public"},
    }


def save_results(res):
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)


def build_description(cfg, chapters_text):
    desc = (
        f"{cfg['hook']}\n\n"
        f"{cfg['keywords_line']}\n\n"
        "Why study with this video?\n"
        "• Clear male Indian English teacher narration (Roshan Barik)\n"
        "• 3-second thinking timer with countdown chimes after every question\n"
        "• Highlighted correct answer + easy board-exam explanation\n"
        "• 1080p Full HD crisp slides — perfect for mobile & TV revision\n"
        "• 100% syllabus-verified answer keys\n\n"
        f"Comment your score out of {cfg['mcqs']} below! Like, share with your Class 10 classmates, "
        "and SUBSCRIBE to @roshanbarik with the bell icon so you never miss any exam revision video.\n"
        f"{cfg['next_line']}\n\n"
        f"Full Class 10 English Playlist: {PL_ENGLISH_URL}\n"
        f"Class 10 All Subjects Playlist: {PL_ALL10_URL}\n"
        "Free Online Quiz Bank & Source: https://github.com/imroshanbarik/english10-roshan\n"
        "Download All 10 Chapter MP4s: https://github.com/imroshanbarik/class10-english-prose-poetry-mcq-videos\n\n"
        "Chapters (Timestamps):\n"
        f"{chapters_text}\n\n"
        f"{cfg['hashtags']}"
    )
    assert len(desc) <= 5000, f"Description too long ({len(desc)}) for Ch {cfg['ch']}"
    return desc


def get_playlist_vids(token, pid):
    data = yt.api_json(
        "GET",
        f"{yt.API_BASE}/playlistItems?part=contentDetails&playlistId={pid}&maxResults=50",
        token,
    )
    return {it["contentDetails"]["videoId"] for it in data.get("items", [])}


def main():
    os.environ["YT_CLIENT_ID"] = os.environ["YT_WEB_CLIENT_ID"]
    os.environ["YT_CLIENT_SECRET"] = os.environ["YT_WEB_CLIENT_SECRET"]
    os.environ["YT_REFRESH_TOKEN"] = os.environ["YT_WEB_REFRESH_TOKEN"]
    token = yt.get_access_token()

    results = load_results()
    eng_set = get_playlist_vids(token, PL_ENGLISH)
    all_set = get_playlist_vids(token, PL_ALL10)

    for cfg in CHAPTERS:
        slug = cfg["slug"]
        if slug in results and results[slug].get("videoId"):
            print(f"[SKIP] {slug} already uploaded -> {results[slug]['watchUrl']}", flush=True)
            continue

        assert len(cfg["title"]) <= 100, f"Title too long ({len(cfg['title'])})"
        assert sum(len(t) for t in cfg["tags"]) <= 500, f"Tags too long for {slug}"

        cdir = os.path.join(REPO_DIR, "chapters", slug)
        video_path = os.path.join(cdir, cfg["mp4"])
        thumb_path = os.path.join(cdir, f"{slug}_thumbnail_1280x720.jpg")
        ts_path = os.path.join(cdir, f"{slug}_youtube_timestamps.md")
        ts_lines = [ln.strip() for ln in open(ts_path, encoding="utf-8") if ln and ln[0].isdigit()]
        desc = build_description(cfg, "\n".join(ts_lines))

        meta = {
            "video": video_path,
            "thumbnail": thumb_path,
            "title": cfg["title"],
            "description": desc,
            "tags": cfg["tags"],
            "categoryId": "27",
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en-IN",
            "privacyStatus": "public",
            "madeForKids": False,
        }
        # Save per-chapter metadata JSON for reference
        with open(os.path.join(cdir, f"{slug}_upload_meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        print(f"\n=== Uploading Ch {cfg['ch']:02d}: {cfg['title']} ===", flush=True)
        try:
            res = yt.resumable_upload_video(token, video_path, meta)
        except Exception as e:
            msg = str(e)
            print(f"[STOP] Upload failed on {slug}: {msg}", flush=True)
            results[slug] = {"error": msg[:400], "status": "failed"}
            save_results(results)
            if "quotaExceeded" in msg or "uploadLimitExceeded" in msg or "403" in msg or "429" in msg:
                print("[HALT] Quota/limit reached — stopping cleanly without wasting further retries.", flush=True)
                break
            raise

        vid = res["id"]
        entry = {
            "videoId": vid,
            "watchUrl": f"https://youtu.be/{vid}",
            "studioUrl": f"https://studio.youtube.com/video/{vid}/edit",
            "title": cfg["title"],
            "privacyStatus": res.get("status", {}).get("privacyStatus"),
            "thumbnailSet": False,
            "playlists": [],
            "status": "uploaded",
        }
        results[slug] = entry
        save_results(results)

        try:
            yt.set_thumbnail(token, vid, thumb_path)
            entry["thumbnailSet"] = True
            print(f"  Thumbnail set OK for {vid}", flush=True)
        except Exception as e:
            entry["thumbnailError"] = str(e)[:250]
            print(f"  WARN thumbnail failed for {vid}: {e}", flush=True)

        for pid, pset, label in [
            (PL_ENGLISH, eng_set, "Class 10 English"),
            (PL_ALL10, all_set, "Class 10 All Subjects"),
        ]:
            if vid not in pset:
                try:
                    yt.add_to_playlist(token, vid, pid)
                    pset.add(vid)
                    entry["playlists"].append(label)
                    print(f"  Added to {label}", flush=True)
                except Exception as e:
                    print(f"  WARN playlist {label} failed: {e}", flush=True)

        save_results(results)
        print(f"  DONE {slug} -> {entry['watchUrl']}", flush=True)
        time.sleep(1.0)

    print("\n=== SUMMARY ===", flush=True)
    print(json.dumps(results, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
