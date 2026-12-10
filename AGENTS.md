# The Drop-Off · Run of Show app — instructions for Claude

Read this whole file before changing anything. The app is live on set; a broken push breaks it on everyone's phone.

## What this is

A static PWA (no build step) served by GitHub Pages from `main`, repo root:
https://jucarol00.github.io/dropoff-ros/

| File | What it is |
|---|---|
| `index.html` | Day picker |
| `sun.html` | Sun 13 Dec · Host + HQ day · **both episodes** (`DAY.ep = "both"`) |
| `mon.html` | Mon 14 Dec · **Ep 2 · Mariana** |
| `tue.html` | Tue 15 Dec · **Ep 1 · Badchieff** |
| `episodes.html` | Ep 1 + Ep 2 in story order. **Generated** — never edit by hand (see below) |
| `img/` | All frames (jpg / animated gif) |
| `sw.js` | Service worker: offline cache (`CACHE` name + `FILES` list) |
| `tools/` | Helper scripts (below) |

Each day page has three tabs: Run of show, Live, Notes (+ a link to Episodes).

## Where the data lives

Each day file has **one line** inside its `<script>`:

```
const DAY={...}, CUES={...}, G={...}, SLOT={...}, SHEET={...}, BUILT={...};
```

Edit it only by parsing that line with Python `json`, changing the object, and writing it back with
`json.dumps(obj, ensure_ascii=False, separators=(',',':')).replace('</','<\\/')`. Never hand-edit the JSON text.
Pattern that works: `re.search(r'const DAY=(.*?), CUES=(.*?), G=(.*?), SLOT=', html)`.

- `DAY.blocks[]` — time slots in shooting order. `blocks[i].cues` = shot ids in shooting order for that slot. **The order of `cues` is the shooting order.** `t`, `title`, `loc`, `shots`, `note`, `kind` describe the slot. `DAY.flags` = "Check before the day" list.
- `CUES[id]` — one shot. Extra keys used by the app:
  - `alt: true` → an "Alt" re-shoot (ids like `1.1-B Alt`), shown in purple.
  - `reset: true` → the RESET slide on Sunday (after 1.1-D: "from the beginning, now Ep 2").
  - `title` → orange label above the action (Sunday 1.2-A = "Introduction shot").
  - `labelOverride` → shown instead of the id (Sunday 4.2-F = "Product details"; Mon/Tue stay "4.2-F").
- `G[id]` — list of image paths for that shot. **First = main frame**; the others show right under it in Live.
- `SLOT[blockIndex]` — schedule reference / look images for a block (keys are block indexes as strings; if you insert or remove a block, shift these keys).
- `SHEET`, `BUILT` — built-in fallback copy of the sheet and the shot list at build time. Don't touch unless rebuilding.

Ticks are saved per phone under `bi:id` (block index : shot id). Inserting/removing a block before others resets ticks on that day for the shifted blocks — fine before the shoot day, avoid on the day.

## What comes from the Google Sheet (don't hard-code it)

Text content syncs live from the sheet "TheDropOff - EPISODE STRUCTURE" (tabs starting **`EP1 Structure`** / **`EP2 Structure`**; tabs starting with anything else, e.g. `[OLD] …` or `EP 1_SCHEDULE…`, are ignored) through an Apps Script web app (`SCRIPT_URL_DEFAULT` in the day files). Synced: key events / action, camera shotlist, Trent/Julia, script, prompts, graphics, notes, art dept, renamed shots, new shots.

- **To change script, prompts, graphics or camera text → edit the sheet**, not the app. The app picks it up within 5 min or on "Sheet sync".
- Camera grid: each `-` bullet in a camera cell = one set-up (1st bullet = SETUP 1, 2nd = SETUP 2 …). An extra row under a shot also becomes the next set-up.
- Shooting order, time slots, images, Alt/RESET/labels are **not** in the sheet — they live in the day files.
- Image sync from the sheet is intentionally **off** (Google's in-cell image URLs expire). Images only come from `img/`.
- Don't change `SCRIPT_URL_DEFAULT`, the sync/parse code, or the localStorage keys.

## How to do common requests

Run from the repo root. Needs Python 3 + Pillow (`pip install pillow`) and ffmpeg for GIFs.

| Request | Command |
|---|---|
| Replace all images of a shot | `DAYS=mon python3 tools/set_imgs.py 4.2-C path/a.png path/b.png` |
| Add images to a shot (keep existing) | `ADD=1 DAYS=mon python3 tools/set_imgs.py 4.2-C path/c.png` |
| Replace only the Nth image (0 = first) | `python3 tools/replace_nth.py mon 4.2-C 1 path/new.jpg` |
| Reorder / remove / move shots | Edit `DAY.blocks[].cues` with Python (see "Where the data lives"); remove from `CUES`/`G` only if the shot is gone from that day entirely |

- `DAYS` = comma list of `sun,mon,tue`. `set_imgs.py` also updates the matching `X Alt` shot on that day. Always pass the day the person means.
- The scripts resize (jpg 1600 px, q82; GIF 480 px, 10 fps), add the files to `sw.js` and bump the cache version. If you add images by hand, do both yourself (`FILES` list + `dropoff-ros-vN` → `vN+1`).
- Flip / crop / overlay first with Pillow, then run the script on the result. Trim player bars or screenshot borders.
- **After any change to a day file, regenerate Episodes:** `python3 tools/make_episodes.py .`

## Before you push

1. Check the HTML still runs (no JS errors), e.g. with node + jsdom, or at least that the data line parses.
2. Confirm with the person which day/episode a change is for when it isn't stated ("Mariana" = `mon`, "Badchieff" = `tue`, intros/HQ = `sun`).
3. **Batch everything into one commit and one push.** GitHub Pages redeploys on every push; several pushes within a minute or two make deployments fail and the site stays on an old version until the last one finishes. Wait for "Deployed" before pushing again.
4. Tell the person to fully close and reopen the app (with internet) to see the change.

## People

- Júlia (repo owner, Production Assistant, NOFOMO.TV) builds and maintains this. Trent owns the sheet.
- The team writes in Portuguese and English; answer in the language you're asked in.
