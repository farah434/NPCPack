"""Offline validation of the NPCPack source kit. No Unreal needed.
Needs Blender's Python (pip install bpy==5.0.* on Python 3.11, or: blender -b -P Tools/validate_pack.py).
Usage: python Tools/validate_pack.py [--write-manifest-counts] [--json report.json]
FAIL = broken. WARN = known limitation worth reporting. Exit code 1 if any FAIL."""
import bpy, json, os, sys, re, glob, struct, hashlib
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(K, "SourceAssets")
CLIPS = ["Idle", "Walk", "Run", "TurnLeft90", "TurnRight90", "Interact", "Jump"]
results = []
def check(group, name, ok, detail="", warn=False):
    results.append({"group": group, "check": name, "status": "PASS" if ok else ("WARN" if warn else "FAIL"), "detail": detail})

def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p)
    o = [x for x in bpy.data.objects if x.type == "MESH"]; a = [x for x in bpy.data.objects if x.type == "ARMATURE"]
    return (o[0] if o else None), a[0]
def hier(a): return {b.name: (b.parent.name if b.parent else None) for b in a.data.bones}

man = json.load(open(os.path.join(S, "manifest.json")))
check("files", "12 characters in manifest", len(man) == 12, str(len(man)))
expected = set(); ref_hier = None; stats = {}; counts_ok = True
for n, c in man.items():
    meshes = [c["mesh"]] + c["lods"]
    anims = [f"{n}/Animations/{f}" for f in c["animations"]]
    expected |= set(meshes + anims)
    names_ok = meshes == [f"{n}/SK_{n}.fbx"] + [f"{n}/SK_{n}_LOD{i}.fbx" for i in (1, 2, 3)] and \
        sorted(c["animations"]) == sorted(f"A_{n}_{x}.fbx" for x in CLIPS)
    check("naming", f"{n}: SK_/A_ naming, 3 LODs, 7 clips", names_ok)
    missing = [f for f in meshes + anims if not os.path.isfile(os.path.join(S, f))]
    check("files", f"{n}: all FBX present", not missing, ", ".join(missing))
    stats[n] = {}; base_slots = None; prev = None
    for lod, f in enumerate(meshes):
        o, a = load(os.path.join(S, f)); me = o.data; h = hier(a)
        ref_hier = ref_hier or h
        uv = me.uv_layers[0].data if me.uv_layers else None
        tris = sum(len(p.vertices) - 2 for p in me.polygons); quads = sum(len(p.vertices) == 4 for p in me.polygons)
        zero_area = sum(p.area < 1e-10 for p in me.polygons); ngon = sum(len(p.vertices) > 4 for p in me.polygons)
        zero_uv = 0
        for p in me.polygons:
            q = [uv[i].uv for i in p.loop_indices]
            zero_uv += abs(sum(q[i].x * q[(i + 1) % len(q)].y - q[(i + 1) % len(q)].x * q[i].y for i in range(len(q)))) / 2 < 1e-10
        used = set(); unw = bad = inf = 0
        for v in me.vertices:
            w = [g.weight for g in v.groups if g.weight > 1e-5]; inf = max(inf, len(w))
            unw += not w; bad += bool(w) and abs(sum(w) - 1) > 0.02
        for p in me.polygons: used.update(p.vertices)
        loose = len(me.vertices) - len(used)
        slots = [m.name.split(".")[0] for m in me.materials]
        t = f"{n} LOD{lod}"
        check("skeleton", f"{t}: 60 bones, same hierarchy as all others", h == ref_hier and len(h) == 60, f"{len(h)} bones")
        check("weights", f"{t}: every vertex weighted and normalised", not unw and not bad, f"unweighted={unw} bad_sum={bad}")
        check("weights", f"{t}: at most 4 influences", inf <= 4, f"max={inf}", warn=lod > 0)
        check("geometry", f"{t}: no n-gons", not ngon, str(ngon))
        check("geometry", f"{t}: no zero-area faces", not zero_area, str(zero_area), warn=True)
        check("geometry", f"{t}: no loose vertices", not loose, str(loose), warn=True)
        check("uv", f"{t}: one UV layer", len(me.uv_layers) == 1, str(len(me.uv_layers)))
        check("uv", f"{t}: no collapsed UV faces", not zero_uv, str(zero_uv), warn=True)
        check("materials", f"{t}: slots exist in manifest", all(s in c["materials"] for s in slots), str(slots))
        base_slots = base_slots or slots
        check("materials", f"{t}: same slots as LOD0", slots == base_slots, "", warn=True)
        if prev: check("geometry", f"{t}: fewer triangles than previous LOD", tris < prev, f"{prev}->{tris}")
        prev = tris; stats[n][f"LOD{lod}"] = tris
        if lod == 0:
            zs = [(o.matrix_world @ v.co).z for v in me.vertices]
            stats[n].update(height=round(max(zs) - min(zs), 3), quad_share=round(100 * quads / len(me.polygons)))
    for f in anims:
        _, a = load(os.path.join(S, f))
        check("animation", f"{os.path.basename(f)}: same skeleton, has keys", hier(a) == ref_hier and bool(bpy.data.actions))
    old = c.get("triangles", {}); new = {k: stats[n][k] for k in ("LOD0", "LOD1", "LOD2", "LOD3")}
    if "--write-manifest-counts" in sys.argv: c["triangles"] = new
    else: check("manifest", f"{n}: triangle counts match FBX", old == new, f"manifest={old} actual={new}")
    for m, spec in c["materials"].items():
        miss = [v for k, v in spec.items() if k in ("base", "normal", "orm") and v and not os.path.isfile(os.path.join(S, "Textures", v))]
        if miss: check("textures", f"{m}: textures present", False, ", ".join(miss))
check("textures", "all manifest textures present", not any(r["group"] == "textures" for r in results))
if "--write-manifest-counts" in sys.argv:
    open(os.path.join(S, "manifest.json"), "w", newline="\n").write(json.dumps(man, indent=1))
on_disk = {os.path.relpath(p, S).replace("\\", "/") for p in glob.glob(os.path.join(S, "**", "*.fbx"), recursive=True)}
check("files", "no FBX outside the manifest", not (on_disk - expected), ", ".join(sorted(on_disk - expected)))
sys.path.insert(0, os.path.join(K, "Tools"))
from png_size import png_sizes
bad = [f for f, (w, h) in png_sizes(os.path.join(S, "Textures")).items() if w != h or w & (w - 1) or w > 4096]
check("textures", "square power-of-two, <= 4096", not bad, ", ".join(bad[:5]))

# ---- Unreal content (binary inspection only)
C = os.path.join(K, "Content")
assets = [p for p in glob.glob(os.path.join(C, "**", "*.u*"), recursive=True)]
have = {"/Game/" + os.path.relpath(p, C).replace("\\", "/").rsplit(".", 1)[0] for p in assets}
missing = set()
for p in assets:
    for ref in set(re.findall(rb"/Game/[A-Za-z0-9_/\-]+", open(p, "rb").read())):
        r = ref.decode()
        if r not in have and not r.endswith("_C") and not any(h.startswith(r + "/") for h in have): missing.add(r)
check("unreal", "no missing /Game references", not missing, ", ".join(sorted(missing)[:5]))
for mapname, npcs in (("L_Showcase", 12), ("L_AnimationGallery", 7)):
    b = open(os.path.join(C, "NPCPack", "Maps", mapname + ".umap"), "rb").read()
    count = lambda rot: len(re.findall(re.escape(struct.pack("<3d", *rot)), b))
    good = count((0, 90, 0)); tipped = count((90, 0, 0)); start = count((0, -90, 0))
    check("C1", f"{mapname}: NPCs and labels yaw 90, PlayerStart yaw -90", good == 2 * npcs and tipped == 0 and start == 1,
          f"yaw90={good} pitch90={tipped} playerstart={start}")
src = open(os.path.join(K, "Scripts", "import_npc_pack.py"), encoding="utf-8").read()
check("C1", "import script names Rotator arguments", src.count("unreal.Rotator(pitch=0") == 4 and "Rotator(0, 90, 0)" not in src)

sums = os.path.join(K, "SHA256SUMS.txt")
if "--write-manifest-counts" not in sys.argv:
    wrong = []
    for line in open(sums, encoding="utf-8"):
        h, rel = line.split(None, 1); p = os.path.join(K, rel.strip())
        if not os.path.isfile(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
            wrong.append(rel.strip())
    check("checksums", "SHA256SUMS.txt matches", not wrong, ", ".join(wrong[:5]))

fails = [r for r in results if r["status"] == "FAIL"]; warns = [r for r in results if r["status"] == "WARN"]
print(f"SUMMARY pass={len(results)-len(fails)-len(warns)} warn={len(warns)} fail={len(fails)}")
for r in fails + warns: print(r["status"], r["group"], r["check"], r["detail"][:160])
if "--json" in sys.argv:
    json.dump({"results": results, "stats": stats}, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
sys.exit(1 if fails else 0)
