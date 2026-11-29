# Third-Party Assets Register

> Everything from outside the project, with its licence and what we do with it. The game is commercial, so only assets whose licence allows commercial use go in. Assets from other studios' games are never used (ideas only; see [[Design Bible/13 Production/Reference Games|Reference Games]]). Source folder: `E:\Ideas\Asset-Library` (supplied 2026-10-25; sorted and renamed 2026-10-25, see `E:\Ideas\README.md`).

## Imported (CC0: commercial use, no attribution required)

All of these are extracted into `Art/ThirdParty/` and imported as Blender assets into `Art/Blender/AssetLibrary_CC0/<pack>.blend`, both local and not in git. Rebuild with `blender -b --factory-startup -P Tools/blender/import_cc0_packs.py`. Contact sheets are in `13_Production/screenshots/cc0/`. Each asset carries licence `CC0-1.0` and its author in its asset metadata.

| Pack | Licence evidence | Assets | Notes |
|---|---|---|---|
| Kenney Retro Fantasy Kit 2.0 | `License.txt` (CC0, kenney.nl) | 105 | Modular stone and wood walls, roofs, towers, stairs, fences, props (GLB) |
| Kenney Retro Textures Fantasy | `License.txt` (CC0) | (textures) | Extracted only; not used yet |
| Nobiax Modular Building | `readme.txt` (CC0 1.0) | 34 | Modern brick and concrete wall kit with 4K textures; fits Gearholm and Cinderhole more than the heartland |
| Nobiax Rocks | `readme.txt` (CC0 1.0) | 5 | FBX 6.1 is too old for Blender 5, so the OBJs beside them are imported |
| Nobiax Bushes, Hedges, Wooden Crates | `readme.txt` (CC0 1.0) | 5 + 5 + 5 | Garden and street dressing |
| 3TD Fantasy Ruins Pack | `3TD_CC0_License_EULA.pdf` in the pack | 12 | COLLADA. Blender 5 dropped that importer, so `Tools/blender/collada_lite.py` reads it. Only the highest detail level is kept, and collision meshes are dropped. The pack's Torque scripts (`.cs`) are ignored, never run |

Kenney UI borders (`kenney_fantasy-ui-borders.zip`, CC0) are 2D UI art and are left for the HUD work.

## Ring 0 downloads (owner approved 2026-11-30)

The owner approved these downloads ("Yes, download 17") and their ingest. Each licence was read on the source's own page on 2026-11-29 and read again just before download on 2026-11-30. The evidence (licence text, URL, date) is in `Resources/Asset-Library/_ring0_scan/licences/<ID>.txt`, and each download's SHA-256 is in `Resources/Asset-Library/_incoming/DOWNLOADS.md`. Both are local, outside git.

The files are extracted into `Art/ThirdParty/<folder>/`, which is local and not in git; each folder has a `PROVENANCE.txt`. Extraction ran in a fresh temp folder, rejected unsafe paths and links, and kept only models, textures, icons, fonts, audio and licence files. These packs contained no scripts, DLLs or `.unitypackage` files. Nothing is imported into Blender or `Game/` yet; the polycounts still have to be checked against the budgets in `art_direction.md` §12.

| Pack (ID) | Folder | Licence evidence | Author | Credit | Notes |
|---|---|---|---|---|---|
| Fantasy Props MegaKit, free Standard tier (A1) | `quaternius_fantasy_props_megakit` | OGA page CC0 + quaternius.com "CC0 License" + `License_Standard.txt` | Quaternius | Not required | 94 props in FBX, OBJ and glTF; 74 MB zip |
| Medieval Village MegaKit, free Standard tier (A2) | `quaternius_medieval_village_megakit` | OGA page CC0 + `License_Standard.txt` (CC0 1.0) | Quaternius | Not required | 176 pieces; 100 MB zip. Overlaps the Brindlewick kit, so watch for a style mix |
| LowPoly Modular Dungeon Pack, May 2019 (A3) | `quaternius_modular_dungeon` | OGA page CC0 + `License.txt` | Quaternius | Not required | 48 pieces in FBX, OBJ and Blend (open with `--factory-startup`) |
| game-icons.net SVG archive (I1) | `game_icons` | game-icons.net/about: CC BY 3.0 + `icons/license.txt` | Per icon (Lorc, Delapouite and others) | **Required:** "Icons made by {author}. Available on https://game-icons.net" for every author used | 4,180 white SVG icons; restyle for the System window |
| Cinzel, EB Garamond, Almendra (F1) | `fonts_ofl` | `OFL.txt` per family (SIL OFL 1.1) | Natanael Gama; Georg Duffner and Octavio Pardo; Ana Sanfelippo | Ship each `OFL.txt` with the font | Almendra has a Reserved Font Name, so a modified copy may not be called Almendra |
| 3 CC0 music tracks (M2) | `music_cc0` | CC0 on each OGA track page | codemanu (A Legend Will Rise), randommind (The Old Tower Inn), tad (Once Upon a Time) | Not required | Placeholder music only |

**Downloaded but held (reference only, not for ingest until the owner decides):** the Quaternius RPG Characters (A4), 4 Poly Haven HDRIs (A8), 6 Poly Haven texture sets (A9) and 6 ambientCG materials (A10). All are CC0 and sit in `Resources/Asset-Library/_incoming/_held/`. They conflict with `art_direction.md` §3 (painted sky, no PBR) and with the rule that human bodies come from `aethwyrd_characters`.

**Owner downloads still to do:** RPG Orchestral Essentials (CC BY 4.0; credit `"<Track>" Composed by Jonathan Shaw ( www.jshaw.co.uk )`), the Kenney kits and sounds, Mixamo, Sonniss and the Asset Store packs. Steps are in `Resources/Asset-Library/_ring0_scan/MANUAL_STEPS.md`.

## Not imported until their licence is confirmed

None of these archives includes a licence file. Before any of them goes in, find each on its download page (most look like OpenGameArt uploads) and record the licence here.

| File | Contents |
|---|---|
| `modular-village-collection.zip` | 142 OBJ modular village pieces (canopies, roofs, cobblestone, wells, props) |
| `dungeon-collection-2.zip` | 90 OBJ dungeon pieces (walls, pillars, stairs, doors, torches) |
| `destroyed-walls-lfa.zip` | Destroyed wall meshes (OBJ, FBX, Maya) |
| `claimed-dungeon-tiles-obj.zip`, `dungeon-tileset-textures-claimed.zip` | "Claimed" dungeon tiles and textures |
| `human-base-mesh.zip`, `potions.blend`, `rts-props.blend` | A human base mesh, potion and RTS props |

## Not for the game

| File | Why |
|---|---|
| `books-oga-gpl.blend` | GPL art. It would oblige us to release derived assets under the GPL, which is a poor fit for a commercial game. Avoid |
| `rea.zip` | "Reverse Engineer Anything", an MCP for reverse-engineering binaries. Taking code or data from other studios' games is ruled out, so it isn't used |
| `tripo-ai-docs.zip`, the two `tripo-showcase-*.mp4` videos | Tripo's blog, SDK notes and two showcase turntables (an orc warrior, a moss-backed turtle) of the sculpted, stylised quality we're aiming for. Reference only |
| `TripoSG.zip` (MIT) | Open-source image-to-3D model. Running it locally means installing PyTorch and downloading model weights. Not done; `localfit` in the AI Game Toolkit already wraps it. `TripoSR` was decided on 2026-11-08, see "AI generation tools" below |
| URPSimpleGenshinShaders (NoiRC256, MIT) | The repo ships five Genshin Impact face-lightmap textures (`Textures/Avatar_*_Tex_FaceLightmap.png`), which is another studio's game data. We have our own `Ascend/Toon` shader, so only the face-SDF idea is used. Checked 2026-11-29 |
| lilToon, UniVRM, VRoid (MIT / per-model terms) | Not added: they would duplicate `Ascend/Toon` and the Blender character pipeline (D-03). `ring0_plan.md` still mentions VRoid, so that is for the owner to settle |
| `asset-sources-and-links.txt` | Bookmarks (Tripo Studio, Sketchfab, Fab, CGTrader, Poly Haven, Freesound, itch.io). Check each asset's licence there before downloading |

## AI generation tools (decided 2026-11-08)

The user asked for TripoSR to help build models and for Gemini and other image generators to be added. These are **tools**, not assets: nothing they make goes into `Game/` until the output has been reviewed, finished (Blender step in `13_Production/monster_model_pipeline.md`) and listed here.

| Tool | What it does | Licence / terms | Where it lives | Status |
|---|---|---|---|---|
| TripoSR (VAST-AI-Research/TripoSR) | One image to a 3D mesh | MIT for code and weights (Tripo AI and Stability AI). Confirm the Hugging Face model card when the weights first download | Clone at `E:\Ideas\AI-Game-Toolkit\TripoSR`; Python env `E:\tsr-venv`; wrapper `Tools/ai3d/triposr_run.py` | Cloned and wrapped. Install and first mesh: see `Tools/ai3d/README.md` |
| Gemini API (Google) | Concept images from text | Google's Gemini API terms apply. Check output ownership and any commercial-use limits before an image is used in the game | `Tools/ai_images/generate_image.py` (stdlib only); key from the environment variable `GEMINI_API_KEY` or `GOOGLE_API_KEY`, set by the user, never stored | Wired, offline-tested. The live call is **not verified** (no key was used) and the model id in `providers.json` is unverified |
| OpenAI Images API | Concept images from text | OpenAI's terms apply; same check as above | Same CLI, `--provider openai`, key from `OPENAI_API_KEY` | Wired, offline-tested, live call not verified |
| Stable Diffusion 1.5 (`stable-diffusion-v1-5/stable-diffusion-v1-5`) | Concept and reference images from text, run locally on the GPU, no API key | CreativeML OpenRAIL-M: commercial use of outputs allowed, subject to the licence's use restrictions. Weights (about 2 GB) download from Hugging Face on first run; the model's safety checker stays on | `Tools/ai_images/local_sd.py`, run with `E:\tsr-venv\Scripts\python.exe` | Installed and run locally; GTX 16-series needs full precision (half precision returns black images) |

**Provenance rules.** Every generated file lands in the gitignored `Art/Generation/staging/` with a sidecar recording tool, model, prompt, date and hash. The AI Game Toolkit repos cloned on 2026-11-08 (`oss-for-generative-ai`, MIT; `awesome-learn-gamedev`, CC0) are reading lists and code samples only; nothing from them is copied into the game.
