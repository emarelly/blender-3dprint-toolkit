# Chain Pulley Scraper, flat version — Build Specification (v1.0)

Variant of `chain_pulley_scraper_description.md` (the master spec; read it for every value). Sketch: the same `chain_pulley_scraper_sketch.html` without the hatched rim.

## Purpose
User: "another version without the hatched (just plain hole same width as the rest of the plate)". The same scraper, but with no raised grip rim: the whole part is the plain 2.2 mm plate and the Ø18 finger hole is a plain hole through it.

## General rules
Identical to the master spec (units, coordinate system, library, material PETG 0.4 / 0.2, chamfer, outline, slot with the 4.6 mm square mouth, Ø18 hole at (0, 14)). Collection `ChainScraperFlat`.

## Decisions (differences from the master spec)
| Parameter | Value | Source |
|---|---|---|
| Rim (ring round the hole and band along the wide edge) | none; `RIM = False` in the build | stated |
| Total height | 2.2 (11 layers), the plate thickness everywhere | stated |
| Everything else | as the master spec (outline, R6 / R2 corners, Ø18 hole at (0, 14), slot 2.1 / 8 deep with 4.6 mouth after 6.3, 0.4 bed chamfer, no hole compensation) | master spec |
| Construction | `chain_pulley_scraper_flat_build.py` runs the master build script with `COLL_NAME`, `OBJ_NAME` and `RIM` overridden | decided |

## Part 1 — ChainScraperFlat
- **Construction:** `u.rounded_polygon` outline → `u.make_prism(..., 'Z', 0, 2.2)` → bottom chamfer 0.4 → Ø18 hole cut → slot + 4.6 mouth cut → `u.clean_for_stl`, `u.drop_to_bed`.
- **Geometry:** bounding box X ±18.28 (36.56), Y 0 … 55, Z 0 … 2.2.
- **Object name:** `ChainScraperFlat`

## Placement
Single part, flat on the bed. No `LAYOUT` setting.

## Print notes
Print flat; no supports. A 2.2 mm plate with a 0.4 chamfer leaves 1.8 mm of vertical edge. Use 3 or more perimeters. Tune `SLOT_ADJ` in the master script after a test print.

## Final object list (1 object, collection `ChainScraperFlat`)
<!-- verify_model.py parses this section -->
- `ChainScraperFlat`

## Verification
1. Only `ChainScraperFlat` exists; watertight; 0 modifiers.
2. Bounding box 36.56 × 55 × 2.2.
3. `check_stl.py`: `mismatched_edges=0`, volume equal to Blender's.
