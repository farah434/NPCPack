# NPC Character Pack - Unreal Engine 5.9 project kit
**An import kit, not a finished Fab upload, and never tested in Unreal Engine.** Content/NPCPack is empty until you run the script. Read Documentation/UNRESOLVED_BLOCKERS.md and UE_API_VERIFICATION.md first.
## Install (8 GB RAM / Intel UHD)
1. Unzip to a short path (e.g. C:\NPCPack); keep 20 GB free; set the Windows page file to 16 GB+; close other heavy programs.
2. Open NPCPack.uproject in UE 5.9 (first open compiles shaders slowly). Config/DefaultEngine.ini disables Lumen, virtual shadow maps, Nanite, ray tracing, virtual textures and the Interchange FBX importer (UE >= 5.5 uses Interchange by default, which ignores the import options this kit uses).
3. Tools > Execute Python Script > Scripts/import_npc_pack.py. Wait for "[NPCPack] finished" and open Saved/NPCPack_ImportReport.json: each step is OK or has a traceback.
4. Open /Game/NPCPack/Maps/L_Showcase or L_AnimationGallery; Play.
## If steps fail
Send me the JSON. Likely causes are property/enum names that differ in 5.9. Manual fallback: import SK_<Name>.fbx, import the A_<Name>_*.fbx animations onto its skeleton, make material instances of M_NPC_Opaque/M_NPC_Masked with _BaseColor, _Normal_OpenGL (enable Flip Green Channel, Normal compression) and _ORM (Masks compression, sRGB off) textures.
## Before Fab
Fix redirectors, delete unused assets, check the overview map and lighting, test a packaged build, then run `python Tools/make_fab_zip.py <ProjectFolder> out.zip` (outside Unreal). Read MARKETPLACE_REQUIREMENTS.md.
