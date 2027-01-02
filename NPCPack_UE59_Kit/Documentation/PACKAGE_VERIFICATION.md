# Package verification (2 January 2027)
| Package | State |
|---|---|
| Source package (`Tools/make_source_zip.py`): FBX, BaseColor, Normal_OpenGL, Roughness, Metallic, AO, previews, documents | Built and checked offline |
| Fab Unreal project (`Tools/make_fab_zip.py`) | NOT BUILT: needs the reimported meshes from the owner's PC. The script stops if any of the seven meshes is still the old version, and removes the Android access-token section from the packaged config |

Checksums: `SHA256SUMS.txt` lists exact bytes; `.gitattributes` stops Git from changing line endings. After any reimport run `python Tools/make_checksums.py`.
