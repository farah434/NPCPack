# Unresolved blockers - the product is NOT marketplace-ready
Mandatory (must be closed before submitting):
1. **No Unreal Engine 5.9 test has ever been run.** The import script, materials, Blueprints, maps, LOD import and performance on the 8 GB / Intel UHD PC are unverified. Owner action: run the kit in UE 5.9, read `Saved/NPCPack_ImportReport.json`, fix failures, then clean the project (unused assets, redirectors, overview map, built lighting) and build `Content/NPCPack` for Fab.
2. **CGTrader's written position on CC0-derived content.** Its help centre says free models found online cannot be sold or used as part of your own. Owner action: ask CGTrader support, keep the reply. Until then do not publish there.
3. **AI-disclosure decisions.** Fab requires a "Created with AI" answer at publish time (policy text only seen via secondary sources); no CGTrader label rule was found. Owner action: read both current forms and answer truthfully (conservative: disclose AI-assisted production).
4. **Byte-identity of 519 of 527 source files** with MakeHuman's official pack could not be checked from the build environment (8 eye files are verified identical). Per-asset CC0 status is confirmed first-party for all 45 assets. Owner action: run `verify_against_official.py` against the official `makehuman_system_assets_cc0.zip`; review any DIFFERENT geometry/texture file.
Should-fix / risks:
5. CGTrader UV rule: stacked accessory islands in the palette atlas may be flagged (not confirmed either way).
6. Fab: skeleton is custom (60 bones), not Epic's; accepted only via the custom-animation-set route.
7. Quality limits: LOD0 22k-31k triangles; static faces without facial rig, teeth or tongue; fringe covers one eye on Doctor and Delivery Worker; Doctor's coat opens at the centre front when running; generic uniforms; roughness maps are derived; one body family. Price accordingly.
Not blockers but unfinished: GLB/OBJ files; Epic-skeleton retarget setup; locomotion Animation Blueprint/Blend Space.
