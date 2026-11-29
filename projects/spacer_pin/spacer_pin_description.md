# Spacer with pin — Build Specification (v1.0)

Sketch (confirmed by the user, drawn from the same values): `spacer_pin_sketch.html` in this folder.

## Purpose
A spacer "43 X 12 X 13.3 mm (X,Y,Z) with oval ending at both sides of X,Y with radius of 6 mm, then add a pin at the 0,0 location diameter 3 mm height 8 mm", "slight round on the top edges", pin edge rounded at the tip only. Two of these spacers carry a person (about 100 kg, about 500 N each) in **compression** on the 43 × 12 face; the pin only locates and must not take sideways load (a printed Ø 3 PETG pin cannot). Compressive stress on the spacer is about 1 MPa (500 N / about 485 mm² plan area).

## General rules
- **Units:** millimetres. Scene unit system METRIC, scale 0.001, length unit MILLIMETERS (`setup_units_mm()`).
- **Coordinate system:** origin at the spacer's centre (centre of the plan view). X = length (43), Y = width (12), Z = up. In the assembled pose the spacer bottom face is Z = 0; in the print pose Z = 0 is the print bed.
- **Library:** all geometry is built with `utils_3d.py` (found by the script via `UTILS_DIR` / `UTILS_3D_DIR` / parent folders); every Bevel/Boolean is applied, no modifiers remain.
- **Files:** `projects/spacer_pin/spacer_pin_description.md` (this spec), `spacer_pin_build.py`, `spacer_pin_sketch.html`.
- **Collections:** parent `Spacer_Pin_Model`; child `Spacer_Parts` holds the two feature meshes; child `Spacer_Print` holds the fused print copy (export mode only).
- **Printer / material:** PETG, 0.4 mm nozzle, 0.2 mm layers, indoor room temperature. Bed size not applicable (part is 43 × 12 × 21.3); the build still reports against 220 × 220 × 250 as a sanity limit.

## Decisions
Source: **stated** (user said it), **chosen** (user picked from options), **suggested from material, confirmed** (derived from `reference/materials.md`, confirmed by the user).

| Parameter | Value | Source |
|---|---|---|
| Spacer overall size | 43 (X) × 12 (Y) × 13.3 (Z) | stated |
| End shape | full semicircles, radius 6 (= half the width), arc centres at X = ±15.5 | stated |
| Origin | centre of the spacer | chosen |
| Pin | Ø 3, length 8, at (0, 0), on the bottom face pointing down (Z −8 … 0), total height 21.3 | stated / chosen |
| Pin rounding | tip only, R 0.75; the base meets the spacer square | stated (tip only) / chosen (radius) |
| Spacer top-face edge rounding | R 1.0 on the whole perimeter of the face opposite the pin | stated (slight) / chosen (radius) |
| Height | exactly 13.3 (not snapped to layers) | chosen |
| Load case | compression on the spacer; pin only locates | chosen |
| Pin strength | printed pin kept; no steel dowel, no thicker pin | chosen |
| Mesh structure | two feature meshes (`Spacer_Body`, `Spacer_Pin`), one printed part; the pin overlaps the body by 0.2 mm; `MODE = "export"` fuses copies into one STL | chosen |
| Scene layout at start | ready for print (`LAYOUT = "print"`; `"assembled"` is one setting away) | chosen |
| Print pose | flipped 180° about X, pin up, rounded face on the bed, no supports | chosen |
| Material | PETG | chosen |
| Nozzle / line width `LINE_W` | 0.4 / 0.45 | chosen |
| `LAYER_H` | 0.2 | chosen |
| Use conditions | indoor, room temperature | chosen |
| `MIN_WALL` | 0.9 (2 × line width) | suggested from material, confirmed |
| `TOL_PRESS` / `TOL_SNUG` / `TOL_SLIDE` / `TOL_LOOSE` | 0.15 / 0.20 / 0.30 / 0.45 (unused: no mating features) | suggested from material, confirmed |
| `HOLE_COMP` | +0.2 (unused: no holes) | suggested from material, confirmed |
| `OVERHANG_DEG` | 45 | suggested from material, confirmed |
| Bed-edge chamfer | not needed: the R 1.0 round on the bed face acts as one | suggested from material, confirmed |
| Pin tolerance | printed at its nominal Ø 3.0, no compensation | decided with the pin being a locating feature |
| Round segments | spacer edge round 6 segments, pin tip 12 segments, pin around 48 verts, stadium arcs 24 segments per end | chosen by Claude (user delegated smoothness) |
| Project folder / names | `projects/spacer_pin/`, objects `Spacer_Body`, `Spacer_Pin` | chosen |
| Outputs | STL via `EXPORT_DIR` in export mode (one STL, `Spacer_Print.stl`); no .blend / 3MF | offered at the gate, accepted |
| `utils_3d.py` lookup | parent folders (project is under the library root), no `UTILS_DIR` needed | default |

## Part 1 — Spacer (printed part; objects `Spacer_Body` + `Spacer_Pin`)

### Spacer_Body
- **Construction:** `u.make_prism("Spacer_Body", u.stadium_profile((-15.5, 0), (15.5, 0), 12.0, 24), 'Z', 0.0, 13.3)`, then `u.round_edges(body, 1.0, 'TOP', 6)` (the top face is Z = 13.3, the face opposite the pin).
- **Geometry:** X −21.5 … 21.5, Y −6 … 6, Z 0 … 13.3. Solid, no cavity. Top perimeter rounded R 1.0.

### Spacer_Pin
- **Construction:** `u.make_revolved("Spacer_Pin", profile, verts=48)`, a lathe profile around the Z axis at (0, 0). Profile (radius, z), listed from the axis at the top: (0, 0.2), (1.5, 0.2), (1.5, −7.25), then 12 points along the tip arc centred at (0.75, −7.25) with radius 0.75 down to (0.75, −8.0), then (0, −8.0).
- **Geometry:** cylinder Ø 3 at X = 0, Y = 0, Z −7.25 … 0.2, tip dome to Z = −8.0 (length 8.0 below the spacer's bottom face, plus 0.2 buried in the body). Tip radius 0.75, base square.
- **Fusing:** the 0.2 mm buried in the body is what fuses the two in export mode. No ring of vertices sits at Z = 0, so the pin never shares a plane with the body's bottom face.

## Placement (two layouts, setting `LAYOUT`)
- **Assembled** (`LAYOUT = "assembled"`): the pose both objects are modelled in: body Z 0 … 13.3, pin below it (Z −8 … 0.2).
- **Ready for print** (`LAYOUT = "print"`): both objects flipped 180° about the X axis through (0, 0, 6.65) as one group, then dropped so the lowest point is Z = 0. Result: the rounded face (flat in the middle, R 1.0 at the rim) is on the bed, the body spans Z 0 … 13.3 and the pin points up to Z = 21.3. Y is mirrored, the part is symmetric so nothing visible changes.
- Default when the script runs: print (chosen).
- The two objects form one printed part and move as a group. `MODE = "build"` creates the parts (warning: replaces the collection, hand edits are lost). `MODE = "export"` does not rebuild: it fuses copies of the current objects in `Spacer_Parts` into one mesh `Spacer_Print` (`u.fuse_copies`), lays it out for print if the parts are still assembled (`coll["layout"] == "assembled"`), reports and writes `Spacer_Print.stl` into `EXPORT_DIR`.

## Print notes
- Orientation: rounded face down, pin up, no supports. The 1 mm round starts on the bed with about 0.56 mm inset at the first layer (acceptable). The pin tip dome (R 0.75) is a gentle overhang, within 45°.
- The pin stands vertically, so its layers are perpendicular to its axis. It is only for locating: any sideways force on a Ø 3 PETG pin will snap it at the base.
- The spacer takes the load in compression along its layers (Z). 13.3 mm is not a multiple of 0.2: the slicer rounds the last layer (decided).
- Suggested slicer settings for a loaded part: at least 4 perimeters (1.8 mm) and 40 % or more infill. Not modelled.
- `min_wall` in the report reads thin only at the tapering pin tip and the rounded rim, by design.

## Final object list (2 objects, collection `Spacer_Pin_Model` / `Spacer_Parts`)
<!-- verify_model.py parses this section: one backticked exact object name per bullet -->
- `Spacer_Body`
- `Spacer_Pin`

(The fused copy Spacer_Print exists only after export mode runs, and is deleted again unless KEEP_PRINT_COPY is set.)

## Verification
1. Both objects exist and nothing else is in the scene (build mode).
2. Both meshes are watertight (0 open edges, 0 non-manifold edges) with 0 modifiers.
3. `Spacer_Body` bounding box 43 × 12 × 13.3; `Spacer_Pin` bounding box 3 × 3 × 8.2 (Z −8 … 0.2).
4. Print layout: the combined lowest point is Z = 0, the highest Z = 21.3.
5. Export: `Spacer_Print` is watertight, `check_stl.py` on the STL shows `mismatched_edges=0` and a volume equal to Blender's. Its volume equals body + pin − overlap.
