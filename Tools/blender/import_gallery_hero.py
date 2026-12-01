"""AETHWYRD: rebuild the anime gallery's hero (buildHero2) on the game's Humanoid rig, contract human_v1 (Blender 5.x).

    blender -b --factory-startup --python-exit-code 1 -P Tools/blender/import_gallery_hero.py
    blender -b ... -P Tools/blender/import_gallery_hero.py -- --src E:/Ideas/_gallery/export --which m,f --out DIR

Input: <src>/glb/hero_<m|f>.glb and <src>/meta/hero_<m|f>.json from the gallery export (exporter.js, hero=1). The
exporter stands the hero in a T-pose, takes the gallery's sword off (the game's sword is its own model) and names
every joint group J_<joint>, so each part arrives under the joint that moves it in the gallery.

Output (default Game/Assets/_Game/Art/Models/Characters): hero_anime_<m|f>.fbx and a json sidecar in the same shape
as human_male_base.json. The armature has every bone of human_male_base.json (62 bones, same names, parents and
humanoid flags; contract human_v1) but stands at the gallery hero's own joints, so Unity's Humanoid avatar keeps
the anime proportions and the locomotion clips retarget onto it through muscle space. The major joints come from
the gallery (hips, spine, chest, neck, head, shoulders, elbows, wrists, hips, knees, ankles); fingers, toes, hair and
cloak bones keep their human_male_base offsets from their parent joint, scaled to the gallery's segment length.
Skinning: each part may only use the bones of the joint it hangs from (plus its neighbours), weighted by distance to
the bone segment (1/d^4, at most 4 bones). Triangles are held to the hero budget (15,000, art_direction.md §12).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import build_rig  # noqa: E402
import import_gallery as IG  # noqa: E402

BUDGET = 15000
HEIGHT = 1.78  # human_male_base.json heightM; the CharacterController and camera are tuned to it
CHAR_DIR = os.path.join(ROOT, "Game", "Assets", "_Game", "Art", "Models", "Characters")
BASE = json.load(open(os.path.join(CHAR_DIR, "human_male_base.json"), encoding="utf8"))
BASE_BONES = {b["name"]: b for b in BASE["rig"]["bones"]}

# Bones whose head/tail come straight from gallery joints (S = side letter L/R, P = Left/Right).
MAJOR = {
    "Hips": ("hips", "spine"), "Spine": ("spine", "chest"), "Chest": ("chest", "chestmid"),
    "UpperChest": ("chestmid", "neck"), "Neck": ("neck", "head"), "Head": ("head", "headtop"),
    "{P}Shoulder": ("clav{S}", "shd{S}"), "{P}UpperArm": ("shd{S}", "elb{S}"), "{P}LowerArm": ("elb{S}", "wr{S}"),
    "{P}Hand": ("wr{S}", "fing{S}"), "{P}UpperLeg": ("hip{S}", "knee{S}"), "{P}LowerLeg": ("knee{S}", "ank{S}"),
}


def gl(p):
    return IG.gl_to_blender(p)


def joint_of(o):
    p = o  # the cloak is itself a named joint mesh
    while p is not None:
        if p.name.startswith("J_"):
            return p.name[2:].split(".")[0]
        p = p.parent
    return "hips"


def allowed_bones(j):
    """Which bones a part hanging from gallery joint j may be weighted to."""
    side = j[-1] if j[-1] in "LR" and not j.startswith("lock") else None
    P = {"L": "Left", "R": "Right"}.get(side, "")
    torso = ["Hips", "Spine", "Chest", "UpperChest"]
    if j in ("hips",):
        return ["Hips", "Spine", "LeftUpperLeg", "RightUpperLeg"]
    if j in ("spine", "rig"):
        return torso + ["LeftShoulder", "RightShoulder"]
    if j in ("chest",):
        return torso + ["Neck", "LeftShoulder", "RightShoulder"]
    if j == "cloak":
        return torso + ["CloakBack_1", "CloakBack_2", "CloakBack_3", "LeftShoulder", "RightShoulder"]
    if j == "neck":
        return ["UpperChest", "Neck", "Head"]
    if j in ("head", "headC") or j.startswith("lock"):
        return ["Head", "HairBack_1", "HairBack_2", "HairBack_3", "HairSideL_1", "HairSideL_2", "HairSideR_1", "HairSideR_2"]
    if j.startswith("shd"):
        return [P + "Shoulder", P + "UpperArm"]
    if j.startswith("elb"):
        return [P + "UpperArm", P + "LowerArm"]
    if j.startswith("wr") or j.startswith("hand"):
        return [P + "LowerArm", P + "Hand"]
    if j.startswith("thumb"):
        return [P + "Hand", P + "ThumbProximal", P + "ThumbIntermediate", P + "ThumbDistal"]
    if j.startswith("fing") or j.startswith("finger"):
        return [P + "Hand"] + [P + f + k for f in ("Index", "Middle", "Ring", "Little") for k in ("Proximal", "Intermediate", "Distal")]
    if j.startswith("hip"):
        return ["Hips", P + "UpperLeg", P + "LowerLeg"]
    if j.startswith("knee"):
        return [P + "UpperLeg", P + "LowerLeg"]
    if j.startswith("ank"):
        return [P + "LowerLeg", P + "Foot", P + "Toes"]
    return torso


def bone_positions(J, top_z):
    """human_v1 heads/tails at the gallery joints. J: joint name -> Blender Vector (already scaled/placed)."""
    J = dict(J)
    J["chestmid"] = (J["chest"] + J["neck"]) / 2
    J["headtop"] = Vector((J["head"].x, J["head"].y, top_z))
    for s in "LR":
        J["clav" + s] = Vector((J["shd" + s].x * 0.12, J["shd" + s].y, J["shd" + s].z + 0.02))
    out = {}
    for name, (h, t) in MAJOR.items():
        for s, p in (("L", "Left"), ("R", "Right")) if "{P}" in name else ((None, None),):
            n = name.format(P=p) if p else name
            out[n] = (J[h.format(S=s)].copy() if s else J[h].copy(), J[t.format(S=s)].copy() if s else J[t].copy())
    # Everything else: the base offset from its nearest mapped ancestor's head, scaled by that bone's length ratio.
    def anchor(n):
        p = BASE_BONES[n]["parent"]
        while p not in out:
            p = BASE_BONES[p]["parent"]
        return p
    pending = [n for n in BASE_BONES if n not in out]
    for n in pending:
        a = anchor(n)
        bh, bt = Vector(BASE_BONES[a]["head"]), Vector(BASE_BONES[a]["tail"])
        gh, gt = out[a]
        k = (gt - gh).length / max((bt - bh).length, 1e-6)
        if a in ("Head", "UpperChest", "Neck"):
            k = HEIGHT / BASE["heightM"]  # hair and cloak: keep the base shape at full size
        b = BASE_BONES[n]
        out[n] = (gh + (Vector(b["head"]) - bh) * k, gh + (Vector(b["tail"]) - bh) * k)
    # Feet: the base foot hangs off the ankle (LowerLeg tail), not the knee.
    for p in ("Left", "Right"):
        ank = out[p + "LowerLeg"][1]
        bank = Vector(BASE_BONES[p + "LowerLeg"]["tail"])
        k = (out[p + "LowerLeg"][1] - out[p + "LowerLeg"][0]).length / (Vector(BASE_BONES[p + "LowerLeg"]["tail"]) - Vector(BASE_BONES[p + "LowerLeg"]["head"])).length
        for n in (p + "Foot", p + "Toes"):
            b = BASE_BONES[n]
            h = ank + (Vector(b["head"]) - bank) * k
            t = ank + (Vector(b["tail"]) - bank) * k
            h.z, t.z = max(h.z, 0.0), max(t.z, 0.0)
            out[n] = (h, t)
    return out


def build(which, src, out_dir):
    sid = "hero_" + which
    meta = json.load(open(os.path.join(src, "meta", sid + ".json"), encoding="utf8"))
    parts = IG.import_parts(os.path.join(src, "glb", sid + ".glb"))
    jmap = {o.name: joint_of(o) for o in parts}
    M = IG.mats()
    IG.prepare_parts(parts, M)
    parts = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in parts:
        o["joint"] = jmap.get(o.name, "hips")
    tris_src = sum(IG.tri_count(o) for o in parts)
    IG.decimate_to(parts, BUDGET)

    # Scale to HEIGHT, feet on z = 0, centred.
    co = np.concatenate([np.array([v.co[:] for v in o.data.vertices], np.float32) for o in parts])
    lo, hi = co.min(0), co.max(0)
    # The male is set to the base body's 1.78 m; the female keeps the gallery's ratio (1.64 / 1.76).
    height = round(HEIGHT * float(meta.get("heightM", 1.76)) / 1.76, 3)
    k = height / float(hi[2] - lo[2])
    off = Vector((-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k))
    for o in parts:
        a = np.array([v.co[:] for v in o.data.vertices], np.float32) * k + np.array(off)
        o.data.vertices.foreach_set("co", a.ravel())
        o.data.update()
    J = {n: gl(p) * k + off for n, p in meta["joints"].items()}
    head_top = max(max(v.co.z for v in o.data.vertices) for o in parts if o["joint"] in ("head", "headC") or o["joint"].startswith("lock"))
    bones = bone_positions(J, head_top)

    # Armature (names, parents, humanoid flags from human_male_base.json).
    arm_name = f"hero_anime_{which}_rig"
    arm = bpy.data.objects.new(arm_name, bpy.data.armatures.new(arm_name))
    bpy.context.scene.collection.objects.link(arm)
    arm["ascend_rig"] = BASE["rig"]["contract"]
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for b in BASE["rig"]["bones"]:
        e = arm.data.edit_bones.new(b["name"])
        h, t = bones[b["name"]]
        if (t - h).length < 1e-4:
            t = h + Vector((0, 0, 0.01))
        e.head, e.tail, e.roll = h, t, 0.0
        eb[b["name"]] = e
    for b in BASE["rig"]["bones"]:
        if b["parent"]:
            eb[b["name"]].parent = eb[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")

    # Skin each part to the bones of its joint, then join into one body mesh.
    segs = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in arm.data.bones}
    for o in parts:
        names = [n for n in allowed_bones(o["joint"]) if n in segs]
        c = np.array([v.co[:] for v in o.data.vertices], np.float32)
        D = np.empty((len(c), len(names)), np.float32)
        for j, n in enumerate(names):
            a, b = segs[n]
            ab = b - a
            t = np.clip(((c - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
            D[:, j] = np.linalg.norm(c - (a + t[:, None] * ab), axis=1)
        W = 1.0 / (D / HEIGHT + 2e-3) ** 4
        kk = min(4, len(names))
        top = np.argsort(-W, axis=1)[:, :kk]
        w = W[np.arange(len(c))[:, None], top]
        w = w / w.sum(1, keepdims=True)
        groups = {n: o.vertex_groups.new(name=n) for n in names}
        for vi in range(len(c)):
            for jj in range(kk):
                if w[vi, jj] > 0.01:
                    groups[names[top[vi, jj]]].add([vi], float(w[vi, jj]), "REPLACE")
    body = IG.join(parts, f"hero_anime_{which}_body")
    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    body.parent = arm
    unweighted = sum(1 for v in body.data.vertices if not v.groups)

    col = bpy.data.collections.new("export")
    bpy.context.scene.collection.children.link(col)
    for o in (arm, body):
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    os.makedirs(out_dir, exist_ok=True)
    fid = f"hero_anime_{which}"
    path = os.path.join(out_dir, fid + ".fbx")
    build_rig.export_fbx(arm, col, path)

    side = {
        "id": fid, "body": fid, "sex": "female" if which == "f" else "male", "heightM": height,
        "source": "anime redesign gallery, " + meta.get("via", "buildHero2") + " (E:/Ideas/_gallery, owner's own design)",
        "rig": {"contract": BASE["rig"]["contract"], "armature": arm_name, "restPose": "T", "forward": BASE["rig"]["forward"],
                "humanoidBones": sum(1 for b in BASE["rig"]["bones"] if b["humanoid"]), "extraBones": BASE["rig"]["extraBones"],
                "bones": [{"name": b.name, "parent": b.parent.name if b.parent else None,
                           "head": [round(x, 5) for x in b.head_local], "tail": [round(x, 5) for x in b.tail_local],
                           "humanoid": BASE_BONES[b.name]["humanoid"]} for b in arm.data.bones]},
        "parts": [{"part": "body", "object": body.name, "material": sorted({s.material.name for s in body.material_slots if s.material}),
                   "triangles": IG.tri_count(body), "trianglesSource": tris_src, "shapeKeys": [], "colourAttribute": "Col",
                   "unweightedVertices": unweighted}],
        "unity": BASE["unity"],
    }
    with open(os.path.join(out_dir, fid + ".json"), "w", encoding="utf8") as f:
        json.dump(side, f, indent=1)
    r = {"id": fid, "ok": unweighted == 0 and IG.tri_count(body) <= BUDGET, "trisSource": tris_src, "tris": IG.tri_count(body),
         "budget": BUDGET, "bones": len(arm.data.bones), "unweightedVerts": unweighted, "fbx": path}
    print("[hero] " + json.dumps(r))
    return r


def main():
    src = IG.arg("--src", "E:/Ideas/_gallery/export")
    out_dir = IG.arg("--out", CHAR_DIR)
    fails = 0
    for w in (IG.arg("--which", "m,f")).split(","):
        try:
            fails += 0 if build(w, src, out_dir)["ok"] else 1
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print(f"[hero] hero_{w} FAILED: {e}")
            fails += 1
    return fails


if __name__ == "__main__":
    sys.exit(main())
