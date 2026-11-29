"""
Chain Pulley Scraper -- Blender build script (generated from chain_pulley_scraper_description.md).

One flat PETG plate (outline, finger hole, tip slot, raised grip rim), modelled in its print pose
(bed face down, Z = 0 on the bed). Every number is in the SETTINGS block and matches the spec.
utils_3d.py can live in any parent folder (or set UTILS_DIR / the UTILS_3D_DIR environment variable).

Run in Blender (Scripting > Open > Run Script; Text > Reload if you edited the file), or
    python run_blender.py projects/chain_pulley_scraper/chain_pulley_scraper_build.py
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
COLL_NAME = "ChainScraper"
OBJ_NAME = "ChainScraper"
HIDE_OTHER_COLLECTIONS = True
RIM = True                     # False: plain flat plate, no raised grip rim (see chain_pulley_scraper_flat_build.py)
EXPORT = False                 # True: write parts/ChainScraper.stl next to this script (no .blend)

# Material / process (PETG, 0.4 nozzle; suggested from reference/materials.md, confirmed)
MATERIAL = "PETG"
LINE_W = 0.45
LAYER_H = 0.2
MIN_WALL = 2 * LINE_W          # 0.9, thinnest wall allowed (used by the report)
BED_CHAMFER = 0.4              # elephant-foot chamfer on the bed edge of the outline
OVERHANG_DEG = 45
# (HOLE_COMP +0.2 is NOT applied: the finger hole is not a fit and the slot is modelled as stated.)

# Outline: trapezoid, wide edge at Y = 0 (centred on X = 0), tip edge at Y = LEN
LEN = 55.0
W_WIDE = 40.0
W_TIP = 12.0
R_WIDE = 6.0                   # corner radius at the wide end
R_TIP = 2.0                    # corner radius at the tip
ARC_SEGS = 24                  # segments per rounded corner

# Heights (multiples of LAYER_H)
T_PLATE = 2.2                  # 11 layers
T_RIM = 4.6                    # 23 layers: height of the grip rim above the bed

# Grip rim: a ring round the hole + a band along the wide edge (top face only)
RIM_W = 2.7                    # 6 line widths

# Finger hole and tip slot
HOLE_D = 18.0
HOLE_Y = 14.0                  # hole centre, X = 0
SLOT_W = 2.1
SLOT_ADJ = 0.0                 # added to SLOT_W to tune the printed slot after a test print
SLOT_L = 8.0                   # depth from the tip edge to the bottom of the round slot end
SLOT_NARROW_L = 6.3            # the slot keeps width SLOT_W for this length from its closed end ...
SLOT_MOUTH_W = 4.6             # ... then steps out to this width up to the tip edge
CIRCLE_SEGS = 96

BED = (220, 220, 250)          # printer build volume x, y, z (not a constraint for this part)

# ---------------------------------------------------------------- KEEP: scene setup
u.setup_units_mm()
u.use_collection(COLL_NAME, clear=True)


# ---------------------------------------------------------------- local helper (utils_3d has no rounded polygon)
def rounded_polygon(corners, segs):
    """corners = [(x, y, r), ...] counter-clockwise; returns the outline with each corner replaced by an arc."""
    out = []
    n = len(corners)
    for i in range(n):
        ax, ay, _ = corners[(i - 1) % n]
        bx, by, r = corners[i]
        cx, cy, _ = corners[(i + 1) % n]
        v1 = (ax - bx, ay - by)
        v2 = (cx - bx, cy - by)
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        v1 = (v1[0] / l1, v1[1] / l1)
        v2 = (v2[0] / l2, v2[1] / l2)
        th = math.acos(v1[0] * v2[0] + v1[1] * v2[1])
        d = r / math.tan(th / 2)
        p1 = (bx + v1[0] * d, by + v1[1] * d)
        p2 = (bx + v2[0] * d, by + v2[1] * d)
        bis = (v1[0] + v2[0], v1[1] + v2[1])
        lb = math.hypot(*bis)
        cen = (bx + bis[0] / lb * r / math.sin(th / 2), by + bis[1] / lb * r / math.sin(th / 2))
        a1 = math.atan2(p1[1] - cen[1], p1[0] - cen[0])
        a2 = math.atan2(p2[1] - cen[1], p2[0] - cen[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi      # shortest signed sweep
        for k in range(segs + 1):
            a = a1 + da * k / segs
            out.append((cen[0] + r * math.cos(a), cen[1] + r * math.sin(a)))
    return out


# ---------------------------------------------------------------- PART: ChainScraper
Z_TOP = T_RIM if RIM else T_PLATE
outline = rounded_polygon([(-W_WIDE / 2, 0.0, R_WIDE), (W_WIDE / 2, 0.0, R_WIDE),
                           (W_TIP / 2, LEN, R_TIP), (-W_TIP / 2, LEN, R_TIP)], ARC_SEGS)
scraper = u.make_prism(OBJ_NAME, outline, 'Z', 0.0, Z_TOP)
u.round_edges(scraper, BED_CHAMFER, 'BOTTOM', segments=1)      # elephant-foot chamfer (1 segment = chamfer)

if RIM:
    # Pocket = everything above the plate that is NOT rim. Built oversize (no faces shared with the outline),
    # then the rim band and the rim ring are cut out of it, then it is cut out of the body.
    pocket = u.make_box("pocket", -2 * W_WIDE, 2 * W_WIDE, -10.0, LEN + 10.0, T_PLATE, Z_TOP + 1.0)
    ring = u.make_cylinder("rim_ring", HOLE_D / 2 + RIM_W, T_PLATE - 0.5, Z_TOP + 2.0, 0.0, HOLE_Y, CIRCLE_SEGS)
    u.boolean_diff_apply(pocket, ring)
    band = u.make_box("rim_band", -2 * W_WIDE, 2 * W_WIDE, -20.0, RIM_W, T_PLATE - 0.5, Z_TOP + 2.0)
    u.boolean_diff_apply(pocket, band)
    u.boolean_diff_apply(scraper, pocket)

# Finger hole, through
hole = u.make_cylinder("finger_hole", HOLE_D / 2, -1.0, Z_TOP + 1.0, 0.0, HOLE_Y, CIRCLE_SEGS)
u.boolean_diff_apply(scraper, hole)

# Tip slot: stadium, round end SLOT_L from the tip edge, open through the tip edge; the last
# SLOT_L - SLOT_NARROW_L mm before the tip edge are widened to SLOT_MOUTH_W (square step)
slot_w = SLOT_W + SLOT_ADJ
slot = u.make_slot("tip_slot", (0.0, LEN - SLOT_L + slot_w / 2), (0.0, LEN + 3.0), slot_w, -1.0, Z_TOP + 1.0)
u.boolean_diff_apply(scraper, slot)
y_step = LEN - SLOT_L + SLOT_NARROW_L
mouth = u.make_box("slot_mouth", -SLOT_MOUTH_W / 2, SLOT_MOUTH_W / 2, y_step, LEN + 3.0, -1.0, Z_TOP + 1.0)
u.boolean_diff_apply(scraper, mouth)
u.clean_for_stl(scraper)

# (single part modelled in its print pose: there is no LAYOUT setting)
u.drop_to_bed([scraper])

# ---------------------------------------------------------------- KEEP: visibility + report
coll = bpy.data.collections[COLL_NAME]
if HIDE_OTHER_COLLECTIONS:
    u.show_only_collection(COLL_NAME)
u.frame_all()                                           # no-op headless

print({"status": "ok", "collection": COLL_NAME, "object_count": len(coll.objects),
       "objects": sorted(o.name for o in coll.objects)})
u.print_report(min_wall=MIN_WALL, bed=BED, overhang_deg=OVERHANG_DEG)

if EXPORT:
    u.export_all(out_dir=u.script_dir("chain_pulley_scraper_build.py"), basename="chain_pulley_scraper",
                 blend=False, combined=False, per_part=True)
