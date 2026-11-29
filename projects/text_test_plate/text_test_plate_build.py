"""
Text test plate -- a small plate to check how printed text comes out in the slicer / on the printer:
embossed text (raised) on the upper half, engraved text (cut in) on the lower half.

Builds the plate with utils_3d (make_rounded_prism, emboss_text, engrave_text) and always writes
text_test_plate.stl next to this script. Run in Blender (Open > Run Script), or
    python run_blender.py projects/text_test_plate/text_test_plate_build.py
"""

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

# ---------------------------------------------------------------- SETTINGS
COLL_NAME = "TextTestPlate"
OBJ_NAME = "TextTestPlate"

PLATE_L = 70.0                 # X
PLATE_W = 30.0                 # Y
PLATE_T = 2.0                  # Z, 10 layers at 0.2
CORNER_R = 4.0

EMBOSS_TEXT = "TEXT 123"
EMBOSS_SIZE = 8.0              # font size (cap height is about 0.7 x this)
EMBOSS_H = 0.6                 # raised height, 3 layers
EMBOSS_Y = 7.0                 # text centre line

ENGRAVE_TEXT = "Abc 456"
ENGRAVE_SIZE = 8.0
ENGRAVE_D = 0.6                # depth, 3 layers
ENGRAVE_Y = -7.0

EXPORT = True                  # write text_test_plate.stl next to this script

# ---------------------------------------------------------------- KEEP: scene setup
u.setup_units_mm()
u.use_collection(COLL_NAME, clear=True)

# ---------------------------------------------------------------- PART
hx, hy, r = PLATE_L / 2, PLATE_W / 2, CORNER_R
plate = u.make_rounded_prism(OBJ_NAME, [(-hx, -hy, r), (hx, -hy, r), (hx, hy, r), (-hx, hy, r)],
                             'Z', 0.0, PLATE_T, segs=12)
u.emboss_text(plate, EMBOSS_TEXT, 0.0, EMBOSS_Y, PLATE_T, size=EMBOSS_SIZE, height=EMBOSS_H)
u.engrave_text(plate, ENGRAVE_TEXT, 0.0, ENGRAVE_Y, PLATE_T, size=ENGRAVE_SIZE, depth=ENGRAVE_D)
u.clean_for_stl(plate)
u.drop_to_bed([plate])

# ---------------------------------------------------------------- KEEP: visibility + report
u.show_only_collection(COLL_NAME)
u.frame_all()
u.print_report([plate], min_wall=0.8, bed=(220, 220, 250), overhang_deg=45)

if EXPORT:
    path = os.path.join(u.script_dir("text_test_plate_build.py"), "text_test_plate.stl")
    u.export_stl(path, [plate])
    print("STL ->", path)
