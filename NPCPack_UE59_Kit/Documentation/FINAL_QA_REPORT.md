# QA report, 2 January 2027
Offline environment: Blender 5.0.1 (Linux). Unreal Engine was **not** available to the author of this report. Earlier reports are in git history (commit ae4752c).

## Results
| Area | Status | Evidence |
|---|---|---|
| Files, naming, 3 LODs, 7 clips per character | PASS | `python Tools/validate_pack.py` |
| 60-bone skeleton parity, 48 meshes and 84 clips | PASS | validator |
| LOD0 weights (all weighted, normalised, max 4) | PASS | validator |
| LOD1-3 influences and loose vertices | WARN | pre-existing, not changed |
| UVs | WARN | SecurityGuard LOD0/1: 2 collapsed faces; all else pass |
| Textures present, square power of two | PASS | validator |
| No missing /Game references | PASS | binary scan of Content |
| C1 map rotations and import script | PASS (file level) | validator; not opened in UE |
| C2: bodies, garments, rig untouched on 7 characters (28 files) | PASS | face-by-face comparison with ae4752c |
| C2: headwear covers hair/scalp (above brow + 6 cm) | PASS | 5 hats, 4 LODs |
| C2: clipping in all 7 clips, every frame, LOD0 | PASS with minor residue | worst frame 0.3% of outward-facing accessory vertices or less; no body poke-through |
| C2 reimport in UE 5.9, first mesh version | PASS (reported by owner) | 7 reimported, slots kept, only 7 SK assets changed, exit code 0 |
| C2 reimport in UE 5.9, final PoliceOfficer / Mechanic / DeliveryWorker | NOT RUN | meshes changed after the owner's test |
| Skeleton, physics asset and LOD count after reimport | NOT CONFIRMED | not part of the owner's report |
| UE visual check, maps, lighting, packaged build, performance | NOT RUN | needs the owner's PC |
| Marketplace readiness | FAIL | UNRESOLVED_BLOCKERS.md |

## C2 clipping, worst frame per clip set (share of outward-facing accessory vertices)
| Character | Before C2 | Now |
|---|---|---|
| PoliceOfficer | 0.2% | 0.3% |
| SecurityGuard | 0.4% | 0.1% |
| ConstructionWorker | 0.0% | 0.0% |
| Mechanic | 2.3% | 0.1% |
| DeliveryWorker | 0.7% | 0.1% |
| Shopkeeper | 0.0% | 0.0% |
| StreetVendor | 2.3% | 0.0% |

The measure counts vertices that have body or clothing in front of them. It does not detect a hand passing fully through a prop. Six strap vertices on DeliveryWorker sit slightly inside the shirt at rest.
