# Final QA report
Environment: Blender 5.0.1 (bpy module, Linux, CPU). **No Unreal Engine was available: nothing in this report was tested in Unreal Engine 5.9.**

## A. What changed in this round (all earlier completed work kept)
1. Licensing evidence rebuilt around first-party sources (section B). 2. Topology: triangles joined into quads (vertices/weights untouched) - see C. 3. Doctor coat: weights reworked - see D. 4. Facial features reviewed - see E. 5. Unreal kit corrected against Epic documentation - see F. 6. UV and naming defects found by re-reading CGTrader's requirements fixed (accessory UVs were collapsed to points; normal maps were unlabelled). 7. Two characters (Police, Businessman) stood 3 cm below the ground plane: fixed.

## B. Licensing evidence
- MakeHuman's own asset-pack page (static.makehumancommunity.org ... makehuman_system_assets.html, retrieved 24 Dec 2026) lists every asset of the official `makehuman_system_assets_cc0` pack as License CC0. **All 45 assets used here are on that list** (script `source_hashes.py` aborts otherwise).
- MakeHuman's official FAQ answers "Can I sell models made with MPFB?" with yes: core assets are CC0. MPFB2 `LICENSE.md` section C/`LICENSE.ASSETS.md`: bundled data CC0; section D: no claim over output.
- Byte-level check against the official GitHub repository (makehumancommunity/makehuman @ a8bc2d5): the files it contains (eye meshes, eye materials, brown eye texture) are **byte-identical** to the files used here, except one `.mhmat` text file that is not used. See BYTE_VERIFICATION_EYES.csv.
- Not byte-verifiable from here: the other 519 source files (clothes, hair, skins, other eye colours, brows, lashes) come from the Makehuman-2 mirror because MakeHuman's own download server was unreachable. The mirror README says materials were improved and male_casualsuit01 "fixed", i.e. some files may differ from the official pack. `SOURCE_FILE_HASHES.csv` lists SHA-256 of all 527 source files; `verify_against_official.py` compares them with the official zip on your machine.
- Removed earlier: glasses pack, crude-kit coat (replaced by generated geometry), teeth/tongue. Never used: nine AGPL-headed variant files. MPFB2 add-on (GPL) not distributed.
**Conclusion:** use of the assets is supported by first-party CC0 statements; the remaining gap is byte-identity of non-eye files (user-runnable check) - and marketplace policy, which is a separate question (see UNRESOLVED_BLOCKERS.md).

## C. Topology
Quad share 83-95% (was 0%: all triangles). Vertices with more than five edges fell from about 800-1,500 to 150-793 per mesh. Joining only changes face connectivity: vertex positions, UVs (seams respected), materials and skin weights are unchanged. Checks that still pass on all 12: no n-gons, no non-manifold edges, no loose geometry, all LODs weighted.
Deformation after the change: the full animation test was re-run (it measures edges, which changed) - section G.

## D. Doctor coat
Defects fixed: the hem no longer flares open and exposes the dark skirt (the skirt colour was also lightened); coat and skirt vertices below the crotch now blend left/right thigh weights smoothly (sigmoid in x) plus a little pelvis weight. **Remaining limitation:** a tight skirt-shaped coat without cloth simulation still opens along the centre front as the legs swing in Walk/Run (it reads as a coat opening). It is a jacket-style coat generated from a suit, not a true open lab coat. The Doctor's 7 clips pass the same thresholds as the others (worst edge 8.265x, p99.9 1.653x).

## E. Facial features review
Present: iris-textured eyes, eyebrows, eyelashes, skin textures, hair. **Missing / limited:** no facial bones (no jaw, eyes, eyelids), no shape keys, therefore no blinking, lip-sync, expressions or eye look-at; closed mouth with no teeth or tongue (removed to save 7,000 triangles); eyes are low-poly spheres without eyelid meshes (several characters show small or dark-looking eyes, see G04_Faces); the hair fringe covers one eye on the Doctor and Delivery Worker (swap `hair` in characters.py); faces come from one body family and are only moderately distinct. Fixing these needs a facial rig and blendshape pipeline and was not done.

## F. Unreal Engine kit
Checked against Epic documentation: see UE_API_VERIFICATION.md. Fixed: Interchange FBX importer disabled (it ignores the options used), SingleAnimationPlayData defaults (v2 would have shown frozen characters), deprecated LOD/physics/level functions replaced by subsystems with fallbacks, OpenGL normal maps flipped on import, post-import verification added. The script has only been run against a stub of the `unreal` module; **it has never run inside Unreal Engine**. Config variable names were checked against Epic docs/community references, not executed.

## G. Validation results (all on exported files)
- Content validator: 12/12 characters pass: 60-bone skeleton parity, weights sum to 1 with max 4 influences, no n-gons/non-manifold/loose geometry, one UV layer and no degenerate UV faces, binary FBX >= 7100, transforms reset, feet on ground plane, only mesh+armature in FBX, allowed characters in names, unique material names, LOD1-3 weighted, 7 animations each with loop wrap checks, textures square power-of-two, grayscale where required, `_Normal_OpenGL` naming, relative blend paths, no missing images.
- Animation playback/deformation: 84/84 clips pass (re-run on all 12 because topology and the Doctor/Police/Businessman data changed). Worst single edge 8.33x, worst p99.9 2.4x, largest share of edges beyond 4x 0.030%; feet within 0.0 cm of the ground in Walk/Run; IK helpers within 0.003 mm of FK; turns end at 90 degrees.
- Renders: 60 previews + 48 animation stills + 7 gallery images regenerated from the final files.
- Package integrity: PACKAGE_VERIFICATION.md.

## H. Not tested / not provided
Anything in Unreal Engine 5.9; runtime performance on the 8 GB / Intel UHD PC; Epic-skeleton compatibility; facial animation; GLB/OBJ; marketplace upload/review.
