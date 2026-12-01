# Gallery export (anime redesign gallery -> GLB)

Turns the owner's anime redesign gallery (`E:/Ideas/_gallery/gallery.html`, three.js r128, outside the repo) into GLB
files for `Tools/blender/import_gallery.py` (monsters) and `Tools/blender/import_gallery_hero.py` (the hero).

1. Copy `exporter.js` to `E:/Ideas/_gallery/export_tools/`, then `python make_export_page.py` writes
   `export_gallery.html` beside the gallery (four small patches, listed in the script; the gallery itself is untouched).
2. `python -I serve_export.py 8766` serves the gallery folder and writes POSTed files to `<gallery>/export/`.
3. `sh run_export.sh "hero=1&ids=mon_goblin,mon_forest_wolf"` (or `from=0&to=100`) runs headless Chrome; one JSON
   line per model lands in `export/log.jsonl`, GLBs in `export/glb/`, sidecars in `export/meta/`.

What the exporter does: builds each model with the gallery's own builders (hand-made ones where the gallery has
them, `GEN.build` otherwise), bakes the toon colours into vertex colours, drops ink-outline hulls and glow sprites,
turns eye and decal textures into flat-coloured geometry on a 6-colour palette, and records the rig bone positions
the gallery sculpted on. The 50 external `MLIB_BLOBS` models are never loaded (no licence on record); those species
use the code-built body. The VRoid/VRM hero is not used; the hero is `buildHero2`, stood in a T-pose without its sword.
