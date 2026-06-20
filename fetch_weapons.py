#!/usr/bin/env python3
"""Pull a class-tagged TF2 weapon dataset from the TF2 Wiki MediaWiki API.

The wiki's article pages sit behind an anti-bot wall, but api.php does not.
Strategy:
  * Category:Weapons (page members) = the canonical base weapons.
  * Category:<Class> members intersected with that = each class's weapons.
Reskins / Festive / Botkiller / Australium live in SUBcategories, so taking
only direct page-members of Category:Weapons keeps near-duplicate icons out.

Writes weapons_raw.json: { "weapons": [{name, classes:[...]}], ... }
"""
import json
import time
import urllib.parse
import urllib.request

API = "https://wiki.teamfortress.com/w/api.php"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
CLASSES = ["Scout", "Soldier", "Pyro", "Demoman", "Heavy",
           "Engineer", "Medic", "Sniper", "Spy"]


def api_get(params):
    params = dict(params, format="json")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def category_pages(category):
    """All page-type members of a category (handles continuation)."""
    members, cont = [], {}
    while True:
        data = api_get({
            "action": "query", "list": "categorymembers",
            "cmtitle": "Category:" + category, "cmlimit": "500",
            "cmtype": "page", **cont,
        })
        members += [m["title"] for m in data["query"]["categorymembers"]]
        if "continue" in data:
            cont = data["continue"]
            time.sleep(0.3)
        else:
            break
    return members


def main():
    print("Fetching Category:Weapons ...")
    weapons = set(category_pages("Weapons"))
    print(f"  {len(weapons)} canonical weapons")

    by_weapon = {w: [] for w in weapons}
    for cls in CLASSES:
        members = set(category_pages(cls))
        hit = weapons & members
        for w in hit:
            by_weapon[w].append(cls)
        print(f"  {cls}: {len(hit)} weapons")
        time.sleep(0.3)

    # Keep only weapons that landed in at least one class (drops stray
    # non-class pages that share the Weapons category).
    out = [{"name": w, "classes": sorted(c)}
           for w, c in sorted(by_weapon.items()) if c]
    unclassed = [w for w, c in by_weapon.items() if not c]

    with open("weapons_raw.json", "w", encoding="utf-8") as f:
        json.dump({"weapons": out}, f, ensure_ascii=False, indent=2)
    print(f"\nWrote weapons_raw.json: {len(out)} class-tagged weapons.")
    if unclassed:
        print(f"Dropped {len(unclassed)} with no class (sample): "
              f"{sorted(unclassed)[:15]}")


if __name__ == "__main__":
    main()
