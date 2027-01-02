"""Render the marketplace preview images (Previews/G01-G07 and SourceAssets/Previews/lineup.png) from SourceAssets.
Blender Cycles renders, NOT Unreal captures. Needs bpy 5.0 + Pillow. Usage: python Tools/render_previews.py [tiles|sheets]"""
import bpy, json, math, os, sys
from mathutils import Vector
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(K, "SourceAssets")
TMP = os.environ.get("NPC_TILES", os.path.join(K, "Saved", "preview_tiles"))
man = json.load(open(os.path.join(S, "manifest.json")))
NAMES = ["MaleCivilian", "FemaleCivilian", "PoliceOfficer", "SecurityGuard", "ConstructionWorker", "Mechanic",
         "Shopkeeper", "DeliveryWorker", "Doctor", "Nurse", "Businessman", "StreetVendor"]
BG = (154, 156, 160)

def load(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f"{S}/{man[n]['mesh']}")
    o = [x for x in bpy.data.objects if x.type == "MESH"][0]; a = [x for x in bpy.data.objects if x.type == "ARMATURE"][0]
    for m in o.data.materials:
        spec = man[n]["materials"][m.name.split(".")[0]]
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0])
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{S}/Textures/{spec['base']}"); nt.links.new(t.outputs[0], b.inputs["Base Color"])
        if spec.get("alpha"): nt.links.new(t.outputs[1], b.inputs["Alpha"])
        if spec.get("orm"):
            r = nt.nodes.new("ShaderNodeTexImage"); r.image = bpy.data.images.load(f"{S}/Textures/{spec['orm']}"); r.image.colorspace_settings.name = "Non-Color"
            sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(r.outputs[0], sp.inputs[0])
            nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"])
    return o, a

def stage(w, h):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = True
    wo = bpy.data.worlds.new("w"); sc.world = wo; wo.use_nodes = True
    bg = wo.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.32, 0.33, 0.35, 1)
    for d, e in (((-1, -1.5, 1.2), 2.2), ((1.5, -0.5, 0.6), 0.9), ((0.4, 1.5, 1.0), 1.6)):
        l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = 0.2
        ob = bpy.data.objects.new("s", l); sc.collection.objects.link(ob); ob.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    return sc, co

def points(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); p = [e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear(); return p

def shot(o, sc, co, name, az, frac=(0.0, 1.0), margin=1.08):
    """frame the (posed) mesh, or the top part of it given by frac of its height, with nothing cropped"""
    d = Vector((math.sin(az), -math.cos(az), 0.05)).normalized(); q = d.to_track_quat("Z", "Y"); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
    p = points(o); lo = min(v.z for v in p); hi = max(v.z for v in p)
    p = [v for v in p if lo + (hi - lo) * frac[0] <= v.z <= lo + (hi - lo) * frac[1] and (frac[0] < 0.7 or abs(v.x) < 0.22)]
    xs = [v.dot(right) for v in p]; ys = [v.dot(up) for v in p]; w, h = max(xs) - min(xs), max(ys) - min(ys)
    mid = right * ((max(xs) + min(xs)) / 2) + up * ((max(ys) + min(ys)) / 2)
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    co.data.ortho_scale = (max(h, w * ry / rx) if ry >= rx else max(w, h * rx / ry)) * margin
    co.location = mid + d * 6; co.rotation_euler = q.to_euler()
    sc.render.filepath = f"{TMP}/{name}.png"; bpy.ops.render.render(write_still=True)

def play(a, n, clip):
    had = set(bpy.data.actions); objs = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f"{S}/{n}/Animations/A_{n}_{clip}.fbx")
    act = [x for x in bpy.data.actions if x not in had][0]
    for x in set(bpy.data.objects) - objs: bpy.data.objects.remove(x)
    a.animation_data_create(); a.animation_data.action = act
    if act.slots: a.animation_data.action_slot = act.slots[0]
    return int(act.frame_range[0]), int(act.frame_range[1])

def tiles(names):
    os.makedirs(TMP, exist_ok=True)
    for n in names:
        o, a = load(n); sc, co = stage(300, 440)
        shot(o, sc, co, f"{n}_front", 0.0); shot(o, sc, co, f"{n}_side", math.pi / 2); shot(o, sc, co, f"{n}_back", math.pi)
        sc.render.resolution_x, sc.render.resolution_y = 300, 300
        shot(o, sc, co, f"{n}_face", 0.35, (0.855, 1.0), 1.12)
        sc.render.resolution_x, sc.render.resolution_y = 300, 440
        if n in ("MaleCivilian", "PoliceOfficer", "ConstructionWorker", "Doctor", "Nurse", "Businessman"):
            w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w)
            clay = bpy.data.materials.new("clay"); clay.use_nodes = True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1)
            line = bpy.data.materials.new("line"); line.use_nodes = True; line.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.03, 0.05, 1)
            for ob, mat in ((o, clay), (w, line)):
                for i in range(len(ob.data.materials)): ob.data.materials[i] = mat
            mod = w.modifiers.new("wire", "WIREFRAME"); mod.thickness = 0.0021; sc.render.resolution_x, sc.render.resolution_y = 600, 470; mod.use_even_offset = False
            shot(o, sc, co, f"{n}_wire", 0.0)
            o, a = load(n); sc, co = stage(300, 440)
        for clip, az, at in (("Walk", math.pi / 2, "stride"), ("Run", math.pi / 2, "stride"), ("Interact", 0.0, 0.5), ("Jump", 0.6, None)):
            s, e = play(a, n, clip)
            if at is None:   # highest point of the jump
                best = []
                for f in range(s, e + 1, 2):
                    sc.frame_set(f); best.append(((a.matrix_world @ a.pose.bones["pelvis"].head).z, f))
                sc.frame_set(max(best)[1])
            elif at == "stride":   # widest step
                best = []
                for f in range(s, e + 1):
                    sc.frame_set(f); best.append(((a.pose.bones["foot_l"].head - a.pose.bones["foot_r"].head).length, f))
                sc.frame_set(max(best)[1])
            else: sc.frame_set(int(s + (e - s) * at))
            sc.render.resolution_x, sc.render.resolution_y = 300, 300
            shot(o, sc, co, f"{n}_{clip}", az, margin=1.06)
        print("TILES", n, flush=True)

def sheets():
    from PIL import Image, ImageDraw, ImageFont
    def font(s):
        for f in ("DejaVuSans-Bold.ttf", "arialbd.ttf"):
            try: return ImageFont.truetype(f, s)
            except OSError: pass
        return ImageFont.load_default()
    def canvas(title, sub=""):
        im = Image.new("RGB", (1920, 1080), (46, 50, 57)); d = ImageDraw.Draw(im)
        d.text((50, 24), title, font=font(44), fill="white")
        if sub: d.text((52, 82), sub, font=font(22), fill=(190, 194, 200))
        d.text((1870, 1055), "Offline renders (Blender), not engine captures", font=font(16), fill=(150, 154, 160), anchor="rm")
        return im, d
    def put(im, d, name, box, label=""):
        x, y, w, h = box; cell = Image.new("RGB", (w, h), BG)
        t = Image.open(f"{TMP}/{name}.png").convert("RGBA"); t.thumbnail((w, h)); cell.paste(t, ((w - t.width) // 2, (h - t.height) // 2), t)
        im.paste(cell, (x, y))
        if label: d.text((x + w / 2, y + h + 14), label, font=font(17), fill="white", anchor="mm")
    out = os.path.join(K, "Previews")
    save = lambda im, f: im.save(os.path.join(out, f), quality=90)
    im, d = canvas("NPC CHARACTER PACK", "12 rigged characters  |  7 animations each  |  4 LODs")
    for i, n in enumerate(NAMES): put(im, d, f"{n}_front", (40 + (i % 6) * 310, 125 + (i // 6) * 465, 290, 425), n)
    save(im, "G01_Lineup.jpg"); im.save(os.path.join(S, "Previews", "lineup.png"))
    im, d = canvas("Role-specific uniforms and accessories")
    for i, n in enumerate(["PoliceOfficer", "SecurityGuard", "ConstructionWorker", "Mechanic", "DeliveryWorker", "Shopkeeper", "StreetVendor", "Doctor"]):
        put(im, d, f"{n}_front", (60 + (i % 4) * 460, 120 + (i // 4) * 465, 420, 425), n)
    save(im, "G02_Uniforms.jpg")
    im, d = canvas("LOD0 wireframes", "Quad-dominant topology with some triangles")
    for i, n in enumerate(["MaleCivilian", "PoliceOfficer", "ConstructionWorker", "Doctor", "Nurse", "Businessman"]):
        put(im, d, f"{n}_wire", (45 + (i % 3) * 615, 120 + (i // 3) * 465, 600, 425), n)
    save(im, "G03_Wireframes.jpg")
    im, d = canvas("Faces", "Static eyes, closed mouth, no facial rig")
    for i, n in enumerate(NAMES): put(im, d, f"{n}_face", (40 + (i % 6) * 310, 180 + (i // 6) * 390, 290, 320), n)
    save(im, "G04_Faces.jpg")
    im, d = canvas("Front / side / back")
    for r, n in enumerate(["PoliceOfficer", "DeliveryWorker"]):
        for i, v in enumerate(["front", "side", "back"]): put(im, d, f"{n}_{v}", (80 + r * 900 + i * 290, 200, 270, 700))
        d.text((480 + r * 900, 930), n, font=font(22), fill="white", anchor="mm")
    save(im, "G05_Views.jpg")
    for fname, group in (("G06_Animations.jpg", NAMES[:6]), ("G07_Animations.jpg", NAMES[6:])):
        im, d = canvas("Animations: Walk, Run, Interact, Jump")
        for r, clip in enumerate(["Walk", "Run", "Interact", "Jump"]):
            for i, n in enumerate(group): put(im, d, f"{n}_{clip}", (40 + i * 310, 100 + r * 238, 290, 206), f"{n} - {clip}")
        save(im, fname)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "tiles"): tiles(sys.argv[2:] or NAMES)
    if mode in ("all", "sheets"): sheets()
