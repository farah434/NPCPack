# Known issues and limits
1. Never tested in Unreal Engine 5.9 (see UNRESOLVED_BLOCKERS.md).
2. Custom 60-bone skeleton (not Epic's). No facial bones, no shape keys: no blinking, lip-sync or expressions; closed mouth, no teeth/tongue; static eyes without eyelid meshes; hair fringe hides one eye on Doctor and Delivery Worker.
3. Doctor: jacket-style coat generated from a suit; opens at the centre front when the legs swing; skirt-length garments can show the legs through the opening.
4. Linear-blend-skinning stretch at crotch/armpits in extreme poses (worst single edge 8.3x in tests).
5. LOD0 is 22k-31k triangles (about 90% quads) - use LOD1-3 for crowds.
6. Roughness maps are procedural; metallic is a constant per material; AO maps only for garments that had one.
7. Uniforms are generic (no real insignia/text); one body family so faces are only moderately distinct.
8. No GLB/OBJ; animations are in place (no root motion); move-speed values in TECHNICAL.md are derived from foot travel, not validated in an engine.
9. 150-793 vertices per mesh with more than five edges (not a stated CGTrader rule).
10. Textures originate from the Makehuman-2 mirror of CC0 MakeHuman assets; 519 of 527 source files not byte-verified against the official pack.
