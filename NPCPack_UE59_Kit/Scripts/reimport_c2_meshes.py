"""UE 5.9: reimport ONLY the seven C2 skeletal meshes (+3 LODs) over the existing assets.
Run on a COPY of the project first. Optional arguments limit the run to some characters:
    py "<path>/reimport_c2_meshes.py" PoliceOfficer Mechanic DeliveryWorker
The project owner reported a successful 7-mesh run in UE 5.9 with the first C2 meshes;
PoliceOfficer, Mechanic and DeliveryWorker changed afterwards and need a new run.
Does not touch skeleton reference pose, animations, materials, textures, Blueprints or maps."""
import os, sys, unreal

NAMES = ["PoliceOfficer", "SecurityGuard", "ConstructionWorker", "Mechanic", "DeliveryWorker", "Shopkeeper", "StreetVendor"]
if sys.argv[1:]:
    unknown = set(sys.argv[1:]) - set(NAMES)
    if unknown:
        raise ValueError(f"not a C2 character: {sorted(unknown)}")
    NAMES = [n for n in NAMES if n in sys.argv[1:]]
SRC = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceAssets")
EAL = unreal.EditorAssetLibrary
SKM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
AT = unreal.AssetToolsHelpers.get_asset_tools()

def reimport(n):
    dest = f"/Game/NPCPack/Characters/{n}"
    mesh = EAL.load_asset(f"{dest}/SK_{n}")
    skel = mesh.get_editor_property("skeleton")
    phys = mesh.get_editor_property("physics_asset")
    slots = {str(m.material_slot_name): m.material_interface for m in mesh.get_editor_property("materials")}

    ui = unreal.FbxImportUI()
    for k, v in (("import_mesh", True), ("import_as_skeletal", True), ("import_materials", False),
                 ("import_textures", False), ("import_animations", False), ("create_physics_asset", False), ("skeleton", skel)):
        ui.set_editor_property(k, v)
    d = ui.skeletal_mesh_import_data
    d.set_editor_property("import_morph_targets", False)
    d.set_editor_property("update_skeleton_reference_pose", False)
    d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)

    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, n, f"SK_{n}.fbx"); t.destination_path = dest; t.destination_name = f"SK_{n}"
    t.automated = True; t.replace_existing = True; t.save = False; t.options = ui
    AT.import_asset_tasks([t])

    mesh = EAL.load_asset(f"{dest}/SK_{n}")
    for i in (1, 2, 3):
        got = SKM.import_lod(mesh, i, os.path.join(SRC, n, f"SK_{n}_LOD{i}.fbx"))
        if got != i:
            raise RuntimeError(f"{n}: LOD{i} import returned {got}")

    mats = list(mesh.get_editor_property("materials"))
    names = [str(m.material_slot_name) for m in mats]
    if sorted(names) != sorted(slots):
        raise RuntimeError(f"{n}: material slots changed, NOT saved: {names}")
    for m in mats:
        m.set_editor_property("material_interface", slots[str(m.material_slot_name)])
    mesh.set_editor_property("materials", mats)
    mesh.set_editor_property("physics_asset", phys)
    EAL.save_loaded_asset(mesh)
    unreal.log(f"[C2] {n}: reimported, {len(mats)} slots kept")

missing = [f"{n}/SK_{n}{s}.fbx" for n in NAMES for s in ("", "_LOD1", "_LOD2", "_LOD3")
           if not os.path.exists(os.path.join(SRC, n, f"SK_{n}{s}.fbx"))]
if missing:
    raise FileNotFoundError(missing)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX false")
for n in NAMES:
    reimport(n)
