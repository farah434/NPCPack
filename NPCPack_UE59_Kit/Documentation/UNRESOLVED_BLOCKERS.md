# Blockers - NOT yet marketplace-ready (2 January 2027)
## Must do before uploading to Fab
1. **Reimport PoliceOfficer, Mechanic and DeliveryWorker** and commit all seven `SK_*.uasset` files (OWNER_STEPS.md). The repository still holds the pre-C2 meshes; `make_fab_zip.py` refuses to package them.
2. **Visual test in UE 5.9**: both maps, all 12 characters, 7 clips, forced LODs. Not done by anyone yet.
3. **Fab "no visual defects"**: KNOWN_ISSUES 1-3 are visible defects.
4. **Fab map and project rules**: build lighting, no errors or consequential warnings, no unused assets, no redirectors.
5. **Packaged build test** (materials: master materials do not have Used with Skeletal Mesh saved; instances override it).
6. **Skin textures** (KNOWN_ISSUES 6).
7. **AI disclosure**: answer Fab's "Created with AI" question truthfully. This project was produced with AI assistance.

## Must do before uploading to CGTrader
1. Get CGTrader's written position on selling CC0-derived content. Its help centre says free models found online cannot be resold.
2. Items 3 and 6 above apply to quality as well.

## Do now
- The GitHub repository is publicly readable. Make it private, or anyone can download the product.
