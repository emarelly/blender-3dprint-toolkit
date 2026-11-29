# Spacer with pin, version 2 — Build Specification (v2.0)

Sketch: `spacer_pin2_sketch.html` in this folder. Build script: `spacer_pin2_build.py`. This version is based on the user's modified `spacer1.stl`; version 1 (`spacer_pin_description.md`, `spacer_pin_build.py`) is unchanged. Everything not listed here is exactly as in version 1.

## Purpose
Same spacer as version 1 (stadium 43 × 12 × 13.3, full R6 ends, R1 round on the top face, centre pin now Ø5 × 8 with R0.75 tip), carrying a compressive load only, plus **two additional small pins 12 mm left and right of the centre pin** (user: "additional 2 small pins 12 mm left and right from the center").

## General rules
Same as version 1: millimetres, origin at the spacer centre, X length / Y width / Z up, assembled pose with the spacer bottom at Z = 0 and the pins pointing down; PETG, 0.4 nozzle, 0.2 layers, indoor; `utils_3d.py` found through the parent folders. Collections: parent `Spacer_Pin2_Model`, children `Spacer2_Parts` (feature meshes) and `Spacer2_Print` (fused copy, export mode only).

## Decisions (changes and additions to version 1)
| Parameter | Value | Source |
|---|---|---|
| Extra pins | two, at X = −12 and X = +12, Y = 0 | stated |
| Centre pin diameter | **Ø 5.0** (v1 and `spacer1.stl` had Ø 3). Length 8 and tip R 0.75 unchanged | stated ("make the center pin as 5mm", clarified: diameter) |
| Extra pin diameter and tip | Ø 3.0, tip rounded R 0.75, square base (same as the old Ø 3 centre pin) | measured from `spacer1.stl` |
| Extra pin length | 1.09 mm exposed below the spacer bottom face (Z −1.09 … 0); the tip dome is 0.75 of that | measured from `spacer1.stl` (tip at 1.093 mm) |
| Extra pin overlap | each reaches 0.2 mm into the body (fuse overlap, as the centre pin). `spacer1.stl` buries them 7.1 mm deep, which fuses to the same printed shape | decided by Claude (user delegated by supplying the STL) |
| Mesh structure | four feature meshes (body, centre pin, left pin, right pin), one printed part; export mode fuses them into one STL | chosen (as v1) |
| Object names | `Spacer2_Body`, `Spacer2_Pin_C`, `Spacer2_Pin_L`, `Spacer2_Pin_R`, fused copy `Spacer2_Print` | decided by Claude, to keep v1 and v2 side by side in one Blender session |
| Scene layout, print pose, material set | as v1 (`LAYOUT = "print"` starts flipped, pins up, rounded face on the bed) | chosen |

## Parts
- **Spacer2_Body:** exactly the v1 body: `u.make_prism(..., stadium_profile((−15.5, 0), (15.5, 0), 12.0, 24), 'Z', 0.0, 13.3)`, `u.round_edges(body, 1.0, 'TOP', 6)`. X −21.5 … 21.5, Y −6 … 6, Z 0 … 13.3.
- **Spacer2_Pin_C:** at (0, 0), Ø 5: lathe profile (0, 0.2), (2.5, 0.2), (2.5, −7.25), 12-point tip arc (centre (1.75, −7.25), R 0.75) to (1.75, −8.0), (0, −8.0). Z −8 … 0.2. Pin edge to the short pins' edge: 12 − 2.5 − 1.5 = 8 mm.
- **Spacer2_Pin_L / Spacer2_Pin_R:** the same profile with length 1.09: (0, 0.2), (1.5, 0.2), (1.5, −0.34), 12-point tip arc (centre (0.75, −0.34)) to (0.75, −1.09), (0, −1.09), placed at X = −12 and X = +12, Y = 0. Z −1.09 … 0.2. Pin edge to spacer end: the pin reaches X = ±13.5, the body's straight section ends at X = ±15.5, so the pins stand on the flat part.

## Placement (two layouts, setting `LAYOUT`)
- **Assembled:** body Z 0 … 13.3; centre pin down to Z −8; short pins down to Z −1.09.
- **Ready for print (default):** the whole group flipped 180° about X through (0, 0, 6.65) and dropped on Z = 0: rounded face on the bed, centre pin up to Z = 21.3, short pins up to Z = 14.39. This matches the pose of `spacer1.stl`.
- Export mode: `Spacer2_Print` is the fused copy of the four meshes; STL written to the `exports` folder next to the script.

## Print notes
As v1. The short pins are 1.09 mm tall (about 5 layers) and rounded at the tip: use them to locate, not to carry load. Their tip dome has a steep start, which is a gentle overhang, within 45°.

## Final object list (4 objects, collection `Spacer_Pin2_Model` / `Spacer2_Parts`)
<!-- verify_model.py parses this section: one backticked exact object name per bullet -->
- `Spacer2_Body`
- `Spacer2_Pin_C`
- `Spacer2_Pin_L`
- `Spacer2_Pin_R`

## Verification
1. The four objects exist and nothing else is in the scene; each mesh is watertight with 0 modifiers.
2. Print layout: bounding box of the group 43 × 12 × 21.3 (`Spacer2_Pin_C` 5 × 5 × 8.2), lowest point Z = 0, short pin tips at Z = 14.39.
3. Export: `Spacer2_Print` watertight, `check_stl.py` shows `mismatched_edges=0`, and its volume matches the union of the shells in `spacer1.stl` (same shape, different shell overlap).
