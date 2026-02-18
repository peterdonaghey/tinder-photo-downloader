#!/usr/bin/env python3
"""
Download your Tinder photos via the API (requires X-Auth-Token).
Get token: tinder.com → DevTools → Network → filter "gotinder" → click any
api.gotinder.com request → Request Headers → copy X-Auth-Token value.

Usage: TINDER_AUTH_TOKEN=xxx uv run python download_via_api.py
       uv run python download_via_api.py --token xxx
"""
import argparse
import os
import sys
from pathlib import Path

import httpx

API_BASE = "https://api.gotinder.com"
HEADERS = {
    "Accept": "application/json",
    "Origin": "https://tinder.com",
    "Referer": "https://tinder.com/",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "x-supported-image-formats": "webp,jpeg",
    "platform": "web",
}


def get_profile(token: str) -> dict:
    headers = {**HEADERS, "X-Auth-Token": token}
    for path in ["/v2/profile?include=account%2Cuser%2Cmedia", "/profile"]:
        r = httpx.get(f"{API_BASE}{path}", headers=headers, timeout=15)
        if r.status_code == 200:
            return r.json()
        if r.status_code != 404:
            r.raise_for_status()
    raise RuntimeError("profile endpoint not found")


def extract_media(profile: dict) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    seen: set[str] = set()
    data = profile.get("data", profile)
    user = data.get("user", data)
    photos = user.get("photos", []) or data.get("photos", [])

    for p in photos:
        if not isinstance(p, dict):
            continue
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
        if url and url not in seen:
            seen.add(url)
            items.append((url, ext))
    return items


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", "-t", help="X-Auth-Token")
    parser.add_argument("--out", "-o", type=Path, default=Path.home() / "Downloads" / "tinder_photos")
    args = parser.parse_args()

    token = args.token or os.environ.get("TINDER_AUTH_TOKEN")
    if not token:
        print("error: need TINDER_AUTH_TOKEN or --token")
        sys.exit(1)

    args.out.mkdir(parents=True, exist_ok=True)
    print("fetching profile...")

    try:
        profile = get_profile(token)
    except httpx.HTTPStatusError as e:
        print(f"api error {e.response.status_code} — token may be expired")
        sys.exit(1)

    media = extract_media(profile)
    if not media:
        print("no photos/videos found")
        sys.exit(1)

    print(f"found {len(media)} item(s)")
    with httpx.Client(follow_redirects=True) as client:
        for i, (url, ext) in enumerate(media):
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
