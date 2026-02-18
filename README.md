# tinder-photo-downloader

Download your own photos and videos from Tinder. Tinder makes this stupidly hard — these scripts exist because of that.

Two methods. **Method 1 (recommended)** needs no token, just a copy-paste from your browser.

---

## Method 1: Copy profile from Network tab (no token)

Tinder's API returns your full profile when you're logged in. Grab it, paste it, done.

1. Log in at [tinder.com](https://tinder.com)
2. Open DevTools (F12) → **Network** tab
3. Filter by `gotinder` or `profile`
4. Reload the page or click around (profile, settings, etc.)
5. Click any request to `api.gotinder.com` that returns JSON
6. In the response panel, **copy the entire JSON** (right-click → Copy object, or select all and copy)
7. Save to a file, e.g. `profile.json`
8. Run:

```bash
uv run python download_from_json.py < profile.json
```

Or pipe directly:

```bash
# after pasting the JSON into profile.json
uv run python download_from_json.py < profile.json
```

Photos and videos save to `~/Downloads/tinder_photos/` by default. Use `--out` to change:

```bash
uv run python download_from_json.py --out ./my_photos < profile.json
```

---

## Method 2: API with token

If you have an X-Auth-Token (from the Network tab → any api.gotinder.com request → Request Headers → X-Auth-Token):

```bash
TINDER_AUTH_TOKEN=your_token uv run python download_via_api.py
# or
uv run python download_via_api.py --token your_token
```

Use `--out` to change the output directory.

---

## Install

```bash
uv sync
```

Requires Python 3.10+ and httpx.

---

## Why this exists

Tinder has no "download my photos" button. Their official data request (account.gotinder.com/data) takes days and emails you a link. The IndexedDB token extraction methods you find online often don't work — Tinder changes their storage structure.

The Network tab approach works because you're just copying the response your browser already received. No token extraction, no IndexedDB spelunking.

---

## License

MIT
