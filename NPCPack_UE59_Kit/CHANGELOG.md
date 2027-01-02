# Changes since ae4752c
| Files | Reason |
|---|---|
| `Content/NPCPack/Maps/*.umap`, `Scripts/import_npc_pack.py` | C1: actors and labels were saved tipped 90 degrees |
| `SourceAssets/<7 characters>/SK_*.fbx` (28) | C2: fitted headwear, props, backpack, aprons; then clipping fixes (Police shoulder boards and radio, Mechanic pouches, Delivery grab handle and strap) |
| `SourceAssets/manifest.json` | new triangle counts |
| `Scripts/reimport_c2_meshes.py` | new: reimport only the C2 meshes |
| `Previews/*`, `SourceAssets/Previews/lineup.png` | re-rendered from current meshes, nothing cropped. The poster inside `Content/` is unchanged |
| `Tools/validate_pack.py`, `png_size.py`, `render_previews.py`, `make_source_zip.py`, `make_checksums.py` | new tools |
| `Tools/make_fab_zip.py` | refuses old meshes; removes access token from packaged config |
| `.gitattributes`, `SHA256SUMS.txt` | stable bytes and current checksums |
| `README.md`, `Documentation/*` | replace out-of-date statements |

Not changed: textures, materials, skeletons, animations, Blueprints, and all bodies and garments.
