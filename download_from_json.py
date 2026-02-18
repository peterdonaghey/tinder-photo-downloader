#!/usr/bin/env python3
"""
Download photos/videos from a Tinder profile JSON.
Get the JSON: tinder.com → DevTools → Network → filter "gotinder" → click any
api.gotinder.com request → copy the response.

Usage: uv run python download_from_json.py < profile.json
       uv run python download_from_json.py --out ./photos < profile.json
"""
import argparse
import json
import sys
from pathlib import Path

import httpx


def main():
    parser = argparse.ArgumentParser(description="Download Tinder photos from profile JSON")
    parser.add_argument("--out", "-o", type=Path, default=Path.home() / "Downloads" / "tinder_photos")
    args = parser.parse_args()

    raw = sys.stdin.read()
    data = json.loads(raw)
    user = data.get("data", {}).get("user", data.get("user", {}))
    photos = user.get("photos", [])
    if not photos:
        print("no photos in json")
        sys.exit(1)

    args.out.mkdir(parents=True, exist_ok=True)
    print(f"saving to {args.out}")

    with httpx.Client(follow_redirects=True) as client:
        for i, p in enumerate(photos):
            media_type = p.get("media_type", "image")
            if media_type == "video":
                pv = p.get("processedVideos", [])
                url = pv[0]["url"] if pv else None
                ext = ".mp4"
            else:
                url = p.get("url")
                if not url and p.get("processedFiles"):
                    url = p["processedFiles"][-1]["url"]
                ext = ".jpg" if "jpg" in (url or "") else ".jpeg"
            if not url:
                continue
            try:
                r = client.get(url)
                r.raise_for_status()
                path = args.out / f"tinder_{i+1}{ext}"
                path.write_bytes(r.content)
                print(f"  saved {path.name}")
            except Exception as e:
                print(f"  failed {path.name}: {e}")
    print("done.")


if __name__ == "__main__":
    main()
