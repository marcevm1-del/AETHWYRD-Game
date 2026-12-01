"""AETHWYRD: check the gallery-converted FBX files and render a contact sheet (Blender 5.x, headless).

    blender -b --factory-startup --python-exit-code 1 -P Tools/blender/check_gallery.py -- --fbx a.fbx,b.fbx --out reports/gallery_conversion_<date>
    blender -b ... -P Tools/blender/check_gallery.py -- --dir E:/Ideas/_gallery/export/fbx --out ...   (every FBX under DIR)

For each FBX it re-imports the file exactly as Unity will read it and reports: triangles against the art budget
(art_direction.md §12), the armature's bones against the species' rig in Data/Monsters/rigs.json (missing and extra
names), vertices with no weight or more than 4 influences, the "Col" vertex-colour attribute, materials and the
size against sizeMeters. It renders four tiles per model (front, side, three-quarter, and three-quarter with a test
pose that bends every deform bone, to show the skin follows the rig) into <out>/contact_sheet[_N].png, and writes
<out>/check.json and <out>/check.md. The exit code is the number of models that fail a hard check
(missing bones, unweighted vertices, no colour, over budget).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import import_gallery as IG  # noqa: E402  (data helpers only; importing it runs nothing)

TILE = 360
PER_SHEET = 8


def arg(name, default=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else True
    return default


def species_of(path):
    sid = os.path.splitext(os.path.basename(path))[0]
    if sid in IG.SPECIES:
        return sid
    for k, v in IG.RING0_FILES.items():
        if v == sid:
            return k
    return None


def check(path):
    IG.clear()
    bpy.ops.import_scene.fbx(filepath=path)
    sid = species_of(path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    r = {"file": path.replace("\\", "/"), "id": sid, "problems": []}
    if not meshes:
        r["problems"].append("no mesh")
        return r, None, None
    m = meshes[0]
    r["tris"] = sum(IG.tri_count(o) for o in meshes)
    r["materials"] = sorted({s.material.name for o in meshes for s in o.material_slots if s.material})
    r["colour"] = [a.name for a in m.data.color_attributes]
    if "Col" not in r["colour"]:
        r["problems"].append("no Col vertex colour")
    if sid:
        s = IG.SPECIES[sid]
        r["budget"] = IG.budget(s)
        if r["tris"] > r["budget"]:
            r["problems"].append(f"over budget ({r['tris']} > {r['budget']})")
        rk = IG.rig_key(sid)
        rig = IG.RIGS[rk]
        r["rig"] = rk
        want = {b["name"] for b in rig["bones"]}
        have = {b.name for a in arms for b in a.data.bones}
        r["bones"] = len(have)
        r["missingBones"] = sorted(want - have)
        r["extraBones"] = sorted(have - want)
        if r["missingBones"]:
            r["problems"].append(f"{len(r['missingBones'])} rig bones missing")
        deform = {b["name"] for b in rig["bones"] if b.get("deform", True)}
        used = {g.name for g in m.vertex_groups}
        r["deformBonesUsed"] = len(used & deform)
        r["deformBones"] = len(deform)
        bb = [m.matrix_world @ Vector(c) for c in m.bound_box]
        dims = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
        r["sizeM"] = [round(x, 3) for x in dims]
        r["sizeTarget"] = s.get("sizeMeters")
        r["measuredBy"] = "length" if IG.is_long(s) else "height"
        got = dims[1] if IG.is_long(s) else dims[2]
        if abs(got - float(s.get("sizeMeters") or got)) > 0.05 * got + 0.01:
            r["problems"].append(f"size {got:.2f} m vs {s.get('sizeMeters')} m")
    elif os.path.basename(path).startswith("hero_anime_"):
        # The hero: every bone of the human_v1 contract (human_male_base.json), the hero budget, 1.78 m tall.
        base = json.load(open(os.path.join(ROOT, "Game", "Assets", "_Game", "Art", "Models", "Characters", "human_male_base.json"), encoding="utf8"))
        want = {b["name"] for b in base["rig"]["bones"]}
        have = {b.name for a in arms for b in a.data.bones}
        r["id"], r["rig"], r["budget"], r["bones"] = os.path.basename(path)[:-4], base["rig"]["contract"], 15000, len(have)
        r["missingBones"], r["extraBones"] = sorted(want - have), sorted(have - want)
        r["deformBones"] = len(want)
        r["deformBonesUsed"] = len({g.name for g in m.vertex_groups} & want)
        if r["missingBones"]:
            r["problems"].append(f"{len(r['missingBones'])} human_v1 bones missing")
        if r["tris"] > r["budget"]:
            r["problems"].append(f"over budget ({r['tris']} > {r['budget']})")
        bb = [m.matrix_world @ Vector(c) for c in m.bound_box]
        r["sizeM"] = [round(max(v[i] for v in bb) - min(v[i] for v in bb), 3) for i in range(3)]
        side = os.path.splitext(path)[0] + ".json"
        r["sizeTarget"] = json.load(open(side, encoding="utf8"))["heightM"] if os.path.exists(side) else base["heightM"]
        r["measuredBy"] = "height"
        if abs(r["sizeM"][2] - r["sizeTarget"]) > 0.02:
            r["problems"].append(f"height {r['sizeM'][2]} m vs {r['sizeTarget']} m")
    else:
        r["problems"].append("file name is not a species id")
    unweighted = sum(1 for v in m.data.vertices if not v.groups)
    over4 = sum(1 for v in m.data.vertices if len(v.groups) > 4)
    r["unweightedVerts"], r["over4Influences"] = unweighted, over4
    if not arms:
        r["problems"].append("no armature")
    elif unweighted:
        r["problems"].append(f"{unweighted} unweighted vertices")
    if over4:
        r["problems"].append(f"{over4} vertices with more than 4 bones")
    return r, m, arms[0] if arms else None


def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "VERTEX"
    sc.display.shading.show_cavity = False
    sc.display.shading.show_object_outline = True
    sc.render.resolution_x = sc.render.resolution_y = TILE
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.display.shading.background_type = "VIEWPORT"
    sc.display.shading.background_color = (0.86, 0.9, 0.95)
    sc.render.image_settings.file_format = "PNG"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    sc.camera = cam
    return cam


def render_tiles(mesh, arm, tmp):
    cam = setup_render()
    bb = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)])
    hi = Vector([max(v[i] for v in bb) for i in range(3)])
    ctr, ext = (lo + hi) / 2, (hi - lo)
    cam.data.ortho_scale = max(ext) * 1.25
    views = [("front", 0.0, 0.0), ("side", 90.0, 0.0), ("3q", 35.0, 0.0), ("pose", 35.0, 1.0)]
    out = []
    for name, yaw, pose in views:
        if arm is not None:
            for i, pb in enumerate(arm.pose.bones):
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = (math.radians(18 * pose * (1 if i % 2 else -1)), 0, math.radians(12 * pose * (1 if i % 3 else -1))) if pb.parent else (0, 0, 0)
        a = math.radians(yaw)
        d = max(ext) * 4
        # Creatures face -Y: the front view looks from -Y.
        cam.location = ctr + Vector((math.sin(a) * d, -math.cos(a) * d, ext.z * 0.35 + d * 0.12))
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(tmp, f"{name}.png")
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(p)
        px = np.array(img.pixels[:], np.float32).reshape(TILE, TILE, 4)
        bpy.data.images.remove(img)
        out.append(px)
    return np.concatenate(out, axis=1)


def save_sheet(rows, path):
    sheet = np.concatenate(rows[::-1], axis=0)  # Blender images are bottom-up
    h, w = sheet.shape[:2]
    img = bpy.data.images.new("sheet", w, h, alpha=True)
    img.pixels[:] = sheet.ravel()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def main():
    out = os.path.abspath(arg("--out", os.path.join(ROOT, "reports", "gallery_conversion")))  # Blender reads relative paths as blend-relative
    os.makedirs(out, exist_ok=True)
    files = [f for f in (arg("--fbx") or "").split(",") if f]
    if arg("--dir"):
        for dp, _dn, fn in os.walk(arg("--dir")):
            files += [os.path.join(dp, f) for f in sorted(fn) if f.endswith(".fbx")]
    tmp = os.path.join(out, "_tiles")
    os.makedirs(tmp, exist_ok=True)
    results, rows, sheets = [], [], []
    for f in files:
        try:
            r, mesh, arm = check(f)
            if mesh is not None and not arg("--no-sheet"):
                rows.append(render_tiles(mesh, arm, tmp))
        except Exception as e:  # noqa: BLE001
            r = {"file": f, "problems": [f"{type(e).__name__}: {e}"]}
        results.append(r)
        print("[check] " + json.dumps(r))
        if len(rows) == PER_SHEET:
            sheets.append(os.path.join(out, f"contact_sheet_{len(sheets) + 1}.png"))
            save_sheet(rows, sheets[-1])
            rows = []
    if rows:
        sheets.append(os.path.join(out, "contact_sheet.png" if not sheets else f"contact_sheet_{len(sheets) + 1}.png"))
        save_sheet(rows, sheets[-1])
    for p in os.listdir(tmp):
        os.remove(os.path.join(tmp, p))
    os.rmdir(tmp)
    with open(os.path.join(out, "check.json"), "w", encoding="utf8") as fh:
        json.dump(results, fh, indent=1)
    lines = ["| Model | Rig | Bones (missing) | Deform bones used | Tris / budget | Size m (target) | Problems |", "|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r.get('id') or os.path.basename(r['file'])} | {r.get('rig', '')} | {r.get('bones', '')} ({len(r.get('missingBones', []))}) | "
                     f"{r.get('deformBonesUsed', '')}/{r.get('deformBones', '')} | {r.get('tris', '')} / {r.get('budget', '')} | "
                     f"{r.get('sizeM', '')} ({r.get('sizeTarget', '')} {r.get('measuredBy', '')}) | {'; '.join(r['problems']) or 'none'} |")
    lines.append("")
    lines.append("Contact sheets (rows in the order above; tiles: front, side, three-quarter, test pose): " + ", ".join(os.path.basename(s) for s in sheets))
    with open(os.path.join(out, "check.md"), "w", encoding="utf8") as fh:
        fh.write("\n".join(lines) + "\n")
    bad = sum(1 for r in results if r["problems"])
    print(f"[check] {len(results) - bad} clean, {bad} with problems; {out}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
