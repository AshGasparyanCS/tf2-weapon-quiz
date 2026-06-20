# TF2 Weapon Quiz

A static "guess the weapon" quiz for Team Fortress 2. Two modes, no build tools,
no dependencies — plain HTML/CSS/JS. Icons are the in-game backpack icons.

**Play:** https://ashgasparyancs.github.io/tf2-weapon-quiz/

## Modes
- **By Class** — pick a class (Scout, Soldier, …) and name every one of its
  weapons from a word bank. Each name is used once (1:1); **Submit stays disabled
  until duplicates are resolved**. Submit reveals your score with green/right,
  red/wrong, and the correct name under each icon.
- **All Weapons** — all 196 weapons, one at a time; pick the correct name from
  4 options. Running score and a final summary. Distractors are drawn from the
  same class so the choices are plausible.

## Files
| File | Purpose |
| --- | --- |
| `index.html` / `style.css` / `game.js` | The game (screen router + both modes). |
| `icons/` | Backpack icons; **filename (minus `.png`) is the correct answer**. |
| `manifest.js` | **Auto-generated** list the game reads (name + class tags). |
| `weapons_raw.json` | Weapon list with class tags, pulled from the TF2 Wiki. |
| `gen_manifest.py` | Build step (offline) — scans `icons/` + `weapons_raw.json` → `manifest.js`. |
| `fetch_weapons.py` | Re-pull the weapon/class list from the TF2 Wiki API. |
| `fetch_images.py` | Re-download backpack icons for everything in `weapons_raw.json`. |
| `publish.bat` | One-click: regenerate manifest, commit (prompts for message), push. |

## Where the data comes from
The TF2 Wiki's article pages sit behind an anti-bot wall, but its MediaWiki
**API** (`api.php`) does not. `fetch_weapons.py` reads `Category:Weapons`
intersected with each class category to get a clean, class-tagged list (reskins
/ festive / botkiller variants are excluded). `fetch_images.py` resolves each
weapon's `File:Backpack_<name>.png` via the API and downloads the real image.

## Updating
- **Add/refresh weapons:** `python fetch_weapons.py` then `python fetch_images.py`
  (these hit the network), then `python gen_manifest.py`.
- **Just rebuild the manifest from current icons:** `python gen_manifest.py`
  (offline — this is also what `publish.bat` runs before pushing).

## Local preview
No Node required:
```
python -m http.server 8000
```
Then open http://localhost:8000 via the server (not `file://`).
