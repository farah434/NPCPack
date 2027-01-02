# NPC Character Pack - Unreal Engine 5.9
12 rigged NPC characters, 7 animations each, 4 LODs.

**Status (2 January 2027): not yet marketplace-ready.** See `Documentation/UNRESOLVED_BLOCKERS.md` and `Documentation/OWNER_STEPS.md`.

| Folder | Contents |
|---|---|
| `Content/NPCPack` | Imported Unreal assets (seven skeletal meshes still need the C2 reimport) |
| `SourceAssets` | FBX and PNG sources, `manifest.json` |
| `Scripts` | `import_npc_pack.py` (full first-time import; it recreates assets), `reimport_c2_meshes.py` (seven meshes only) |
| `Tools` | validation, preview rendering, packaging, checksums |
| `Previews` | listing images (Blender renders) |
| `Documentation` | specification, QA, listings, licences |

Checks: `python Tools/validate_pack.py` (needs `bpy` 5.0 on Python 3.11).
