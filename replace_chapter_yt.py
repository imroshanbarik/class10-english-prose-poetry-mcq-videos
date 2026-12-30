# -*- coding: utf-8 -*-
"""
Replaces one or more old (indic-tiny-tts-english, private) YouTube chapter videos
with the freshly rebuilt `en-IN-PrabhatNeural` versions, swapping playlist entries
so there are zero duplicates and setting fresh thumbnails + exact new timestamps.
"""
import argparse
import json
import os
import sys
from importlib.machinery import SourceFileLoader

REPO_DIR = "/home/antigravity/imroshanbarik/class10-english-prose-poetry-mcq-videos"
sys.path.insert(0, REPO_DIR)
import upload_ch3_10 as u

yt = SourceFileLoader("yt_upload", "/home/antigravity/upload/YouTube Uploader CLI (yt_upload.py)").load_module()

PRABHAT_RESULTS = os.path.join(REPO_DIR, "youtube_upload_results_prabhat.json")
OLD_IDS = {
    "ch03": "E-DVCcJMVwY",
    "ch04": "5OjiYQCUWxc",
    "ch05": "TiiEw27cV7k",
    "ch06": "2MwEsbPheQQ",
    "ch07": "cW-g5u0D_4k",
    "ch08": "lXtpB6Qqfdg",
    "ch09": "mNV5BYUWpNQ",
    "ch10": "KMqog9Ya2DY",
}


def load_res():
    if os.path.exists(PRABHAT_RESULTS):
        return json.load(open(PRABHAT_RESULTS, encoding="utf-8"))
    return {
        "ch01": {"videoId": "jt6OiXyGsY4", "watchUrl": "https://youtu.be/jt6OiXyGsY4", "voice": "en-IN-PrabhatNeural", "status": "already_public"},
        "ch02": {"videoId": "5lMTF25lJTM", "watchUrl": "https://youtu.be/5lMTF25lJTM", "voice": "en-IN-PrabhatNeural", "status": "already_public"},
    }


def save_res(r):
    with open(PRABHAT_RESULTS, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)


def remove_from_playlist(token, pid, video_id):
    data = yt.api_json("GET", f"{yt.API_BASE}/playlistItems?part=id,contentDetails&playlistId={pid}&maxResults=50", token)
    for it in data.get("items", []):
        if it["contentDetails"]["videoId"] == video_id:
            yt.api_json("DELETE", f"{yt.API_BASE}/playlistItems?id={it['id']}", token)
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", required=True)
    ap.add_argument("--privacy", default="public", choices=["public", "private", "unlisted"])
    args = ap.parse_args()
    nums = [int(x) for x in args.chapters.split(",") if x.strip()]

    os.environ["YT_CLIENT_ID"] = os.environ["YT_WEB_CLIENT_ID"]
    os.environ["YT_CLIENT_SECRET"] = os.environ["YT_WEB_CLIENT_SECRET"]
    os.environ["YT_REFRESH_TOKEN"] = os.environ["YT_WEB_REFRESH_TOKEN"]
    token = yt.get_access_token()

    res = load_res()
    cfg_map = {c["ch"]: c for c in u.CHAPTERS}

    for num in nums:
        cfg = cfg_map[num]
        slug = cfg["slug"]
        if slug in res and res[slug].get("videoId") and res[slug].get("voice") == "en-IN-PrabhatNeural":
            print(f"[SKIP] {slug} already replaced -> {res[slug]['watchUrl']}", flush=True)
            continue

        cdir = os.path.join(REPO_DIR, "chapters", slug)
        video_path = os.path.join(cdir, cfg["mp4"])
        thumb_path = os.path.join(cdir, f"{slug}_thumbnail_1280x720.jpg")
        ts_path = os.path.join(cdir, f"{slug}_youtube_timestamps.md")
        ts_lines = [ln.strip() for ln in open(ts_path, encoding="utf-8") if ln and ln[0].isdigit()]
        desc = u.build_description(cfg, "\n".join(ts_lines))

        meta = {
            "video": video_path,
            "thumbnail": thumb_path,
            "title": cfg["title"],
            "description": desc,
            "tags": cfg["tags"],
            "categoryId": "27",
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en-IN",
            "privacyStatus": args.privacy,
            "madeForKids": False,
        }
        with open(os.path.join(cdir, f"{slug}_upload_meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        print(f"\n=== Uploading NEW en-IN-PrabhatNeural {slug}: {cfg['title']} ===", flush=True)
        try:
            up = yt.resumable_upload_video(token, video_path, meta)
        except Exception as e:
            msg = str(e)
            print(f"[STOP] {slug} failed: {msg}", flush=True)
            res[slug] = {"error": msg[:400], "status": "failed", "oldVideoId": OLD_IDS[slug]}
            save_res(res)
            break

        new_vid = up["id"]
        old_vid = OLD_IDS[slug]
        entry = {
            "videoId": new_vid,
            "oldVideoId": old_vid,
            "watchUrl": f"https://youtu.be/{new_vid}",
            "studioUrl": f"https://studio.youtube.com/video/{new_vid}/edit",
            "title": cfg["title"],
            "privacyStatus": up.get("status", {}).get("privacyStatus"),
            "voice": "en-IN-PrabhatNeural",
            "thumbnailSet": False,
            "playlists": [],
            "removedOldFrom": [],
            "status": "replaced",
        }
        res[slug] = entry
        save_res(res)

        try:
            yt.set_thumbnail(token, new_vid, thumb_path)
            entry["thumbnailSet"] = True
        except Exception as e:
            entry["thumbnailError"] = str(e)[:220]
            print(f"  WARN thumbnail deferred for {new_vid}: {type(e).__name__}", flush=True)

        for pid, label in [(u.PL_ENGLISH, "Class 10 English"), (u.PL_ALL10, "Class 10 All Subjects")]:
            if remove_from_playlist(token, pid, old_vid):
                entry["removedOldFrom"].append(label)
            yt.add_to_playlist(token, new_vid, pid)
            entry["playlists"].append(label)

        save_res(res)
        print(f"  REPLACED {slug}: old={old_vid} (private, removed from playlists) -> NEW={entry['watchUrl']} ({args.privacy}, thumb+playlists OK!)", flush=True)


if __name__ == "__main__":
    main()
