# Chain Pulley Scraper — Build Specification (v1.0)

Dimensioned sketch (confirmed by the user, drawn from the same values): `chain_pulley_scraper_sketch.html` in this folder.

## Purpose
A flat hand scraper for cleaning chain pulley (derailleur jockey wheel) grooves, like the green one in the user's photos: a thin 12 mm tip with a 2.1 mm slot goes into the pulley gap, the thumb goes through an Ø18 hole, and a raised rim gives grip. User: "the scrap inner dimensions are 1.9 mm, the edge extension to 4.6 mm"; later changed to slot 2.1 mm and plate 2.2 mm.

## General rules
- **Units:** millimetres. Scene unit system METRIC, scale 0.001, length unit MILLIMETERS (`setup_units_mm()`).
- **Coordinate system:** origin at the middle of the wide edge; X across the width, +Y from the wide edge toward the tip, Z up, Z = 0 is the print bed.
- **Library:** geometry is built with `utils_3d.py` (found via `UTILS_DIR` / `UTILS_3D_DIR` / parent folders); every Bevel/Boolean is applied, no modifiers remain. One local helper, `rounded_polygon`, makes the rounded outline (utils_3d has none).
- **Files:** `projects/chain_pulley_scraper/chain_pulley_scraper_description.md` (this spec), `chain_pulley_scraper_build.py`, `chain_pulley_scraper_sketch.html`.
- **Collection:** `ChainScraper`.
- **Printer / material:** PETG, 0.4 mm nozzle (line 0.45), layer 0.2 mm. Bed 220 × 220 × 250 is only a placeholder check; the part is 55 × 40 × 4.6.

## Decisions
Source: **stated** (user said it), **chosen** (user picked from options), **suggested** (derived from material, confirmed by the user), **decided** (Claude, listed in the final summary the user approved).

| Parameter | Value | Source |
|---|---|---|
| Parts | one part `ChainScraper`, modelled in its print pose; no `LAYOUT` setting | decided |
| Mesh structure | one mesh | chosen |
| Material / nozzle / layer | PETG / 0.4 (line 0.45) / 0.2 | chosen |
| Use conditions | workshop, room temperature | chosen |
| `MIN_WALL` | 0.9 | suggested |
| Bed-edge chamfer | 0.4 mm, on the bed edge of the outline only | suggested, placement decided |
| Overhang limit | 45° | suggested |
| Outline | trapezoid 55 long, 40 wide at the wide edge (Y = 0), 12 wide at the tip edge (Y = 55), straight sides | chosen |
| Corner radii | R6 at the wide end, R2 at the tip | chosen |
| Plate thickness | 2.2 (11 layers) | stated (changed from 1.2) |
| Rim height | 4.6 (23 layers) | stated |
| Rim width | 2.7 (6 lines) | chosen |
| Rim layout | ring round the hole (outer R 11.7) joined to a band along the wide edge (Y 0 … 2.7), top face only | chosen |
| Rim top edges | sharp, no rounding | decided |
| Finger hole | Ø18 through, centre (0, 14), no hole compensation | chosen, no compensation decided |
| Tip slot | 2.1 wide (modelled exactly, `SLOT_ADJ` = 0.0 for tuning), 8 deep from the tip edge to the bottom of the round end, centred (X = 0), open through the tip edge | stated (changed from 1.9) and chosen |
| Slot mouth | after 6.3 mm from the closed end of the slot (Y = 47 … 53.3) the slot steps out to 4.6 wide (square shoulder) for the last 1.7 mm up to the tip edge (Y 53.3 … 55) | stated, step shape chosen |
| Blade arms beside the slot | (12 − 2.1) / 2 = 4.95 each; at the mouth (12 − 4.6) / 2 = 3.7 each | derived |
| Outputs | `EXPORT` writes `parts/ChainScraper.stl`; no `.blend` | chosen |
| Finding `utils_3d.py` | parent-folder search, no setup | decided |

## Part 1 — ChainScraper
- **Construction:** `rounded_polygon` outline (24 segments per corner) → `u.make_prism(..., 'Z', 0, 4.6)` → `u.round_edges(..., 0.4, 'BOTTOM', segments=1)` (chamfer). An oversize pocket box (Z 2.2 … 5.6) loses the rim ring (cylinder R 11.7 at (0, 14)) and the rim band (box Y ≤ 2.7), then is cut from the body, leaving the plate at 2.2 and the rim at 4.6. Then the Ø18 hole (cylinder, 96 segments) and the slot (`u.make_slot`, stadium, centre of the round end at Y = 47.95, open past the tip) are cut, then the slot mouth (box X ±2.3, Y 53.3 … past the tip). `u.clean_for_stl`, `u.drop_to_bed`.
- **Geometry:** the 40 and 12 widths are measured between the corner points of the straight sides before rounding (as drawn in the sketch); after the R6 / R2 rounding the real bounding box is X ±18.28 (36.56 wide), Y 0 … 55, Z 0 … 4.6; plate Z 0 … 2.2; rim Z 2.2 … 4.6 where X, Y lie in the band (Y 0 … 2.7) or in the ring (radius 9 … 11.7 round (0, 14)); outline clipped.
- **Features:**

| Feature | Shape | Size | Centre (X, Y) | Z range | Cut into |
|---|---|---|---|---|---|
| Finger hole | cylinder | Ø18 | (0, 14) | through | ChainScraper |
| Tip slot | stadium, round end toward the body | 2.1 wide, 8 deep (round end bottom at Y = 47) | (0, 47.95 … open end) | through | ChainScraper |
| Slot mouth | box | 4.6 wide, Y 53.3 … 55 (1.7 long), square shoulder at Y = 53.3 | (0, 53.3 … open end) | through | ChainScraper |

- **Object name:** `ChainScraper`

## Placement
Single printed part, modelled in its print pose: bed face down, rim up. There is no `LAYOUT` setting; the only placement step is `u.drop_to_bed` (lowest point at Z = 0).

## Print notes
- Orientation: flat, bed face down, rim up. No supports, no overhangs, no bridges (the hole and slot are vertical walls).
- 0.4 chamfer on the bed edge of the outline against elephant's foot.
- The slot is modelled at exactly 2.1; PETG holes tend to print narrower, so print a test and tune `SLOT_ADJ` if the slot comes out too tight.
- Plate 2.2 mm: the blade stays reasonably stiff; print with 3 or more perimeters so the blade arms (4.95 wide) stay solid. The 0.4 chamfer leaves a 1.8 mm vertical edge.
- Risk: the blade flexes at the tip under a hard pry; keep the layers running along the blade (flat print does this).

## Final object list (1 object, collection `ChainScraper`)
<!-- verify_model.py parses this section: one backticked exact object name per bullet -->
- `ChainScraper`

## Verification
1. `ChainScraper` exists and nothing else is in the scene.
2. The mesh is watertight (0 open edges, 0 non-manifold edges), 0 modifiers.
3. Bounding box = 36.56 × 55 × 4.6 (40 wide before corner rounding); lowest point Z = 0. Volume 2228.4 mm³.
4. `check_stl.py` on the exported STL: `mismatched_edges=0`, volume equal to Blender's.
5. Minimum wall ≥ 0.9 (the report may flag the tapering chamfer and the rounded slot end as thin; those are estimate artefacts).
