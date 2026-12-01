"""Make export_gallery.html: a copy of gallery.html with the builders exposed for the exporter.

Changes (nothing else is touched):
  1. loads three.js r128 GLTFExporter after GLTFLoader;
  2. GEN.build keeps its rig bones on root.userData.__rigB (so the Blender step knows where every rigs.json bone is);
  3. buildHero2 keeps its joints on root.userData.J;
  4. loads export_tools/exporter.js after the page's own script.
"""
import os
import re
import sys

GALLERY = sys.argv[1] if len(sys.argv) > 1 else "E:/Ideas/_gallery"  # the owner's gallery folder (outside the repo)
SRC = os.path.join(GALLERY, "gallery.html")
DST = os.path.join(GALLERY, "export_gallery.html")  # expects exporter.js at <GALLERY>/export_tools/exporter.js

s = open(SRC, encoding="utf-8").read()

loader = '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>'
assert s.count(loader) == 1
s = s.replace(loader, loader + '\n<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/exporters/GLTFExporter.js"></script>')

anchor = "const baseY = root.position.y;"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + " root.userData.__rigB = B;")

i = s.index("function buildHero2(")
ret = "  return {\n    root, actions: ['Idle', 'Battle', 'Look']"
j = s.index(ret, i)
s = s[:j] + "  root.userData.J = { hips, spine, chest, neck, head, headC, legs, arms, locks, sheath, swordDrawn, cloakMesh: cloak.mesh };\n" + s[j:]

end = "try{window.__boot()}catch(e){console.error(e);document.title=\"ERR \"+e.message}\n</script>"
assert s.count(end) == 1, s.count(end)
s = s.replace(end, end + '\n<script src="export_tools/exporter.js"></script>')

open(DST, "w", encoding="utf-8").write(s)
print("wrote", os.path.abspath(DST), len(s))
