# Known issues and limits (2 January 2027)
Visual
1. Several characters' eyes read as dark or black (Mechanic, Nurse, Shopkeeper, StreetVendor, ConstructionWorker).
2. Hair fringe hides one eye on Doctor and DeliveryWorker.
3. Waist overlap on PoliceOfficer, Nurse and FemaleCivilian; Doctor's coat opens when the legs swing.
4. Accessories are modelled shapes with flat colours: no fabric texture or normal map.
5. Heights range widely (about 1.45 m to 2.0 m) while all Blueprints use one default capsule.
6. Skin textures contain MakeHuman "public domain" lettering and unclothed body detail.

Rig and animation
7. Custom 60-bone skeleton (not Epic's), one skeleton asset per character. No Animation Blueprint or Blend Space.
8. No facial bones or shape keys.
9. Physics assets have only two bodies (pelvis, spine_03).
10. Turn clips rotate the pelvis, not the root, so the mesh snaps back without extra setup. Jump has vertical motion in the clip.
11. Idle is very subtle and all characters share the same motion.

Technical
12. LOD1-3: up to 7 bone influences and some loose vertices. SecurityGuard: 2 collapsed-UV faces.
13. 7-9 material slots per character; performance not measured.
14. 519 of 527 third-party source files are not byte-verified against the official MakeHuman pack.
