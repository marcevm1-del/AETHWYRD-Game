"""AETHWYRD: turn the anime gallery's exported GLBs into rigged, game-ready monster FBX files (Blender 5.x, headless).

    blender -b --factory-startup --python-exit-code 1 -P Tools/blender/import_gallery.py -- --ids mon_goblin,mon_forest_wolf
    blender -b --factory-startup --python-exit-code 1 -P Tools/blender/import_gallery.py -- --all
    options: --src DIR (default E:/Ideas/_gallery/export)   --out DIR (default <src>/fbx)   --ring0-root DIR
             --report JSON (default <out>/import_report.json)

The GLBs come from the gallery export (E:/Ideas/_gallery/export_tools/exporter.js): every part already carries its
toon colour in COLOR_0 (linear) and a JSON sidecar in <src>/meta/<id>.json says which builder made it and, for the
species the gallery sculpts from rigs.json, exactly where each rig bone sits in the model.

For each species it:
  1. imports the GLB; multiplies each part's vertex colour by its material's base colour (the bake: colour lives in
     the "Col" byte-colour corner attribute that Ascend/Toon reads, exactly like the existing monster FBX files);
  2. sorts parts into three materials (AG_toon, AG_glow, AG_translucent; MonsterMaterialPostprocessor puts all of
     them on Ascend/Toon), decimates large parts so the whole model fits its art budget (art_direction.md §12) and
     joins them into one mesh named after the species;
  3. scales to sizeMeters (length for "about N m long" species, else height), feet on z = 0, centred, facing -Y;
  4. builds the species' shared rig from Data/Monsters/rigs.json (rigKey from motion.json, else rigId): bone names,
     parents and deform flags are the rig's own; heads/tails come from the gallery sidecar when the gallery built the
     body on that rig, else the normalised rig is fitted to the model's bounding box axis by axis;
  5. skins the mesh to the deform bones by distance to each bone segment (inverse 4th power, at most 4 bones a
     vertex) and parents it under the armature, so in Unity the mesh and its bones move together under
     MonsterAnimator's "Visual" pivot;
  6. exports FBX with build_rig.export_fbx (the Unity axis fix, no leaf bones) to <out>/<Family>/<id>.fbx, and for
     --ring0-root also to the tracked Ring 0 file names in that folder (Blue_Slime.fbx, Goblin.fbx, ...).
A failure on one species is reported and the run carries on; the exit code is the number of failures.
"""
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import build_rig  # noqa: E402

# The tracked Ring 0 files in Models/Monsters (Ring0SceneBuilder.Model falls back to these names).
RING0_FILES = {
    "mon_blue_slime": "Blue_Slime",
    "mon_goblin": "Goblin",
    "mon_horned_rabbit": "Horned_Rabbit",
    "mon_forest_wolf": "mon_forest_wolf",
    "mon_grukk_goblin_chief_of_hollowpine": "mon_grukk_goblin_chief_of_hollowpine",
}
DECAL_TRIS = 260  # an eye or other painted decal after simplification
MIN_PART_TRIS = 80  # parts this small (eyes, teeth, claws) are never decimated


def arg(name, default=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else True
    return default


# ------------------------------------------------------------------------------------------------------------ data
def load_json(*p):
    with open(os.path.join(ROOT, *p), encoding="utf8") as f:
        return json.load(f)


SPECIES = {s["id"]: s for s in (lambda d: d["species"] if isinstance(d, dict) else d)(load_json("Data", "Monsters", "species.json"))}
RIGS = {r["key"]: r for r in load_json("Data", "Monsters", "rigs.json")["rigs"]}
try:
    MOTION = {e["speciesId"]: e for e in load_json("Data", "Monsters", "motion.json")["species"]}
except (OSError, KeyError):
    MOTION = {}


def rig_key(sid):
    m = MOTION.get(sid)
    if m and m.get("rigKey") in RIGS:
        return m["rigKey"]
    rid = SPECIES[sid].get("rigId") or ""
    rid = rid[4:] if rid.startswith("rig_") else rid
    return rid if rid in RIGS else "medium_biped"


def budget(s):
    """art_direction.md §12 LOD0 ceilings."""
    size = float(s.get("sizeMeters") or 1.0)
    if s.get("isTyrant"):
        return 40000 if size >= 8 else 25000
    if s.get("isUnique"):
        return 10000  # elite
    return 3000 if size < 0.6 else 6000


def is_long(s):
    return bool(re.search(r"about [\d.,]+ ?m long", s.get("look", "")))


def gl_to_blender(p):
    return Vector((p[0], -p[2], p[1]))


# ----------------------------------------------------------------------------------------------------- mesh steps
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def mats():
    out = {}
    for name, col in (("AG_toon", (1, 1, 1, 1)), ("AG_glow", (1, 1, 1, 1)), ("AG_translucent", (1, 1, 1, 0.8))):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
        if name == "AG_glow":
            bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
            bsdf.inputs["Emission Strength"].default_value = 1.0
        m.diffuse_color = col
        out[name] = m
    return out


def base_colour(mat):
    if not mat or not mat.use_nodes:
        return (1, 1, 1)
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        return (1, 1, 1)
    c = b.inputs["Base Color"].default_value
    return (c[0], c[1], c[2])


def bake_colours(o):
    """Vertex colour × material base colour → a 'Col' byte-colour corner attribute (sRGB, like the generator's)."""
    me = o.data
    n = len(me.loops)
    src = me.color_attributes[0] if len(me.color_attributes) else None
    rgba = np.ones((n, 4), np.float32)
    if src is not None:
        if src.domain == "CORNER":
            buf = np.empty(n * 4, np.float32)
            src.data.foreach_get("color", buf)
            rgba = buf.reshape(n, 4)
        else:
            pv = np.empty(len(me.vertices) * 4, np.float32)
            src.data.foreach_get("color", pv)
            vi = np.empty(n, np.int32)
            me.loops.foreach_get("vertex_index", vi)
            rgba = pv.reshape(-1, 4)[vi]
    tint = np.array(base_colour(o.active_material) + (1,), np.float32)
    rgba = rgba * tint
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    col.data.foreach_set("color", rgba.ravel())  # 'color' is linear; Blender stores bytes as sRGB
    me.color_attributes.active_color = col
    me.color_attributes.render_color_index = 0


def simplify_decal(o):
    """Eyes and other painted decals arrive as a fine grid of flat-coloured faces (one cel-palette colour each).
    Merge every same-colour region into one polygon and re-triangulate: crisp shapes at a fraction of the faces."""
    import bmesh
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    lay = bm.loops.layers.color.get("Col")
    keys = {}
    for f in bm.faces:
        c = f.loops[0][lay]
        f.material_index = keys.setdefault((round(c[0], 3), round(c[1], 3), round(c[2], 3)), len(keys))
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(5), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    # Cut the regions apart, then let a collapse decimate straighten the pixel stair-steps of each outline
    # (open borders are kept by the decimator's boundary constraint, so each region keeps its shape).
    seams = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index]
    bmesh.ops.split_edges(bm, edges=seams)
    for f in bm.faces:
        f.material_index = 0
    bm.to_mesh(me)
    bm.free()
    me.update()
    n = tri_count(o)
    if n > DECAL_TRIS:
        m = o.modifiers.new("Decal", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = DECAL_TRIS / n
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)


def import_parts(glb):
    clear()
    bpy.ops.import_scene.gltf(filepath=glb)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o.type == "MESH"]


def prepare_parts(parts, M):
    for o in parts:
        if o.data.users > 1:
            o.data = o.data.copy()
    # Apply world transforms (and clear parents) so every part is plain mesh data in model space.
    for o in parts:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in parts:
        bake_colours(o)
        if o.get("tag") == "decal":
            simplify_decal(o)
        glow = bool(o.get("glow", False))
        alpha = float(o.get("alpha", 1.0) or 1.0)
        mat = M["AG_glow"] if glow else M["AG_translucent"] if alpha < 0.99 else M["AG_toon"]
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = True
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)


def decimate_to(parts, target):
    """Shrink the big parts proportionally so the sum fits `target`; small parts (eyes, claws) are left alone."""
    total = sum(tri_count(o) for o in parts)
    if total <= target:
        return total
    keep = lambda o: tri_count(o) <= MIN_PART_TRIS or o.get("tag") == "decal"  # noqa: E731 - eyes keep their shape
    small = sum(tri_count(o) for o in parts if keep(o))
    big = [o for o in parts if not keep(o)]
    for _ in range(3):  # collapse undershoots/overshoots a little; iterate
        bigsum = sum(tri_count(o) for o in big)
        room = max(target - small, target * 0.5)
        if small + bigsum <= target or bigsum == 0:
            break
        ratio = max(0.02, min(1.0, room / bigsum * 0.95))
        for o in big:
            m = o.modifiers.new("Budget", "DECIMATE")
            m.decimate_type = "COLLAPSE"
            m.ratio = ratio
            m.use_collapse_triangulate = True
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=m.name)
    return sum(tri_count(o) for o in parts)


def join(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o


def bounds(o):
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(0), co.max(0)


# ------------------------------------------------------------------------------------------------------------ rig
def rig_bones(rig, meta, lo_src, hi_src):
    """Bone heads/tails in the imported (pre-scale) model space. From the gallery sidecar when it has them."""
    side = {}
    if meta.get("bones"):
        for n, _p, h, t in meta["bones"]:
            side[n] = (gl_to_blender(h), gl_to_blender(t))
    if side and all(b["name"] in side for b in rig["bones"]):
        return {b["name"]: side[b["name"]] for b in rig["bones"]}, "gallery"
    # Fit the normalised rig to the model's bounding box, axis by axis.
    pts = np.array([b[k] for b in rig["bones"] if b.get("deform", True) for k in ("head", "tail")], np.float32)
    rlo, rhi = pts.min(0), pts.max(0)
    rlo[2] = min(rlo[2], 0.0)
    out = {}
    for b in rig["bones"]:
        hv = []
        for k in ("head", "tail"):
            p = np.array(b[k], np.float32)
            q = np.empty(3, np.float32)
            for a in range(3):
                span = rhi[a] - rlo[a]
                q[a] = lo_src[a] + (p[a] - rlo[a]) / span * (hi_src[a] - lo_src[a]) if span > 1e-6 else (lo_src[a] + hi_src[a]) / 2
            hv.append(Vector(q.tolist()))
        out[b["name"]] = tuple(hv)
    return out, "bbox-fit" + (" (sidecar incomplete)" if side else "")


def make_armature(rig, bones, sid):
    arm = bpy.data.armatures.new(f"{sid}_rig")
    obj = bpy.data.objects.new(f"{sid}_rig", arm)
    bpy.context.scene.collection.objects.link(obj)
    obj["ascend_rig"] = rig["key"]
    obj["ascend_avatar"] = rig.get("unityAvatar", "Generic")
    obj["ascend_source"] = "gallery"
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for b in rig["bones"]:
        e = arm.edit_bones.new(b["name"])
        h, t = bones[b["name"]]
        if (t - h).length < 1e-4:
            t = h + Vector((0, 0, 0.01))
        e.head, e.tail, e.roll = h, t, 0.0
        e.use_deform = bool(b.get("deform", True))
        eb[b["name"]] = e
    for b in rig["bones"]:
        if b.get("parent") in eb:
            eb[b["name"]].parent = eb[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def skin(mesh, arm):
    """Weights by distance to each deform bone segment (1/d^4, top 4, normalised). Returns unweighted count (0)."""
    deform = [b for b in arm.data.bones if b.use_deform]
    co = np.empty(len(mesh.data.vertices) * 3, np.float32)
    mesh.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    D = np.empty((len(co), len(deform)), np.float32)
    for j, b in enumerate(deform):
        a, c = np.array(b.head_local), np.array(b.tail_local)
        ab = c - a
        t = np.clip(((co - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
        D[:, j] = np.linalg.norm(co - (a + t[:, None] * ab), axis=1)
    scale = max(float(np.ptp(co, 0).max()), 1e-3)
    W = 1.0 / (D / scale + 1e-3) ** 4
    k = min(4, len(deform))
    top = np.argsort(-W, axis=1)[:, :k]
    groups = [mesh.vertex_groups.new(name=b.name) for b in deform]
    rows = np.arange(len(co))[:, None]
    w = W[rows, top]
    w = w / w.sum(1, keepdims=True)
    for vi in range(len(co)):
        for jj in range(k):
            if w[vi, jj] > 0.01:
                groups[top[vi, jj]].add([vi], float(w[vi, jj]), "REPLACE")
    mod = mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    mesh.parent = arm
    unweighted = sum(1 for v in mesh.data.vertices if not v.groups)
    return unweighted


# ----------------------------------------------------------------------------------------------------------- main
def convert(sid, src, out_dir, ring0_root):
    s = SPECIES[sid]
    meta_path = os.path.join(src, "meta", sid + ".json")
    meta = json.load(open(meta_path, encoding="utf8")) if os.path.exists(meta_path) else {}
    parts = import_parts(os.path.join(src, "glb", sid + ".glb"))
    if not parts:
        raise RuntimeError("the GLB has no meshes")
    M = mats()
    prepare_parts(parts, M)
    parts = [o for o in bpy.data.objects if o.type == "MESH"]
    tris_src = sum(tri_count(o) for o in parts)
    bud = budget(s)
    decimate_to(parts, bud)
    mesh = join(parts, sid)
    lo, hi = bounds(mesh)
    rk = rig_key(sid)
    rig = RIGS[rk]
    bones, how = rig_bones(rig, meta, lo, hi)

    # Size, feet on the ground, centred; the same transform goes onto the bones.
    size = float(s.get("sizeMeters") or 1.0)
    measured = (hi[1] - lo[1]) if is_long(s) else (hi[2] - lo[2])
    if measured <= 1e-6:
        measured = float((hi - lo).max())
    k = size / measured
    off = Vector((-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k))
    co = np.empty(len(mesh.data.vertices) * 3, np.float32)
    mesh.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) * k + np.array(off)
    mesh.data.vertices.foreach_set("co", co.ravel())
    mesh.data.update()
    bones = {n: (h * k + off, t * k + off) for n, (h, t) in bones.items()}

    arm = make_armature(rig, bones, sid)
    unweighted = skin(mesh, arm)
    lo2, hi2 = bounds(mesh)

    col = bpy.data.collections.new("export")
    bpy.context.scene.collection.children.link(col)
    for o in (arm, mesh):
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    fam = s["family"].replace("/", "-")
    path = os.path.join(out_dir, fam, sid + ".fbx")
    build_rig.export_fbx(arm, col, path)
    written = [path]
    if ring0_root and sid in RING0_FILES:
        p2 = os.path.join(ring0_root, RING0_FILES[sid] + ".fbx")
        build_rig.export_fbx(arm, col, p2)
        written.append(p2)
    return {
        "id": sid, "ok": True, "family": s["family"], "rig": rk, "bones": len(rig["bones"]),
        "deformBones": sum(1 for b in rig["bones"] if b.get("deform", True)), "boneSource": how,
        "via": meta.get("via"), "trisSource": tris_src, "tris": tri_count(mesh), "budget": bud,
        "unweightedVerts": unweighted, "sizeM": [round(float(v), 3) for v in (hi2 - lo2)],
        "partsDroppedInExport": (meta.get("stats") or {}).get("dropped"), "fbx": written,
    }


def main():
    src = arg("--src", "E:/Ideas/_gallery/export")
    out_dir = arg("--out", os.path.join(src, "fbx"))
    ring0_root = arg("--ring0-root")
    ids = arg("--ids")
    if arg("--all"):
        ids = sorted(f[:-4] for f in os.listdir(os.path.join(src, "glb")) if f.startswith("mon_") and f.endswith(".glb"))
    else:
        ids = [i for i in (ids or "").split(",") if i]
    if not ids:
        print("nothing to do: pass --ids a,b or --all")
        return 0
    report_path = arg("--report", os.path.join(out_dir, "import_report.json"))
    results = []
    for sid in ids:
        t = time.time()
        try:
            r = convert(sid, src, out_dir, ring0_root)
        except Exception as e:  # noqa: BLE001 - report and carry on
            import traceback
            r = {"id": sid, "ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-800:]}
        r["sec"] = round(time.time() - t, 1)
        results.append(r)
        print("[gallery] " + json.dumps({k: v for k, v in r.items() if k != "trace"}))
    os.makedirs(os.path.dirname(os.path.abspath(report_path)), exist_ok=True)
    with open(report_path, "w", encoding="utf8") as f:
        json.dump(results, f, indent=1)
    fails = sum(1 for r in results if not r["ok"])
    print(f"[gallery] {len(results) - fails} converted, {fails} failed; report {report_path}")
    return fails


if __name__ == "__main__":
    sys.exit(main())
