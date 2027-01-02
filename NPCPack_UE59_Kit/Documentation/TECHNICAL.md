# Technical specification
**Characters:** 12 - Male Civilian, Female Civilian, Police Officer (male), Security Guard (female), Construction Worker, Mechanic, Shopkeeper (female), Delivery Worker, Doctor (female), Nurse (female), Businessman, Street Vendor.

## Geometry
- One skinned mesh per character (several material slots) + armature. Quad-dominant (82-95% of faces are quads); no n-gons; one UV layer `UVMap`. Body and garment meshes have no loose geometry at LOD0.
- Headwear, badges, radios, pouches, backpack and aprons on seven characters are fitted geometry using flat colours. Their UVs are overlapping box projections inside a colour cell (fine for skeletal meshes, not for baking or lightmaps). SecurityGuard has 2 collapsed-UV faces.
- LOD0 triangles 24,980-33,715 (average 28,690). LOD1/2/3 are separate FBX files. LOD1-3 of several characters have up to 7 bone influences and some loose vertices (engines reduce or drop these on import).
- 150-793 vertices per mesh have more than five edges. (CGTrader's current Geometry requirements do not contain a rule on this; they ask for no n-gons, no non-manifold geometry, no visible backfaces, smoothing and quads kept where possible.)
| Character | Height (m, incl. headwear) | LOD0 tris | LOD1 | LOD2 | LOD3 | Quad share | Materials | Walk/Run (cm/s) |
|---|---|---|---|---|---|---|---|---|
| Businessman | 1.997 | 29,732 | 14,866 | 7,432 | 2,972 | 86% | 8 | 202 / 499 |
| ConstructionWorker | 1.76 | 29,461 | 15,026 | 7,384 | 3,187 | 87% | 9 | 177 / 437 |
| DeliveryWorker | 1.715 | 29,293 | 14,370 | 7,236 | 3,017 | 91% | 9 | 170 / 421 |
| Doctor | 1.61 | 28,370 | 14,185 | 7,091 | 2,830 | 92% | 9 | 156 / 385 |
| FemaleCivilian | 1.693 | 27,513 | 13,755 | 6,878 | 2,751 | 95% | 7 | 162 / 401 |
| MaleCivilian | 1.779 | 25,196 | 12,597 | 6,299 | 2,518 | 92% | 7 | 177 / 440 |
| Mechanic | 1.631 | 27,698 | 14,176 | 6,645 | 2,784 | 90% | 8 | 159 / 395 |
| Nurse | 1.461 | 28,328 | 14,164 | 7,082 | 2,830 | 95% | 8 | 140 / 345 |
| PoliceOfficer | 1.867 | 33,715 | 17,587 | 8,807 | 3,915 | 82% | 8 | 186 / 459 |
| SecurityGuard | 1.619 | 30,487 | 15,554 | 7,656 | 3,489 | 93% | 8 | 156 / 386 |
| Shopkeeper | 1.5 | 29,505 | 14,915 | 7,270 | 3,017 | 95% | 9 | 146 / 361 |
| StreetVendor | 1.651 | 24,980 | 12,665 | 6,152 | 2,567 | 91% | 8 | 161 / 396 |

## Skeleton
60 bones, identical on all characters: 53 deform bones (pelvis, 3 spine, neck, head, clavicles, arms, 5-finger hands, legs, feet, toes) + 7 Epic-style IK helper bones (`ik_foot_root`, `ik_foot_l/r`, `ik_hand_root`, `ik_hand_gun`, `ik_hand_l/r`) with explicit keys that copy the FK end bones. Not the Epic (Manny/Quinn) skeleton. At most 4 skin influences per vertex at LOD0; crotch and shoulder weights smoothed. **No facial bones** (no jaw, eye or eyelid bones) and no shape keys.
The Blender files also hold animator IK controls (`ctrl_foot_*`, `ctrl_hand_*`, knee/elbow poles, IK constraints off by default); not exported to FBX. In a scripted test each control moved its end bone to within 0.1 mm of a 12-20 cm target offset.

## Animations (30 fps, in place, no root motion)
Idle (90f loop), Walk (32f loop), Run (20f loop), TurnLeft90, TurnRight90 (30f), Interact (75f), Jump (36f); one FBX per clip per character. Looping clips omit the duplicate end frame; feet are grounded against the shoe geometry; every clip is keyed on every frame.

## Textures (294 PNG files)
Per material `<Material>_<Type>.png`: BaseColor (sRGB, alpha where masked), **Normal_OpenGL** and `_ORM` (R=AO, G=Roughness, B=Metallic). `Tools/make_source_zip.py` splits ORM into separate Roughness, Metallic and AO maps for the source package. Square powers of two: skin/garments up to 2048, hair/shoes 1024, eyes/brows/lashes 512, one 128 px palette atlas per character for flat-colour accessories.
Roughness is derived procedurally (albedo detail + class base value), not measured; metallic is constant per material; the fabric weave is a subtle procedural normal.

## Scale/axes
1 unit = 1 m, feet near the ground plane (Root bone at the origin; lowest vertex up to 1.7 cm below zero on a few characters). Characters face -Y in Blender; the Unreal Blueprints rotate the mesh -90 degrees in the capsule.

The repository contains FBX and PNG sources only; no .blend files.
