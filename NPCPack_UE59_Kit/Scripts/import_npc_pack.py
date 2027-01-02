"""
NPC Character Pack - Unreal Engine 5.9 import pipeline (v3.1)
v3.1 fixes found by the first real run in UE 5.9.0: master materials failed to compile (texture parameters had no matching default texture), LOD import duplicated
material slots (slot imported names were not preserved), demo levels failed (light component lookup), FBX normals now imported instead of recomputed.
STATUS: NOT run inside Unreal Engine (none was available when it was written). v3 corrects several API assumptions found by checking Epic's documentation
(see Documentation/UE_API_VERIFICATION.md for which calls are documented and which are not). Control flow was exercised only against a stub of the `unreal` module.

Run (editor open, project NPCPack.uproject):  Tools > Execute Python Script > Scripts/import_npc_pack.py
Headless:  UnrealEditor-Cmd.exe NPCPack.uproject -ExecutePythonScript="<full path>/Scripts/import_npc_pack.py" -unattended -nosplash
Outputs: Content/NPCPack/{Textures,Materials,Characters/<Name>/{mesh,skeleton,physics asset,Animations,Blueprint},Previews,Maps}
Report : <Project>/Saved/NPCPack_ImportReport.json  (every step: ok / error + traceback).  Safe to re-run (assets are replaced).
"""
import unreal, json, os, sys, traceback, time

ROOT = "/Game/NPCPack"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "SourceAssets"))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
REPORT = []; T0 = time.time()
def sub(cls_name):
    c = getattr(unreal, cls_name, None); return unreal.get_editor_subsystem(c) if c else None
ACTOR_SS, LEVEL_SS, SKM_SS = sub("EditorActorSubsystem"), sub("LevelEditorSubsystem"), sub("SkeletalMeshEditorSubsystem")
def play_data(anim): return unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_position=0.0, saved_play_rate=1.0)   # defaults are False/False/0.0

def log(ok, step, detail=""):
    REPORT.append({"ok": bool(ok), "step": step, "detail": str(detail)[:2000]})
    (unreal.log if ok else unreal.log_error)(f"[NPCPack] {'OK' if ok else 'FAILED'}: {step} {detail if not ok else ''}")

def guarded(step, fn, *a, **k):
    """run fn, record success/failure, never raise"""
    try:
        r = fn(*a, **k); log(True, step); return r
    except Exception:
        log(False, step, traceback.format_exc()); return None

def save_report():
    path = os.path.join(unreal.Paths.project_saved_dir(), "NPCPack_ImportReport.json"); os.makedirs(os.path.dirname(path), exist_ok=True)
    bad = [r for r in REPORT if not r["ok"]]
    json.dump({"engine": str(unreal.SystemLibrary.get_engine_version()), "seconds": round(time.time()-T0, 1), "ok": len(REPORT)-len(bad), "failed": len(bad), "steps": REPORT}, open(path, "w"), indent=1)
    unreal.log(f"[NPCPack] finished: {len(REPORT)-len(bad)} ok, {len(bad)} failed -> {path}")
    return len(bad)

# ---------------------------------------------------------------- pre-flight
def disable_interchange_fbx():
    """UE >= 5.5 imports FBX through Interchange, which ignores the legacy FbxImportUI options used below (Epic forum/staff advice: switch it off)."""
    w = sub("UnrealEditorSubsystem").get_editor_world(); unreal.SystemLibrary.execute_console_command(w, "Interchange.FeatureFlags.Import.FBX false")

def preflight():
    mp = os.path.join(SRC, "manifest.json")
    if not os.path.exists(mp): raise FileNotFoundError("SourceAssets/manifest.json missing - run from the unzipped kit")
    man = json.load(open(mp)); missing = []
    for n, c in man.items():
        for f in [c["mesh"]]+c["lods"]+[f"{n}/Animations/{a}" for a in c["animations"]]:
            if not os.path.exists(os.path.join(SRC, f)): missing.append(f)
        for m in c["materials"].values():
            for k in ("base", "normal", "orm"):
                if m.get(k) and not os.path.exists(os.path.join(SRC, "Textures", m[k])): missing.append("Textures/"+m[k])
    if missing: raise FileNotFoundError(f"{len(missing)} source files missing, e.g. {missing[:5]}")
    ver = str(unreal.SystemLibrary.get_engine_version())
    if not ver.startswith("5."): raise RuntimeError("unexpected engine version " + ver)
    return man

# ---------------------------------------------------------------- helpers
def import_task(filename, dest, name, options=None):
    t = unreal.AssetImportTask(); t.automated = True; t.save = True; t.replace_existing = True
    t.filename = filename; t.destination_path = dest; t.destination_name = name
    if options is not None: t.options = options
    AT.import_asset_tasks([t]); return t

def must_exist(path, what):
    if not EAL.does_asset_exist(path): raise RuntimeError(f"{what} was not created ({path})")
    return EAL.load_asset(path)

def import_textures(man):
    done = set()
    for n, c in man.items():
        for mname, m in c["materials"].items():
            for key in ("base", "normal", "orm"):
                f = m.get(key)
                if not f or f in done: continue
                done.add(f); name = os.path.splitext(f)[0]
                def one():
                    import_task(os.path.join(SRC, "Textures", f), ROOT+"/Textures", name); tex = must_exist(f"{ROOT}/Textures/{name}", "texture")
                    if key == "normal":
                        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); tex.set_editor_property("srgb", False)
                        tex.set_editor_property("flip_green_channel", True)          # files are OpenGL (Y+) normal maps, Unreal expects DirectX (Y-)
                    elif key == "orm":
                        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); tex.set_editor_property("srgb", False)
                    if m.get("size", 2048) <= 1024 or m.get("kind") in ("eye", "fine", "hair", "palette"):
                        try: tex.set_editor_property("max_texture_size", 1024)
                        except Exception: pass
                    EAL.save_loaded_asset(tex)
                guarded("texture " + f, one)
    return len(done)

def default_textures(man):
    """a texture of each kind (colour / normal / ORM) so the master's parameter nodes have a default whose compression matches their sampler type"""
    m = next(iter(next(iter(man.values()))["materials"].values())); out = {}
    for k in ("base", "normal", "orm"):
        t = EAL.load_asset(f"{ROOT}/Textures/{os.path.splitext(m[k])[0]}")
        if t is None: raise RuntimeError(f"default texture for {k} missing")
        out[k] = t
    return out

def master(name, masked, defaults=None):
    path = f"{ROOT}/Materials/{name}"
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    m = AT.create_asset(name, ROOT+"/Materials", unreal.Material, unreal.MaterialFactoryNew())
    def node(cls, x, y): return MEL.create_material_expression(m, cls, x, y)
    def tex(p, y, st, dkey):
        n = node(unreal.MaterialExpressionTextureSampleParameter2D, -800, y); n.set_editor_property("parameter_name", p); n.set_editor_property("sampler_type", st)
        if defaults and defaults.get(dkey) is not None: n.set_editor_property("texture", defaults[dkey])      # without this Unreal compares the sampler type with its engine DefaultTexture and fails to compile
        return n
    def mask(src, ch, y):
        c = node(unreal.MaterialExpressionComponentMask, -450, y)
        for k in "rgba": c.set_editor_property(k, k == ch)
        MEL.connect_material_expressions(src, "", c, ""); return c
    base = tex("BaseColorTex", -300, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "base")
    nrm = tex("NormalTex", 0, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, "normal")
    orm = tex("ORMTex", 300, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, "orm")
    MEL.connect_material_property(base, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nrm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    MEL.connect_material_property(mask(orm, "r", 300), "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(mask(orm, "g", 420), "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(mask(orm, "b", 540), "", unreal.MaterialProperty.MP_METALLIC)
    if masked:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True)
        MEL.connect_material_property(base, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); return m

def instance(mname, spec, opaque, masked):
    name = "MI_" + mname[2:]; path = f"{ROOT}/Materials/{name}"
    mi = EAL.load_asset(path) if EAL.does_asset_exist(path) else AT.create_asset(name, ROOT+"/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", masked if spec["alpha"] else opaque)
    for p, k in (("BaseColorTex", "base"), ("NormalTex", "normal"), ("ORMTex", "orm")):
        t = must_exist(f"{ROOT}/Textures/{os.path.splitext(spec[k])[0]}", "texture " + spec[k]); MEL.set_material_instance_texture_parameter_value(mi, p, t)
    EAL.save_loaded_asset(mi); return mi

def import_character(n, c, opaque, masked):
    dest = f"{ROOT}/Characters/{n}"
    ui = unreal.FbxImportUI(); ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_materials", False); ui.set_editor_property("import_textures", False); ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", True)
    ui.skeletal_mesh_import_data.set_editor_property("import_morph_targets", False); ui.skeletal_mesh_import_data.set_editor_property("update_skeleton_reference_pose", False)
    ui.skeletal_mesh_import_data.set_editor_property("import_mesh_lo_ds", False)
    try: ui.skeletal_mesh_import_data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)     # the FBX has no smoothing groups; use the exported normals
    except Exception as e: unreal.log_warning(f"[NPCPack] could not set normal_import_method: {e}")
    import_task(os.path.join(SRC, c["mesh"]), dest, f"SK_{n}", ui); mesh = must_exist(f"{dest}/SK_{n}", "skeletal mesh"); skel = mesh.get_editor_property("skeleton")
    if skel is None: raise RuntimeError("no skeleton on imported mesh")
    if mesh.get_editor_property("physics_asset") is None:                           # legacy import should create it; create it explicitly otherwise
        guarded(f"{n}: physics asset", lambda: (SKM_SS.create_physics_asset(mesh) if SKM_SS and hasattr(SKM_SS, "create_physics_asset") else unreal.EditorSkeletalMeshLibrary.create_physics_asset(mesh)))
    def lod(i, f):
        imp = SKM_SS.import_lod if SKM_SS and hasattr(SKM_SS, "import_lod") else unreal.EditorSkeletalMeshLibrary.import_lod        # the Library version is deprecated
        idx = imp(mesh, i, os.path.join(SRC, f))
        if idx != i: raise RuntimeError(f"import_lod returned {idx}, expected {i}")
    for i, f in enumerate(c["lods"], start=1): guarded(f"{n}: LOD{i}", lod, i, f)          # LODs BEFORE materials: first run showed LOD import appends duplicate slots otherwise
    def assign_materials():
        mats = list(mesh.get_editor_property("materials")); want = set(c["materials"])
        for slot in mats:                                                          # edit each slot IN PLACE so imported slot names and UV data are preserved
            sn = str(slot.material_slot_name); spec = c["materials"].get(sn)
            if not spec: raise RuntimeError(f"slot {sn} has no spec in the manifest")
            slot.set_editor_property("material_interface", instance(sn, spec, opaque, masked))
        mesh.set_editor_property("materials", mats)
        if len(mats) != len(want): raise RuntimeError(f"materials assigned, but the mesh has {len(mats)} slots for {len(want)} materials (duplicate slots): {[str(m.material_slot_name) for m in mats]}")
    guarded(f"{n}: assign materials", assign_materials); EAL.save_loaded_asset(mesh)
    for a in c["animations"]:
        def anim(a=a):
            aui = unreal.FbxImportUI(); aui.set_editor_property("import_mesh", False); aui.set_editor_property("import_as_skeletal", True); aui.set_editor_property("import_animations", True)
            aui.set_editor_property("skeleton", skel); aui.set_editor_property("original_import_type", unreal.FBXImportType.FBXIT_ANIMATION)
            aui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
            nm = os.path.splitext(a)[0]; import_task(os.path.join(SRC, n, "Animations", a), dest+"/Animations", nm, aui)
            seq = must_exist(f"{dest}/Animations/{nm}", "animation")
            try: seq.set_editor_property("enable_root_motion", False)                  # clips are in place
            except Exception: pass
            EAL.save_loaded_asset(seq)
        guarded(f"{n}: animation {a}", anim)
    def bp():
        bpn = f"BP_NPC_{n}"; fac = unreal.BlueprintFactory(); fac.set_editor_property("parent_class", unreal.Character)
        if EAL.does_asset_exist(f"{dest}/{bpn}"): EAL.delete_asset(f"{dest}/{bpn}")
        b = AT.create_asset(bpn, dest, unreal.Blueprint, fac); cdo = unreal.get_default_object(b.generated_class()); comp = cdo.get_editor_property("mesh")
        comp.set_editor_property("skeletal_mesh_asset", mesh)
        comp.set_editor_property("relative_location", unreal.Vector(0, 0, -90)); comp.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))   # Blender -Y forward -> UE +X
        idle = EAL.load_asset(f"{dest}/Animations/A_{n}_Idle")
        if idle:
            comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            comp.set_editor_property("animation_data", play_data(idle))
        EAL.save_loaded_asset(b)
    guarded(f"{n}: Blueprint BP_NPC_{n}", bp)

# ---------------------------------------------------------------- demo maps
def spawn(cls, loc, rot=unreal.Rotator(0, 0, 0)):
    return ACTOR_SS.spawn_actor_from_class(cls, loc, rot) if ACTOR_SS else unreal.EditorLevelLibrary.spawn_actor_from_class(cls, loc, rot)          # Library version deprecated
def new_level(path):
    if LEVEL_SS: LEVEL_SS.new_level(path)
    else: unreal.EditorLevelLibrary.new_level(path)
def save_level():
    if LEVEL_SS: LEVEL_SS.save_current_level()
    else: unreal.EditorLoadingAndSavingUtils.save_current_level()
def light_comp(a):
    for g in (lambda: a.get_editor_property("light_component"), lambda: a.get_component_by_class(unreal.LightComponent), lambda: a.root_component):
        try:
            c = g()
            if c is not None: return c
        except Exception: pass
    return None
def make_movable(a):
    c = light_comp(a)
    if c is None: raise RuntimeError(f"no light component on {a.get_name()}")
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)                  # movable lights: no baking needed
def basic_stage(width):
    sun = spawn(unreal.DirectionalLight, unreal.Vector(0, 0, 600), unreal.Rotator(-48, -35, 0)); sky = spawn(unreal.SkyLight, unreal.Vector(0, 0, 500))
    guarded("light mobility", lambda: [make_movable(a) for a in (sun, sky)])
    guarded("sky atmosphere", lambda: spawn(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)))
    def floor():
        fl = spawn(unreal.StaticMeshActor, unreal.Vector(0, 0, 0)); fl.set_actor_label("Floor")
        fl.static_mesh_component.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Plane")); fl.set_actor_scale3d(unreal.Vector(width/100, 12, 1))
    guarded("floor", floor); guarded("player start", lambda: spawn(unreal.PlayerStart, unreal.Vector(0, 900, 120), unreal.Rotator(pitch=0, yaw=-90, roll=0)))
def label(text, loc):
    t = spawn(unreal.TextRenderActor, loc, unreal.Rotator(pitch=0, yaw=90, roll=0)); t.text_render.set_text(text); t.text_render.set_editor_property("world_size", 14.0)
def play(actor, anim):
    comp = actor.get_component_by_class(unreal.SkeletalMeshComponent)
    comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    comp.set_editor_property("animation_data", play_data(anim)); comp.override_animation_data(anim, True, True, 0.0, 1.0)   # (anim, looping, playing, position, rate)

def showcase(done):
    new_level(ROOT+"/Maps/L_Showcase"); basic_stage(len(done)*130+400)
    for i, n in enumerate(done):
        x = (i-(len(done)-1)/2)*130; cls = EAL.load_blueprint_class(f"{ROOT}/Characters/{n}/BP_NPC_{n}")
        if cls: spawn(cls, unreal.Vector(x, 0, 92), unreal.Rotator(pitch=0, yaw=90, roll=0)); guarded(f"label {n}", label, n, unreal.Vector(x, 60, 4))
    if EAL.does_asset_exist(ROOT+"/Previews/lineup"):                           # preview poster
        spawn_poster(unreal.Vector(0, -420, 220), 1000)
    save_level()
def spawn_poster(loc, width):
    mat = AT.create_asset("M_PreviewPoster", ROOT+"/Materials", unreal.Material, unreal.MaterialFactoryNew()); t = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -300, 0)
    t.set_editor_property("texture", EAL.load_asset(ROOT+"/Previews/lineup")); mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    MEL.connect_material_property(t, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR); MEL.recompile_material(mat); EAL.save_loaded_asset(mat)
    p = spawn(unreal.StaticMeshActor, loc, unreal.Rotator(90, 0, 0)); p.static_mesh_component.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Plane"))
    p.static_mesh_component.set_material(0, mat); p.set_actor_scale3d(unreal.Vector(width/100, width/100*820/2400, 1))
def gallery(man, who="PoliceOfficer"):
    new_level(ROOT+"/Maps/L_AnimationGallery"); clips = ["Idle", "Walk", "Run", "TurnLeft90", "TurnRight90", "Interact", "Jump"]; basic_stage(len(clips)*150+400)
    cls = EAL.load_blueprint_class(f"{ROOT}/Characters/{who}/BP_NPC_{who}")
    for i, c in enumerate(clips):
        x = (i-(len(clips)-1)/2)*150; a = spawn(cls, unreal.Vector(x, 0, 92), unreal.Rotator(pitch=0, yaw=90, roll=0)); anim = EAL.load_asset(f"{ROOT}/Characters/{who}/Animations/A_{who}_{c}")
        if anim: play(a, anim)
        label(c, unreal.Vector(x, 80, 4))
    save_level()

def verify(man, done):
    """re-open what was created and check it against the manifest; every mismatch is logged as a failure"""
    for n in done:
        c = man[n]; d = f"{ROOT}/Characters/{n}"; mesh = EAL.load_asset(f"{d}/SK_{n}")
        if mesh is None: log(False, f"verify {n}: mesh missing"); continue
        slots = [str(s.material_slot_name) for s in mesh.get_editor_property("materials")]
        if sorted(slots) != sorted(c["materials"]): log(False, f"verify {n}: material slots {slots} != manifest {sorted(c['materials'])}")
        for s in mesh.get_editor_property("materials"):
            if s.material_interface is None: log(False, f"verify {n}: slot {s.material_slot_name} has no material")
        if SKM_SS and SKM_SS.get_lod_count(mesh) != 4: log(False, f"verify {n}: expected 4 LODs, found {SKM_SS.get_lod_count(mesh)}")
        have = [a for a in c["animations"] if EAL.does_asset_exist(f"{d}/Animations/{os.path.splitext(a)[0]}")]
        if len(have) != len(c["animations"]): log(False, f"verify {n}: {len(have)}/{len(c['animations'])} animations present")
        if not EAL.does_asset_exist(f"{d}/BP_NPC_{n}"): log(False, f"verify {n}: Blueprint missing")
    log(True, f"verified {len(done)} characters (see failures above, if any)")

# ---------------------------------------------------------------- main
def main():
    guarded("disable Interchange FBX importer (legacy importer honours the options below)", disable_interchange_fbx)
    man = guarded("pre-flight (manifest, files, engine version)", preflight)
    if not man: return save_report()
    for sub in ("Textures", "Materials", "Characters", "Previews", "Maps"): EAL.make_directory(f"{ROOT}/{sub}")
    guarded("import textures", import_textures, man)
    pv = os.path.join(SRC, "Previews", "lineup.png")
    if os.path.exists(pv): guarded("import preview poster", lambda: import_task(pv, ROOT+"/Previews", "lineup"))
    defs = guarded("default textures for master materials", default_textures, man)
    opaque = guarded("master material M_NPC_Opaque", master, "M_NPC_Opaque", False, defs); masked = guarded("master material M_NPC_Masked", master, "M_NPC_Masked", True, defs)
    done = []
    if opaque and masked:
        for n, c in man.items():
            if guarded(f"import character {n}", import_character, n, c, opaque, masked) is None and not any(not r["ok"] and r["step"].startswith(f"import character {n}") for r in REPORT): done.append(n)
    guarded("demo level L_Showcase", showcase, done)
    if done: guarded("demo level L_AnimationGallery", gallery, man, done[0] if "PoliceOfficer" not in done else "PoliceOfficer")
    guarded("post-import verification", verify, man, done)
    guarded("save all", lambda: EAL.save_directory(ROOT, only_if_is_dirty=False, recursive=True))
    return save_report()
main()
