"""
Spacer with pin, version 2 -- Blender build script (from spacer_pin2_description.md).
Based on the user's modified spacer1.stl; spacer_pin_build.py (v1) is left as it was.

A 43 x 12 x 13.3 mm stadium-shaped spacer (full R6 ends, R1 round on the top face) with a
D5 x 8 mm pin at the centre (was D3 in v1 and in spacer1.stl), pointing down, tip rounded R0.75, PLUS two short D3 locating pins at
X = -12 and X = +12 (same D3 and R0.75 tip, only 1.09 mm sticking out), measured from spacer1.stl.
Every part is a SEPARATE mesh (Spacer2_Body, Spacer2_Pin_C, Spacer2_Pin_L, Spacer2_Pin_R) so it can be
edited by hand; together they are one printed part. Each pin overlaps the body by 0.2 mm, which is how
they fuse in export mode (spacer1.stl buries the short pins deeper, which prints the same).

Every number is in the SETTINGS block below and matches the spec's Decisions table. utils_3d.py can
live in any parent folder (or set UTILS_DIR / the UTILS_3D_DIR environment variable).

LAYOUT (below): "print" (default) = flipped, pin up, rounded face on the bed, ready to print;
                "assembled" = as modelled: body Z 0..13.3, pin below it.

MODE (below, or as an argument: run_blender.py spacer_pin_build.py -- export):
  "build"   (re)creates the two parts. WARNING: replaces the parts collection, hand edits are lost.
  "export"  does NOT rebuild: fuses copies of the CURRENT parts (with your edits) into one mesh
            Spacer2_Print, lays it out for print if the parts were built "assembled", reports it and
            writes Spacer2_Print.stl into EXPORT_DIR.

Run in Blender (Scripting > Open > Run Script; Text > Reload if you edited the file), or
    python run_blender.py projects/spacer_pin/spacer_pin2_build.py
"""

import math
import os
import sys

import bpy

# ---------------------------------------------------------------- KEEP: find utils_3d.py
# Where is utils_3d.py? It does NOT have to sit next to this script. Searched in order:
#   1. UTILS_DIR below (set it to the folder that contains utils_3d.py)
#   2. the UTILS_3D_DIR environment variable
#   3. this script's folder and every PARENT folder (plus the folder of any script opened in
#      Blender's text editor, the saved .blend's folder, and the current directory)
UTILS_DIR = ""


def _find_utils_dir():
    cands = [UTILS_DIR, os.environ.get("UTILS_3D_DIR", "")]
    try:
        me = __file__
    except NameError:
        me = ""
    starts = []
    if me and os.path.isfile(os.path.abspath(me)):
        starts.append(os.path.dirname(os.path.abspath(me)))
    # Blender's text editor: __file__ is only the text's name, so the text with that name comes first,
    # then any other open text (so an unrelated script's folder cannot win)
    texts = [t for t in bpy.data.texts if t.filepath]
    texts.sort(key=lambda t: os.path.basename(t.filepath) != os.path.basename(me))
    starts += [os.path.dirname(bpy.path.abspath(t.filepath)) for t in texts]
    if bpy.data.filepath:
        starts.append(os.path.dirname(bpy.data.filepath))
    starts.append(os.getcwd())
    for s in starts:                       # the folder itself, then each parent up to the root
        d = os.path.abspath(s)
        while True:
            cands.append(d)
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    for d in cands:
        if d and os.path.isfile(os.path.join(d, "utils_3d.py")):
            return d
    raise ImportError("utils_3d.py not found. Set UTILS_DIR at the top of this script, or set the "
                      "UTILS_3D_DIR environment variable, to the folder that contains it.")


_here = _find_utils_dir()
if _here in sys.path:
    sys.path.remove(_here)
sys.path.insert(0, _here)                  # before any other folder that has a utils_3d.py
# a utils_3d imported earlier in this Blender session from ANOTHER folder would otherwise be reused
_cached = sys.modules.get("utils_3d")
if _cached is not None and os.path.normcase(os.path.dirname(os.path.abspath(getattr(_cached, "__file__", "") or "")))         != os.path.normcase(os.path.abspath(_here)):
    del sys.modules["utils_3d"]

import importlib
import utils_3d as u
importlib.reload(u)

# ---------------------------------------------------------------- SETTINGS (match the spec)
MODE = "build"                 # "build" | "export" (see the docstring); a "-- export" argument overrides
LAYOUT = "print"               # "print"     = ready for print: flipped, pin up, rounded face on the bed
                               # "assembled" = as modelled: body Z 0..13.3, pin below it
COLL_NAME = "Spacer_Pin2_Model"        # parent collection
PART_COLL = "Spacer2_Parts"            # the four feature meshes
PRINT_COLL = "Spacer2_Print"           # fused print copy (export mode)
HIDE_OTHER_COLLECTIONS = True
EXPORT_DIR = ""                # export mode: "" = an "exports" folder next to this script
KEEP_PRINT_COPY = False        # export mode: keep the fused copy in PRINT_COLL after writing the STL
BED = (220, 220, 250)          # sanity limit for the report (printer build volume x, y, z)

# Material / process (suggested from reference/materials.md, confirmed by the user)
MATERIAL = "PETG"
LINE_W = 0.45                  # 0.4 nozzle
LAYER_H = 0.2
MIN_WALL = 2 * LINE_W          # 0.9, thinnest wall allowed (used by the report)
TOL_PRESS, TOL_SNUG, TOL_SLIDE, TOL_LOOSE = 0.15, 0.20, 0.30, 0.45   # unused: no mating features
HOLE_COMP = 0.2                # unused: no holes
OVERHANG_DEG = 45              # report: faces steeper than this from vertical are flagged

# Spacer
BODY_NAME = "Spacer2_Body"
PIN_NAME = "Spacer2_Pin_C"     # centre pin
PIN_L_NAME = "Spacer2_Pin_L"   # short pin at X = -PIN2_X
PIN_R_NAME = "Spacer2_Pin_R"   # short pin at X = +PIN2_X
PRINT_NAME = "Spacer2_Print"
LENGTH = 43.0                  # X
WIDTH = 12.0                   # Y
HEIGHT = 13.3                  # Z, spacer bottom Z = 0 (assembled pose)
END_R = WIDTH / 2.0            # full semicircles (6)
END_SEG = 24                   # segments per end arc
TOP_EDGE_R = 1.0               # round on the top face (Z = HEIGHT), opposite the pin
TOP_EDGE_SEG = 6

# Pin: on the bottom face at the origin, pointing down
PIN_D = 5.0                    # centre pin diameter (v2: 5, was 3)
PIN_LEN = 8.0                  # exposed below the spacer (Z -8 .. 0)
PIN_TIP_R = 0.75               # rounded tip only, the base meets the spacer square
PIN_TIP_SEG = 12
PIN_VERTS = 48
PIN_OVERLAP = 0.2              # the pin reaches this far into the body, which is how they fuse

# Two short locating pins, left and right of the centre pin (measured from spacer1.stl: same D3 and
# R0.75 tip as the centre pin, 12.0 mm from the centre, 1.09 mm exposed on the same face)
PIN2_X = 12.0
PIN2_D = 3.0                  # short pins diameter
PIN2_LEN = 1.09                # exposed below the spacer (Z -1.09 .. 0); the tip dome (0.75) fits in it

# ---------------------------------------------------------------- derived
ARC_CX = LENGTH / 2.0 - END_R  # arc centres at X = +-15.5
PIN_R = PIN_D / 2.0
PIN2_R = PIN2_D / 2.0
TOTAL_HEIGHT = HEIGHT + PIN_LEN                            # 21.3, in the print pose
FLIP_PIVOT = (0.0, 0.0, HEIGHT / 2.0)


def pin_profile(length, radius):
    """Closed (radius, z) lathe profile, first and last point on the axis: top of the overlap, the
    shaft, the rounded tip (arc centred at (radius - PIN_TIP_R, -length + PIN_TIP_R))."""
    zc = -length + PIN_TIP_R
    prof = [(0.0, PIN_OVERLAP), (radius, PIN_OVERLAP), (radius, zc)]
    for i in range(1, PIN_TIP_SEG + 1):
        b = (math.pi / 2.0) * i / PIN_TIP_SEG
        prof.append((radius - PIN_TIP_R + PIN_TIP_R * math.cos(b), zc - PIN_TIP_R * math.sin(b)))
    prof.append((0.0, -length))
    return prof


# ---------------------------------------------------------------- BUILD
def build_parts():
    u.use_collection(PART_COLL, clear=True, parent=COLL_NAME)
    outline = u.stadium_profile((-ARC_CX, 0.0), (ARC_CX, 0.0), WIDTH, END_SEG)
    body = u.make_prism(BODY_NAME, outline, 'Z', 0.0, HEIGHT)
    u.round_edges(body, TOP_EDGE_R, 'TOP', TOP_EDGE_SEG)
    pin = u.make_revolved(PIN_NAME, pin_profile(PIN_LEN, PIN_R), x=0.0, y=0.0, z=0.0, verts=PIN_VERTS)
    pin_l = u.make_revolved(PIN_L_NAME, pin_profile(PIN2_LEN, PIN2_R), x=-PIN2_X, y=0.0, z=0.0, verts=PIN_VERTS)
    pin_r = u.make_revolved(PIN_R_NAME, pin_profile(PIN2_LEN, PIN2_R), x=PIN2_X, y=0.0, z=0.0, verts=PIN_VERTS)
    return [body, pin, pin_l, pin_r]


def place_for_print(objs):
    """Assembled -> print pose: flip the whole printed part over (pin up, rounded face on the bed)
    and drop it on Z = 0. Only one printed part, so nothing is laid out beside it."""
    u.flip_objects(objs, axis='X', pivot=FLIP_PIVOT)
    u.drop_to_bed(objs)


# ---------------------------------------------------------------- EXPORT (fuse the current parts)
def export_current():
    part_c = bpy.data.collections.get(PART_COLL)
    if part_c is None:
        raise RuntimeError(f"collection {PART_COLL} not found: run with MODE = 'build' first")
    u.use_collection(PRINT_COLL, clear=True, parent=COLL_NAME)
    fused = u.fuse_copies(list(part_c.objects), PRINT_NAME)
    if part_c.get("layout", "assembled") == "assembled":       # parts still assembled: lay out now
        place_for_print([fused])
    else:
        u.drop_to_bed([fused])
    u.print_report([fused], min_wall=MIN_WALL, bed=BED, overhang_deg=OVERHANG_DEG)
    print("NOTE: a small min_wall reading is the tapering pin tip / rounded rim, by design.")
    out = EXPORT_DIR or os.path.join(u.script_dir("spacer_pin2_build.py"), "exports")
    print("exported:", u.export_stl_per_object(out, [fused]))
    if not KEEP_PRINT_COPY:
        u.delete_object(fused)


# ---------------------------------------------------------------- KEEP: scene setup + run
if "--" in sys.argv:
    _args = sys.argv[sys.argv.index("--") + 1:]
    if _args and _args[0] in ("build", "export"):
        MODE = _args[0]

u.setup_units_mm()
if MODE == "build":
    u.use_collection(COLL_NAME)                       # parent; the parts go into its child collections
    parts = build_parts()
    # (assembly / fit checks go here: they need the assembled pose; none needed, no mating parts)
    if LAYOUT == "print":
        place_for_print(parts)
    elif LAYOUT != "assembled":
        raise ValueError(f"LAYOUT must be 'print' or 'assembled', not {LAYOUT!r}")
    bpy.data.collections[PART_COLL]["layout"] = LAYOUT    # export mode reads this
    if HIDE_OTHER_COLLECTIONS:
        u.show_only_collection(COLL_NAME)
    u.frame_all()                                     # no-op headless
    print({"status": "ok", "mode": MODE, "layout": LAYOUT, "collection": COLL_NAME,
           "object_count": len(parts), "objects": sorted(o.name for o in parts)})
    u.print_report(parts, min_wall=MIN_WALL, bed=BED, overhang_deg=OVERHANG_DEG)
elif MODE == "export":
    export_current()
else:
    raise ValueError(f"MODE must be 'build' or 'export', not {MODE!r}")
