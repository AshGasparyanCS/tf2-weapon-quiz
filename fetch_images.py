#!/usr/bin/env python3
"""Download backpack icons for every weapon in weapons_raw.json.

Backpack icon file is normally  File:Backpack_<Weapon Name>.png.  We batch
imageinfo queries (50 titles each) to resolve real /w/images/ URLs, then
download. OVERRIDES handles the handful whose icon name != "Backpack_<name>".
Misses are reported so they can be added to OVERRIDES and re-run.
"""
import json
import os
import time
import urllib.parse
import urllib.request

API = "https://wiki.teamfortress.com/w/api.php"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
ICON_DIR = "icons"

# weapon name -> exact File: title (without the "File:" prefix), for cases
# where the backpack icon isn't simply "Backpack_<name>.png".
OVERRIDES = {}


def api_get(params):
    params = dict(params, format="json")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def file_title(weapon):
    if weapon in OVERRIDES:
        return OVERRIDES[weapon]
    return "Backpack_" + weapon + ".png"


def resolve_urls(titles):
    """Map 'File:Title' -> real image url for a batch of titles."""
    out = {}
    data = api_get({
        "action": "query",
        "titles": "|".join("File:" + t for t in titles),
        "prop": "imageinfo", "iiprop": "url",
    })
    q = data.get("query", {})
    # normalized maps our 'File:Foo' to the page title the wiki actually used
    norm = {n["from"]: n["to"] for n in q.get("normalized", [])}
    pages = q.get("pages", {})
    bytitle = {p.get("title"): p for p in pages.values()}
    for t in titles:
        key = "File:" + t
        page = bytitle.get(norm.get(key, key))
        if page and "imageinfo" in page:
            out[t] = page["imageinfo"][0]["url"]
    return out


def safe_filename(weapon):
    # Filename stored locally = weapon name (the correct answer), .png.
    # Keep spaces/accents; the game URL-encodes. Strip path-illegal chars.
    bad = '<>:"/\\|?*'
    return "".join("_" if c in bad else c for c in weapon) + ".png"


def main():
    os.makedirs(ICON_DIR, exist_ok=True)
    weapons = [w["name"] for w in
               json.load(open("weapons_raw.json", encoding="utf-8"))["weapons"]]

    # title -> weapon (so we can name the saved file after the weapon)
    title_of = {w: file_title(w) for w in weapons}
    titles = list(title_of.values())

    resolved = {}
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        resolved.update(resolve_urls(batch))
        time.sleep(0.3)

    ok, miss = 0, []
    for w in weapons:
        url = resolved.get(title_of[w])
        if not url:
            miss.append(w)
            continue
        dest = os.path.join(ICON_DIR, safe_filename(w))
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        if not data.startswith(b"\x89PNG"):
            miss.append(w + " (not PNG)")
            continue
        with open(dest, "wb") as f:
            f.write(data)
        ok += 1
        time.sleep(0.05)

    print(f"Downloaded {ok}/{len(weapons)} icons.")
    if miss:
        print(f"\nMISSES ({len(miss)}) — add to OVERRIDES and re-run:")
        for m in miss:
            print("  -", m)


if __name__ == "__main__":
    main()
