"""
Regression test for utils_3d.py -- run after ANY change to the library.

Builds a fixed set of small objects that exercises every section of utils_3d (primitives, rounding,
Booleans, features, transforms, inspection, export, screws, threads, snaps, vents, text, print
checks) and compares what comes out -- per object: volume, bounding box, vertex/face counts,
watertight; plus the return values of the non-mesh helpers -- against tests/utils_baseline.json.

    python run_blender.py tests/regress_utils.py              # compare against the baseline
    python run_blender.py tests/regress_utils.py -- --update  # (re)write the baseline
    python run_blender.py tests/regress_utils.py -- --only threads,text   # some cases only
    UTILS_3D_DIR=<folder> python run_blender.py tests/regress_utils.py    # test another copy

Exit status 0 = everything matches, 1 = differences or errors (each one is listed).
A difference is not always a bug: if a change to the library is intended (a new default, finer
tessellation), check the listed values, then re-run with --update and commit the new baseline with
the change. Exact-Boolean results can differ slightly between Blender versions; the baseline records
the Blender version it was made with and the run warns when it differs.
"""

import json
import math
import os
import shutil
import sys
import tempfile
import traceback
import zipfile

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # library root: utils_3d.py lives here
BASELINE = os.path.join(HERE, "utils_baseline.json")
# UTILS_3D_DIR (environment) tests another copy of the library against the same baseline,
# e.g. an edited copy or a future split package
sys.path.insert(0, os.environ.get("UTILS_3D_DIR") or ROOT)
import utils_3d as u                             # noqa: E402

ABS_TOL = 1e-3                                   # float comparison: |a - b| <= ABS_TOL + REL_TOL * |b|
REL_TOL = 1e-4
ROUND = 4                                        # floats are stored rounded to this many decimals


# ---------------------------------------------------------------- measuring
def mesh(obj):
    """Fingerprint of one mesh object (world space)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    vol = abs(bm.calc_volume())
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    nonman = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    nv, nf = len(bm.verts), len(bm.faces)
    bm.free()
    mn, mx = u.group_bbox([obj])
    return {"volume": vol, "bbox_min": list(mn), "bbox_max": list(mx), "verts": nv, "faces": nf,
            "open_edges": boundary, "nonmanifold_edges": nonman, "modifiers": len(obj.modifiers)}


def norm(v):
    """JSON-friendly, rounded copy of a result."""
    if isinstance(v, bpy.types.Object):
        return norm(mesh(v))
    if isinstance(v, bool) or v is None or isinstance(v, (int, str)):
        return v
    if isinstance(v, float):
        return None if math.isinf(v) or math.isnan(v) else round(v, ROUND)
    if isinstance(v, Vector):
        return [round(c, ROUND) for c in v]
    if isinstance(v, dict):
        return {str(k): norm(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [norm(x) for x in v]
    return repr(v)


def stl_info(path):
    """Triangle count of a binary STL (and its file name)."""
    with open(path, "rb") as f:
        f.seek(80)
        n = int.from_bytes(f.read(4), "little")
    return {"file": os.path.basename(path), "tris": n}


# ---------------------------------------------------------------- cases (one per library area)
# Each case returns a dict {label: value}; objects are fingerprinted, other values stored as-is.
# Object names carry the case prefix so they never collide between cases.

def case_scene(p):
    u.setup_units_mm()
    us = bpy.context.scene.unit_settings
    child = u.use_collection(p + "child", clear=True, parent=p + "coll")
    a = u.make_box(p + "A", 0, 1, 0, 1, 0, 1)
    n1 = u.unique_name(p + "A")
    u.delete_object(a)
    return {"units": [us.system, round(us.scale_length, 6), us.length_unit],
            "child_parent_ok": child.name in [c.name for c in bpy.data.collections[p + "coll"].children],
            "unique_name_taken": n1 != p + "A", "deleted": (p + "A") not in bpy.data.objects}


def case_primitives(p):
    stad = u.stadium_profile((0, 0), (10, 0), 4, arc_segments=8)
    rp = u.rounded_polygon([(-20, 0, 6), (20, 0, 6), (6, 55, 2), (-6, 55, 0)], segs=6)
    return {
        "box": u.make_box(p + "box", -5, 5, -3, 3, 0, 4),
        "box_centered": u.make_box_centered(p + "boxc", (1, 2, 3), (4, 5, 6)),
        "frustum": u.make_frustum_between(p + "fru", 3, 1, (0, 0, 0), (5, 5, 5), verts=24),
        "cyl_between": u.make_cylinder_between(p + "cylb", 2, (0, 0, 0), (0, 10, 0), verts=24),
        "cylinder": u.make_cylinder(p + "cyl", 3, 0, 7, 1, 2, verts=40),
        "cone": u.make_cone(p + "cone", 4, 1, 0, 6, verts=32),
        "stadium_pts": [len(stad), stad[0], stad[-1]],
        "rounded_polygon_pts": [len(rp), rp[0], rp[-1]],
        "prism_x": u.make_prism(p + "prx", [(0, 0), (6, 0), (3, 5)], 'X', -2, 2),
        "rounded_prism": u.make_rounded_prism(p + "rpr", [(-20, 0, 6), (20, 0, 6), (6, 55, 2), (-6, 55, 2)], 'Z', 0, 2.2),
        "slot": u.make_slot(p + "slot", (0, 0), (8, 3), 2.5, 0, 3),
        "revolved": u.make_revolved(p + "rev", [(0, 0), (1.6, 0), (1.6, 2), (3.2, 3.6), (3.2, 5), (0, 5)]),
        "revolved_ring": u.make_revolved_ring(p + "ring", [(4, 0), (6, 0), (6, 5), (5, 6), (4, 5)]),
    }


def case_modifiers(p):
    b1 = u.make_box(p + "bevel", 0, 10, 0, 10, 0, 10)
    u.apply_bevel(b1, 1.0, 3)
    b2 = u.make_box(p + "round", 0, 20, 0, 10, 0, 6)
    u.round_edges(b2, 2.0, 'VERTICAL', 6)
    b3 = u.make_box(p + "multi", 0, 20, 0, 10, 0, 6)
    u.round_edges_multi(b3, [(3, 'VERTICAL', 6), (1, 'TOP', 3)])
    b4 = u.make_rounded_box(p + "rbox", 0, 12, 0, 8, 0, 5, 1.5, 'ALL', 4)
    d = u.make_box(p + "diff", 0, 10, 0, 10, 0, 10)
    u.boolean_diff_apply(d, u.make_cylinder(p + "dc", 3, -1, 11, 5, 5))
    un = u.make_box(p + "union", 0, 10, 0, 10, 0, 10)
    u.boolean_union_apply(un, u.make_cylinder(p + "uc", 3, 5, 15, 5, 5))
    it = u.make_box(p + "inter", 0, 10, 0, 10, 0, 10)
    u.boolean_intersect_apply(it, u.make_cylinder(p + "ic", 6, -1, 11, 5, 5, verts=48))
    c1 = u.make_box(p + "cutA", 0, 10, 0, 10, 0, 5)
    c2 = u.make_box(p + "cutB", 12, 22, 0, 10, 0, 5)
    u.cut_objects([c1, c2], u.make_box(p + "cutter", 5, 17, 3, 7, -1, 6))
    f1 = u.make_box(p + "fa", 0, 10, 0, 10, 0, 3)
    f2 = u.make_cylinder(p + "fb", 2, 2.9, 8, 5, 5)
    fused = u.fuse_copies([f1, f2], p + "fused")
    arr = u.make_box(p + "array", 0, 2, 0, 2, 0, 2)
    u.apply_array(arr, 3, (3.0, 0.0, 0.0))
    sol = u.make_box(p + "solid", 0, 10, 0, 10, 0, 10)
    u.apply_solidify(sol, 1.0)
    return {"bevel": b1, "round_edges": b2, "round_multi": b3, "rounded_box": b4, "diff": d, "union": un,
            "intersect": it, "cut_objects": [c1, c2], "fuse_copies": fused, "fuse_sources_kept": [f1, f2],
            "array": arr, "solidify": sol}


def case_features(p):
    bore = u.make_bore_cutter(p + "bore", 1.5, 0, 8, x=2, y=3)
    blind = u.make_boss(p + "blind", 0, 0, 2, 12, outer_r=3, bore_r=1.6)
    through = u.make_boss(p + "through", 10, 0, 2, 12, outer_r=3, bore_r=1.6, bore='through')
    hb = u.make_hollow_box(p + "hbox", -20, 20, -30, 30, 0, 15, wall=2, open_face="+Z", bevel=0.6)
    hb2 = u.make_hollow_box(p + "hbox2", -20, 20, -30, 30, 0, 15, wall=2, open_face="-Z", floor=3,
                            bevel=[(5, 'VERTICAL', 6), (1, 'TOP', 3)], inner_radius=3)
    plate = u.make_box(p + "plate", 0, 60, 0, 40, 0, 3)
    u.cut_cylinders(plate, [(5, 5), (55, 5)], 1.6, -1, 4)
    u.cut_boxes(plate, [(20, 30, 10, 20, -1, 4)])
    u.cut_slots(plate, [((40, 25), (50, 25))], 3, -1, 4)
    csk = u.make_countersink_cutter(p + "csk", 0, 0, 5, 1.7, 3.2, 1.5, 4)
    cbo = u.make_counterbore_cutter(p + "cbo", 0, 0, 5, 1.7, 3.0, 2.0, 4)
    wire = u.make_wire_cutter(p + "wire", 2.5, -5, 5, 3)
    sups = u.add_pcb_supports([(0, 0), (20, 0)], 0, 5, prefix=p + "sup")
    lip = u.make_lid_lip(p + "lip", -20, 20, -30, 30, 15, 17, lip_t=1.2, corner_r=3)
    wallp = u.make_box(p + "notch", 0, 2, -10, 10, 0, 15)
    u.cut_finger_notch(wallp, (-1, 0), (3, 0), 16, 6, 15)
    return {"bore_cutter": bore, "boss_blind": blind, "boss_through": through, "hollow_box": hb,
            "hollow_box_multi": hb2, "plate_cuts": plate, "countersink": csk, "counterbore": cbo,
            "wire_cutter": wire, "pcb_supports": list(sups), "lid_lip": lip, "finger_notch": wallp,
            "chord_radius": u.chord_radius(16, 6)}


def case_layout(p):
    return {"grid": u.grid_positions(3, 2, 10, 8), "linear": u.linear_positions(4, 5, (1, 2), (1, 0)),
            "polar": u.polar_positions(6, 10, (0, 0), 15), "mirror": u.mirror_positions([(3, 4), (5, 0)], True, True)}


def case_transforms(p):
    a = u.make_box(p + "a", 0, 4, 0, 2, 0, 1)
    b = u.make_box(p + "b", 5, 6, 0, 3, 2, 5)
    u.translate_objects([a, b], (1, 2, 3))
    u.rotate_objects([a, b], 'Z', 30, pivot=(0, 0, 0))
    u.flip_objects([a, b], 'X', pivot=(0, 0, 5))
    bb = u.group_bbox([a, b])
    c = u.group_bbox_center([a, b])
    u.drop_to_bed([a, b])
    g1 = [u.make_box(p + "g1", 0, 10, 0, 10, 0, 2)]
    g2 = [u.make_box(p + "g2", 0, 5, 0, 20, 0, 4)]
    u.arrange_in_row([g1, g2], gap=7.0)
    dup = u.duplicate_object(g2[0], p + "dup", offset=(0, 30, 0))
    j1 = u.make_box(p + "j1", 0, 1, 0, 1, 0, 1)
    j2 = u.make_box(p + "j2", 3, 4, 0, 1, 0, 1)
    joined = u.join_objects([j1, j2], p + "joined")
    return {"bbox": bb, "center": c, "a": a, "b": b, "row": [g1[0], g2[0]], "dup": dup, "joined": joined}


def case_inspection(p):
    good = u.make_box(p + "good", 0, 10, 0, 10, 0, 10)
    bad = u.make_box(p + "open", 0, 10, 0, 10, 0, 10)
    bm = bmesh.new()
    bm.from_mesh(bad.data)
    bm.faces.ensure_lookup_table()
    bm.faces.remove(bm.faces[0])
    bm.to_mesh(bad.data)
    bm.free()
    rows = u.print_report([good, bad], min_wall=0.9, bed=(220, 220, 250), overhang_deg=45)
    return {"manifold_good": u.check_manifold(good), "manifold_open": u.check_manifold(bad),
            "report_rows": rows}


def case_export(p):
    tmp = tempfile.mkdtemp(prefix="u3d_regress_")
    try:
        a = u.make_box(p + "a", 0, 10, 0, 10, 0, 10)
        b = u.make_cylinder(p + "b", 4, 0, 8, 20, 0, verts=24)
        fused = u.make_box(p + "c", 0, 10, 0, 10, 0, 10)
        u.boolean_union_apply(fused, u.make_box(p + "cu", 5, 15, 5, 15, 5, 15))
        u.clean_for_stl(fused)
        one = u.export_stl(os.path.join(tmp, "one.stl"), [a, b])
        per = u.export_stl_per_object(os.path.join(tmp, "per"), [a, b, fused])
        tmf = u.export_3mf(os.path.join(tmp, "x.3mf"), [a, b])
        with zipfile.ZipFile(tmf) as z:
            model = z.read("3D/3dmodel.model").decode("utf8")
            names = sorted(z.namelist())
        blend = u.save_blend(os.path.join(tmp, "copy.blend"), copy=True)
        res = u.export_all(out_dir=os.path.join(tmp, "all"), basename="m", objs=[a, b], blend=False)
        return {"clean_for_stl": fused, "stl_combined": stl_info(one), "stl_per_object": [stl_info(x) for x in per],
                "3mf_files": names, "3mf_counts": [model.count("<vertex "), model.count("<triangle "), model.count("<object ")],
                "blend_copy_written": os.path.isfile(blend), "export_all_keys": sorted(res),
                "export_all_parts": sorted(os.path.basename(x) for x in res["parts"]),
                "safe_filename": u.safe_filename("Part 1/2: lid*")}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def case_hardware(p):
    P = u.Params(width=57.5, wall=2.5)
    P.height = 15
    return {"tol": [u.TOL_PRESS, u.TOL_SNUG, u.TOL_SLIDE, u.TOL_LOOSE], "screws": u.SCREWS, "beds": u.BEDS,
            "screw_spec_M3": u.screw_spec("M3"), "clearance": u.clearance(3.0), "params": dict(P), "params_attr": P.height}


def case_screws(p):
    out = {}
    for kind in ("pilot", "insert", "clearance"):
        out["boss_" + kind] = u.make_screw_boss(p + "boss_" + kind, 0, 0, 0, 12, screw="M3", kind=kind)
    for style in ("clearance", "countersink", "counterbore"):
        out["hole_" + style] = u.make_screw_hole_cutter(p + "hole_" + style, 0, 0, 10, "M3", style)
    out["nut_trap"] = u.make_nut_trap_cutter(p + "nut", 0, 0, 2, "M3")
    out["nut_trap_slide"] = u.make_nut_trap_cutter(p + "nuts", 0, 0, 2, "M3", slide_len=6, slide_angle_deg=90)
    out["magnet"] = u.make_magnet_pocket_cutter(p + "mag", 0, 0, 1, 6, 2)
    return out


def case_threads(p):
    spec = u.thread_spec("M10x1", internal=True)
    rad = u.thread_radii(0.3, 4.5, 5.0, 1.0, form="iso", segments=12)
    rad2 = u.thread_radii(0.3, 4.5, 5.0, 1.0, form="round", segments=12, starts=2, left=True)
    steps = u.thread_z_steps(0, 3, 1.0, 8)
    tube = u.make_threaded_tube(p + "tube", -5, 1.05, outer=dict(u.thread_spec("M12", clearance=0.1), leadin=1.0),
                                inner=[dict(u.thread_spec("M8", internal=True), z1=-1.0), dict(r=3.2)])
    n = 24
    ring = u.make_ring_tube(p + "ring", [(0, [6.0] * n), (4, [6.0] * n)], [(1, [4.0] * n), (4, [4.0] * n)])
    return {"spec_M10x1_int": spec, "spec_M8": u.thread_spec("M8"), "spec_G9": u.thread_spec("G9_shade") if "G9_shade" in u.THREADS else None,
            "form_round": [u.thread_form_round(t) for t in (0, 0.25, 0.5)], "form_iso": [u.thread_form_iso(t) for t in (0, 0.25, 0.5)],
            "radii_iso": rad, "radii_round_2start_left": rad2, "z_steps": steps, "threaded_tube": tube, "ring_tube": ring}


def case_snaps_vents(p):
    h1 = u.make_snap_hook(p + "hook", 0, 0, 0)
    h2 = u.make_snap_hook(p + "hook2", 0, 0, 0, direction="-Y", hanging=True, pointed=True, angle_deg=10)
    catch = u.make_snap_catch_cutter(p + "catch", 0, 0, 5)
    v = u.make_box(p + "vent", 0, 40, 0, 30, 0, 2)
    u.cut_vent_slots(v, (20, 15), 5, 20, 2, 4, -1, 3, along='Y')
    hx = u.make_box(p + "hex", 0, 40, 0, 30, 0, 2)
    u.cut_hex_vents(hx, 4, 3, 4, -1, 3, center=(20, 15))
    pxz = u.make_prism_xz(p + "pxz", [(0, 0), (5, 0), (0, 4)], -2, 2)
    return {"hook": h1, "hook_hanging_pointed": h2, "catch": catch, "vent_slots": v, "hex_vents": hx, "prism_xz": pxz}


def case_text(p):
    t = u.make_text(p + "txt", "AB 12", size=5, depth=1, x=0, y=0, z=0)
    plate = u.make_box(p + "eng", -20, 20, -10, 10, 0, 3)
    u.engrave_text(plate, "UP", 0, 0, 3, size=6, depth=0.6)
    plate2 = u.make_box(p + "emb", -20, 20, -10, 10, 0, 3)
    u.emboss_text(plate2, "UP", 0, 0, 3, size=6, height=0.6)
    return {"text": t, "engraved": plate, "embossed": plate2}


def case_checks(p):
    plate = u.make_box(p + "plate", 0, 30, 0, 20, 0, 1.2)
    shelf = u.make_box(p + "shelf", 0, 10, 0, 10, 0, 10)
    u.boolean_union_apply(shelf, u.make_box(p + "arm", 0, 20, 0, 10, 8, 10))
    wall, _where = u.min_wall_thickness(plate)
    fit = u.check_bed_fit([plate, shelf], bed="ender3")
    big = u.make_box(p + "big", 0, 300, 0, 10, 0, 10)
    nofit = u.check_bed_fit([big], bed=(220, 220, 250))
    a, b = u.split_object(big, 'X', 150, pin_positions=[(5, 5)], pin_r=2, pin_len=5)
    fx = u.make_box(p + "fixed", 0, 10, 0, 10, 0, 10)
    mv = u.make_box(p + "moving", 9, 19, 0, 10, 0, 10)
    ov = u.overlap_volume(fx, mv)
    offs = u.overlap_at_offsets(fx, mv, [(0, 0, 0), (1, 0, 0), (-2, 0, 0)])
    rots = u.overlap_at_rotations(fx, mv, 'Z', [0, 45, 90], (19, 0, 0))
    finds = u.find_overlaps([fx, mv, plate])
    tilted = u.make_box(p + "tilted", 0, 20, 0, 10, 0, 2)
    u.rotate_objects([tilted], 'X', 90, pivot=(0, 0, 0))
    orient = u.orient_flat_face_down([tilted])
    return {"min_wall_plate": wall, "overhang_shelf": u.overhang_report(shelf, 45), "bed_fit": fit,
            "bed_nofit": nofit, "split_A": a, "split_B": b, "overlap": ov, "overlap_offsets": offs,
            "overlap_rotations": rots, "find_overlaps": finds, "orient": orient, "oriented": tilted}


CASES = [("scene", case_scene), ("primitives", case_primitives), ("modifiers", case_modifiers),
         ("features", case_features), ("layout", case_layout), ("transforms", case_transforms),
         ("inspection", case_inspection), ("export", case_export), ("hardware", case_hardware),
         ("screws", case_screws), ("threads", case_threads), ("snaps_vents", case_snaps_vents),
         ("text", case_text), ("checks", case_checks)]


# ---------------------------------------------------------------- compare
def diff(path, got, exp, out):
    if isinstance(exp, dict) and isinstance(got, dict):
        for k in sorted(set(exp) | set(got)):
            if k not in got:
                out.append(f"{path}.{k}: missing (baseline {exp[k]!r})")
            elif k not in exp:
                out.append(f"{path}.{k}: new value {got[k]!r} (not in baseline)")
            else:
                diff(f"{path}.{k}", got[k], exp[k], out)
    elif isinstance(exp, list) and isinstance(got, list):
        if len(exp) != len(got):
            out.append(f"{path}: length {len(got)} != baseline {len(exp)}")
        for i, (g, e) in enumerate(zip(got, exp)):
            diff(f"{path}[{i}]", g, e, out)
    elif isinstance(exp, float) and isinstance(got, (int, float)) and not isinstance(got, bool):
        if abs(got - exp) > ABS_TOL + REL_TOL * abs(exp):
            out.append(f"{path}: {got} != baseline {exp}")
    elif got != exp:
        out.append(f"{path}: {got!r} != baseline {exp!r}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    update = "--update" in argv
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    results, errors = {}, []
    for name, fn in CASES:
        if only and name not in only:
            continue
        u.use_collection("RT_" + name, clear=True)
        try:
            results[name] = norm(fn("rt_" + name[:4] + "_"))
            print(f"[ran ] {name}")
        except Exception:
            errors.append(name)
            results[name] = "ERROR: " + traceback.format_exc().strip().splitlines()[-1]
            print(f"[ERR ] {name}\n{traceback.format_exc()}")
    print("utils_3d:", u.__file__)
    meta = {"blender": bpy.app.version_string, "utils_3d_version": getattr(u, "__version__", "?")}

    if update:
        if errors:
            print(f"NOT writing the baseline: {len(errors)} case(s) raised an error: {', '.join(errors)}")
            sys.exit(1)
        data = {"meta": meta, "cases": results}
        if only and os.path.isfile(BASELINE):          # partial update keeps the other cases
            old = json.load(open(BASELINE, encoding="utf8"))
            old["cases"].update(results)
            old["meta"] = meta
            data = old
        with open(BASELINE, "w", encoding="utf8", newline="\n") as f:
            json.dump(data, f, indent=1, sort_keys=True)
        print(f"BASELINE written: {BASELINE} ({len(data['cases'])} cases)")
        return

    if not os.path.isfile(BASELINE):
        print("no baseline yet: run with -- --update first")
        sys.exit(1)
    base = json.load(open(BASELINE, encoding="utf8"))
    if base["meta"].get("blender") != meta["blender"]:
        print(f"[WARN] baseline made with Blender {base['meta'].get('blender')}, running {meta['blender']}: "
              "small Boolean differences are possible")
    problems = []
    for name, got in results.items():
        if name not in base["cases"]:
            problems.append(f"{name}: not in the baseline (run --update)")
            continue
        diff(name, got, base["cases"][name], problems)
    for p in problems:
        print("[DIFF]", p)
    print(f"REGRESS: {len(results)} cases, {len(problems)} difference(s), {len(errors)} error(s)")
    sys.exit(1 if problems or errors else 0)


main()
