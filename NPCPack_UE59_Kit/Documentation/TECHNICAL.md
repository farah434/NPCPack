# Technical specification
**Characters:** 12 - Male Civilian, Female Civilian, Police Officer (male), Security Guard (female), Construction Worker, Mechanic, Shopkeeper (female), Delivery Worker, Doctor (female), Nurse (female), Businessman, Street Vendor.

## Geometry
- One skinned mesh per character (several material slots) + armature. Quad-dominant (83-95% of faces are quads, the rest triangles); no n-gons, no non-manifold edges, no loose geometry; one UV layer `UVMap`; accessory UVs are real unwrapped islands fitted into a palette atlas (no zero-area UV faces). Closed mouth (no teeth/tongue).
- LOD0 triangle-equivalents 22,058-31,461 (average 27,203). LOD1/2/3 are separate FBX files (about 50/25/10%; head and hands protected in LOD1), re-quadified.
- 150-793 vertices per mesh have more than five edges. (CGTrader's current Geometry requirements do not contain a rule on this; they ask for no n-gons, no non-manifold geometry, no visible backfaces, smoothing and quads kept where possible.)
| Character | Height (m) | LOD0 tris | LOD1 | LOD2 | LOD3 | Quad share | Materials | Match speed Walk/Run (cm/s) |
|---|---|---|---|---|---|---|---|---|
| Businessman | 1.997 | 29,732 | 14,866 | 7,432 | 2,972 | 86% | 8 | 202 / 499 |
| ConstructionWorker | 1.762 | 27,195 | 13,596 | 6,798 | 2,719 | 86% | 9 | 177 / 437 |
| DeliveryWorker | 1.699 | 26,599 | 13,298 | 6,649 | 2,658 | 91% | 9 | 170 / 421 |
| Doctor | 1.612 | 28,370 | 14,185 | 7,091 | 2,836 | 92% | 9 | 156 / 385 |
| FemaleCivilian | 1.681 | 27,513 | 13,755 | 6,878 | 2,751 | 95% | 7 | 162 / 401 |
| MaleCivilian | 1.763 | 25,196 | 12,597 | 6,299 | 2,518 | 92% | 7 | 177 / 440 |
| Mechanic | 1.614 | 25,424 | 12,712 | 6,356 | 2,542 | 90% | 8 | 159 / 395 |
| Nurse | 1.452 | 28,328 | 14,164 | 7,082 | 2,832 | 95% | 8 | 140 / 345 |
| PoliceOfficer | 1.855 | 31,461 | 15,729 | 7,864 | 3,145 | 83% | 8 | 186 / 459 |
| SecurityGuard | 1.62 | 27,961 | 13,980 | 6,989 | 2,796 | 94% | 8 | 156 / 386 |
| Shopkeeper | 1.503 | 26,608 | 13,304 | 6,652 | 2,659 | 94% | 9 | 146 / 361 |
| StreetVendor | 1.635 | 22,058 | 11,029 | 5,513 | 2,205 | 90% | 8 | 161 / 396 |

## Skeleton
60 bones, identical on all characters: 53 deform bones (pelvis, 3 spine, neck, head, clavicles, arms, 5-finger hands, legs, feet, toes) + 7 Epic-style IK helper bones (`ik_foot_root`, `ik_foot_l/r`, `ik_hand_root`, `ik_hand_gun`, `ik_hand_l/r`) with explicit keys that copy the FK end bones. Not the Epic (Manny/Quinn) skeleton. At most 4 skin influences per vertex; crotch and shoulder weights smoothed. **No facial bones** (no jaw, eye or eyelid bones) and no shape keys.
The Blender files also hold animator IK controls (`ctrl_foot_*`, `ctrl_hand_*`, knee/elbow poles, IK constraints off by default); not exported to FBX. In a scripted test each control moved its end bone to within 0.1 mm of a 12-20 cm target offset.

## Animations (30 fps, in place, no root motion)
Idle (90f loop), Walk (32f loop), Run (20f loop), TurnLeft90, TurnRight90 (30f), Interact (75f), Jump (36f); one FBX per clip per character. Looping clips omit the duplicate end frame; feet are grounded against the shoe geometry; every clip is keyed on every frame.

## Textures (501 PNG files)
Per material `<Material>_<Type>.png`: BaseColor (sRGB, RGBA where alpha-masked), **Normal_OpenGL** (labelled because CGTrader assumes DirectX when a normal map is unlabelled; Blender/MakeHuman maps are OpenGL), Roughness / Metallic / AO (8-bit grayscale; AO only where the source garment had one), and `_ORM` (R=AO, G=Roughness, B=Metallic) in the Unreal kit only. Square powers of two: skin/garments up to 2048, hair/shoes 1024, eyes/brows/lashes 512, one 128 px palette atlas per character for flat-colour accessories.
Roughness is derived procedurally (albedo detail + class base value), not measured; metallic is constant per material; the fabric weave is a subtle procedural normal.

## Scale/axes
1 unit = 1 m, feet on the ground plane (Root bone at the origin), transforms reset. Characters face -Y in Blender; the Unreal Blueprints rotate the mesh -90 degrees in the capsule.
