# Package verification (performed on the extracted ZIP files, 24 Dec 2026)
All checks below were script-run on freshly extracted copies of the two ZIPs (the only later change was adding this file and one corrected sentence in MARKETPLACE_REQUIREMENTS.md; the final ZIPs were re-checked for integrity and checksums).

| Check | Result |
|---|---|
| ZIP integrity (`unzip -t`), both packages | PASS |
| SHA256SUMS.txt: CGTrader package (692 files) and Unreal kit (457 files) | PASS (all match after extraction) |
| Content validator on the extracted CGTrader package (12 characters): 60-bone skeleton parity, weights sum to 1, <=4 influences, no n-gons / non-manifold / loose geometry, one UV layer, no degenerate UV faces, binary FBX >= 7100, reset transforms, feet on ground plane, only mesh+armature in FBX, allowed name characters, unique material names, 3 LODs weighted, 7 animations with loop checks, texture size/format/naming incl. `_Normal_OpenGL`, relative paths in .blend, no missing images | PASS 12/12 |
| Unreal kit: every file in SourceAssets/manifest.json exists (12 characters x [1 mesh + 3 LODs + 7 animations], 294 textures); no unreferenced textures; normal maps labelled OpenGL | PASS |
| Import script v3 run against a stub `unreal` module that returns realistic values (449 steps) | PASS 0 failures - **this exercises script logic only, not the Unreal API** |
| Same stub with an injected LOD-import failure | 47 failures reported with traceback (error reporting works) |
| Same script with files removed from SourceAssets | pre-flight stops with a "source files missing" report |
| Script sets Interchange FBX off, explicit looping/playing/rate in SingleAnimationPlayData, flip_green_channel for OpenGL normals | PASS (static check of the source) |
| `make_fab_zip.py`: refuses an empty pack, Python inside Content, and a second Content folder; packages a valid project with the plugin list emptied and no scripts/SourceAssets | PASS (synthetic project) |
| Config contains Lumen/VSM/Nanite-off settings and the Interchange switch | PASS |
| 7 gallery JPEGs are >= 1920x1080 and < 3 MB | PASS |
| Python syntax of all 18 scripts | PASS |
| Every file path mentioned in the documents exists in its package; no stale claims; no .blend1/.pyc files; no ORM textures in the CGTrader package | PASS (a document pointing at a file of the other package was found and corrected) |

## Not covered
Anything inside Unreal Engine 5.9 (never run); marketplace acceptance; byte-identity of 519 of 527 third-party source files with MakeHuman's official pack (see LICENSE_MANIFEST.md); AI-disclosure wording.
