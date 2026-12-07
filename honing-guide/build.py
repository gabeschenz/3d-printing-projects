"""Build, check and export the knife honing guide.

    python build.py              # checks + STL + STEP + viewer + renders + PARTS.md
    python build.py --no-render  # skip the renders and animation

Checks:
  - every printed part is one valid solid that fits the bed;
  - nothing in the guide overlaps the knife or another part, for every belly step;
  - resting on the board, for every foot bar, both sides of the blade, every
    belly step and both sides of the plate: the balls and the edge touch the
    board and plate, nothing else does, and the bevel angle measured from the
    placed parts is the foot bar's angle;
  - the balls land on the rail, not on the plate or off the end;
  - the edge stop holds the jaws and stops the edge at the right place;
  - how much the angle moves with blade thickness and with the plate
    standing proud of the board, and how deep the belly facets are.

Outputs, relative to this file:
    stl/<part>.stl            printed parts in print orientation
    step/assembly.step        the assembly
    viewer/parts.json, viewer/index.html
    docs/*.png, pull-apart.gif
    PARTS.md
"""

from __future__ import annotations

import argparse
import base64
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from build123d import Color, Compound, Pos, export_step, export_stl

import model

HERE = Path(__file__).parent
PLA_DENSITY = 1.24
SOLID_FRACTION = 0.5
ANGLE_TOL = 0.02         # degrees
TOUCH_TOL = 0.02         # mm


def print_oriented(part):
    s = part.print_rot * part.solid
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s


def check_parts(parts):
    ok, rows = True, []
    limit = (model.BED_X - 2 * model.BED_MARGIN, model.BED_Y - 2 * model.BED_MARGIN)
    for p in parts:
        if not p.printed:
            continue
        s = print_oriented(p)
        bb = s.bounding_box()
        size = (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z)
        problems = []
        if not s.is_valid:
            problems.append("invalid solid")
        if len(s.solids()) != 1:
            problems.append(f"{len(s.solids())} solids")
        fits = (size[0] <= limit[0] and size[1] <= limit[1]) or (size[1] <= limit[0] and size[0] <= limit[1])
        if not fits or size[2] > model.BED_Z - 20:
            problems.append("does not fit the bed")
        ok &= not problems
        rows.append((p, size, s.volume / 1000.0, problems))
    return ok, rows


def _solids(parts, locs, skip=()):
    out = []
    for p in parts:
        if p.name in skip:
            continue
        for i, loc in enumerate(p.place(locs)):
            s = loc * p.solid
            out.append((p.name if p.qty == 1 else f"{p.name}[{i}]", p.group, s, s.bounding_box()))
    return out


def _overlap(a, ba, b, bb, tol=1.0):
    if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
            or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
        return 0.0
    common = a & b
    vol = getattr(common, "volume", 0.0) if common is not None else 0.0
    return vol if vol > tol else 0.0


# The edge touches the plate by design; the model knife has a thin edge slab
# that the check of the edge points below covers instead.
EXPECTED_CONTACT = {frozenset(("knife", "plate"))}


def clashes(parts, locs, only_between=None, skip=()):
    found = []
    for (na, ga, a, ba), (nb, gb, b, bb) in itertools.combinations(_solids(parts, locs, skip), 2):
        if frozenset((na.split("[")[0], nb.split("[")[0])) in EXPECTED_CONTACT:
            continue
        if only_between and not ((ga, gb) == only_between or (gb, ga) == only_between):
            continue
        vol = _overlap(a, ba, b, bb)
        if vol:
            found.append((na, nb, vol))
    return found


def _edge_world(alpha, locs):
    """World points along the edge for a belly step."""
    car = locs["carrier"]
    return [(car * Pos(x, u, 0)).position for x, u in model.placed_edge(alpha, 300)]


def _heel_world_x(alpha, locs):
    hx, hu = model.placed_edge(alpha, 300)[0]
    return (locs["carrier"] * Pos(hx, hu, 0)).position.X


def positions(angle, alpha, side, y):
    """Where to test the guide on the board for one setting.

    With the handle low (the straight part and the first belly steps) the
    heel has to be at the end of the board so the handle can hang past it;
    with the handle raised the guide can be anywhere.  Both are tried.
    """
    half = model.PLATE_L / 2
    sign = 1 if side == "A" else -1             # side B is turned over, so the tip points to -X
    trial, _ = model.pose(angle, alpha, side, (0, y))
    heel_x = _heel_world_x(alpha, trial)
    end = (-sign * (half + 3.0)) - heel_x      # move so the heel is 3 mm past the board end
    return [("centre", 0.0), ("heel past the end", end)]


def resting_check(parts_for, angles):
    """Rest the guide on the board for every setting.  Returns (problems, cases, notes)."""
    problems, cases, used = [], 0, {}
    board_parts = None
    for angle in angles:
        parts = parts_for(angle)
        by = {p.name: p for p in parts}
        for alpha in model.BELLY_STEPS:
            for name in ("knife", "knife_handle"):
                by[name].local = [model.knife_in_carrier(alpha)]
            for side in ("A", "B"):
                for y in (5.0, model.PLATE_W - 5.0):
                    cases += 1
                    tried = []
                    for label, x in positions(angle, alpha, side, y):
                        locs, phi = model.pose(angle, alpha, side, (x, y))
                        why = _rest_problems(parts, by, locs, phi, angle, alpha)
                        if not why:
                            used.setdefault((alpha, angle), set()).add(label)
                            break
                        tried.append(f"{label}: {why}")
                    else:
                        problems.append((angle, alpha, side, y, "; ".join(tried)))
    return problems, cases, used


def _rest_problems(parts, by, locs, phi, angle, alpha):
    why = []
    # Measured angle: between the blade's plane (carrier V axis) and the board.
    car = locs["carrier"]
    normal = (car * Pos(0, 0, 1)).position - (car * Pos(0, 0, 0)).position
    measured = math.degrees(math.acos(abs(normal.Z) / normal.length))
    if abs(measured - angle) > ANGLE_TOL:
        why.append(f"angle {measured:.3f}")
    # The touching edge point and the down-side balls sit on Z=0; the rest of the edge is above it.
    zs = [p.Z for p in _edge_world(alpha, locs)]
    if abs(min(zs)) > TOUCH_TOL:
        why.append(f"edge {min(zs):+.3f} mm off the plate")
    edge_y = [p.Y for p in _edge_world(alpha, locs) if p.Z < 0.05]
    if not all(0 < y < model.PLATE_W for y in edge_y):
        why.append("edge off the plate")
    balls = [loc * by["ball"].solid for loc in by["ball"].place(locs)]
    down = sorted(balls, key=lambda b: b.bounding_box().min.Z)[:2]
    for b in down:
        bb = b.bounding_box()
        if abs(bb.min.Z) > TOUCH_TOL:
            why.append(f"ball {bb.min.Z:+.3f} mm off the board")
        cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        if not (model.RAIL_Y0 + 2 < cy < model.BOARD_Y1 - 2 and abs(cx) < model.PLATE_L / 2 - 2):
            why.append("ball off the rail")
    # Nothing else may reach into the board or the plate.
    for a, b, vol in clashes(parts, locs, only_between=("board", "carrier")):
        if "ball" in (a.split("[")[0], b.split("[")[0]):
            continue
        why.append(f"{a} / {b} {vol:.0f} mm3")
    return ", ".join(why)


def carrier_check(parts):
    """Knife against the guide for every belly step, in the carrier frame."""
    by = {p.name: p for p in parts}
    locs = {"board": model.Location(), "carrier": model.Location()}
    found = []
    skip = tuple(p.name for p in parts if p.group == "board")
    for alpha in model.BELLY_STEPS:
        for name in ("knife", "knife_handle"):
            by[name].local = [model.knife_in_carrier(alpha)]
        for a, b, vol in clashes(parts, locs, skip=skip):
            if {a, b} == {"knife", "knife_handle"}:
                continue
            found.append((alpha, f"{a} / {b}: {vol:.1f} mm3"))
    for name in ("knife", "knife_handle"):
        by[name].local = [model.knife_in_carrier(0.0)]
    return found


def clamped_area(alpha):
    """Area of blade between the jaws for a belly step, in mm2."""
    k = model.knife_in_carrier(alpha) * model.knife()
    section = k & model.box(-model.JAW_HALF_X, model.JAW_HALF_X, model.JAW_U0, model.JAW_U1, -0.5, 0.5)
    return sum(s.volume for s in section.solids())     # a 1 mm slab, so volume in mm3 is area in mm2


def edge_stop_check(parts):
    """With the edge stop in place, nothing overlaps, and the jaw and edge touch it."""
    by = {p.name: p for p in parts}
    stop = model.edge_stop()
    problems = []
    locs = {"board": model.Location(), "carrier": model.Location()}
    for alpha in model.BELLY_STEPS:
        for name in ("knife", "knife_handle"):
            by[name].local = [model.knife_in_carrier(alpha)]
        for p in parts:
            if p.group != "carrier":
                continue
            for loc in p.place(locs):
                s = loc * p.solid
                if _overlap(stop, stop.bounding_box(), s, s.bounding_box()):
                    problems.append(f"belly step {alpha:g}: edge stop / {p.name}")
    for name in ("knife", "knife_handle"):
        by[name].local = [model.knife_in_carrier(0.0)]
    jaw = model.jaw_locations()[1] * model.jaw()
    if stop.distance_to(jaw) > TOUCH_TOL:
        problems.append("the jaw does not sit on the edge stop")
    return problems


def sensitivity():
    """How far the angle moves with blade thickness and with a proud plate."""
    rows = []
    for a in model.FOOT_ANGLES:
        vb = model.ball_center_v(a)
        thick = [model.resting_angle(model.BALL_U, vb - (t - model.BLADE_T) / 2) for t in (1.5, 3.0)]
        r = math.hypot(model.BALL_U, vb)
        beta = math.atan2(vb, model.BALL_U)
        proud = [math.degrees(math.asin((model.BALL_R - e) / r) - beta) for e in (0.2,)]
        rows.append((a, thick[0], thick[1], proud[0]))
    return rows


def facet_depth():
    """Deepest point between neighbouring belly steps, below where the two facets meet."""
    pts = model.edge_points(2000)
    worst = 0.0
    steps = model.BELLY_STEPS
    for a0, a1 in zip(steps, steps[1:]):
        lines = []
        for a in (a0, a1):
            xc = model.contact_x(a)
            lines.append((xc, model.edge_w(xc), math.radians(a)))
        x0, x1 = lines[0][0], lines[1][0]
        for x, w in pts:
            if x0 <= x <= x1:
                d = min((w - (wc + math.tan(t) * (x - xc))) * math.cos(t) for xc, wc, t in lines)
                worst = max(worst, d)
    return worst


# --------------------------------------------------------------------------
# Exports (as in the sharpener project)
# --------------------------------------------------------------------------


def export_stls(printed):
    out = HERE / "stl"
    out.mkdir(exist_ok=True)
    wanted = {f"{p.name}.stl" for p in printed}
    for stale in out.glob("*.stl"):
        if stale.name not in wanted:
            stale.unlink()
    for p in printed:
        export_stl(print_oriented(p), str(out / f"{p.name}.stl"), tolerance=0.02, angular_tolerance=0.15)


def assembly_compound(parts):
    children = []
    for p in parts:
        for i, loc in enumerate(p.placements):
            s = loc * p.solid
            s.label = p.name if p.qty == 1 else f"{p.name}_{i + 1}"
            s.color = Color(*p.color)
            children.append(s)
    return Compound(label="honing_guide", children=children)


def _mesh_payload(solid, crease_deg=32.0):
    verts, tris = solid.tessellate(0.12, 0.3)
    v = np.array([(p.X, p.Y, p.Z) for p in verts], dtype=np.float64)
    t = np.array(tris, dtype=np.int64)
    corners = v[t]
    fn = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    area = np.linalg.norm(fn, axis=1, keepdims=True)
    keep = area[:, 0] > 1e-9
    t, corners, fn, area = t[keep], corners[keep], fn[keep], area[keep]
    unit = fn / area
    faces_at = {}
    for fi, tri in enumerate(t):
        for vi in tri:
            faces_at.setdefault(int(vi), []).append(fi)
    cos_crease = np.cos(np.radians(crease_deg))
    normals = np.zeros_like(corners)
    for fi, tri in enumerate(t):
        for ci, vi in enumerate(tri):
            near = [fj for fj in faces_at[int(vi)] if unit[fi] @ unit[fj] >= cos_crease]
            n = fn[near].sum(axis=0)
            normals[fi, ci] = n / max(np.linalg.norm(n), 1e-12)
    lo, hi = v.min(axis=0), v.max(axis=0)
    scale = float(max((hi - lo).max(), 1e-6)) / 65535.0
    qpos = np.round((corners.reshape(-1, 3) - lo) / scale).astype(np.uint16)
    qnrm = np.round(normals.reshape(-1, 3) * 127).astype(np.int8)
    packed = np.concatenate([qpos.view(np.uint8).reshape(-1, 6), qnrm.view(np.uint8).reshape(-1, 3)], axis=1)
    uniq, inverse = np.unique(packed, axis=0, return_inverse=True)
    pos = np.ascontiguousarray(uniq[:, :6]).view(np.uint16).reshape(-1, 3)
    nrm = np.ascontiguousarray(uniq[:, 6:]).view(np.int8).reshape(-1, 3)
    idx = inverse.reshape(-1).astype(np.uint32)
    b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    return {"origin": [round(float(x), 4) for x in lo], "scale": scale, "triangles": int(len(t)),
            "pos": b64(pos), "nrm": b64(nrm), "idx": b64(idx)}


def _matrix(loc):
    trsf = loc.wrapped.Transformation()
    return [[round(trsf.Value(r, c), 6) for c in range(1, 5)] for r in range(1, 4)]


def export_viewer(parts, rows):
    info = {p.name: (size, vol) for p, size, vol, _ in rows}
    out = []
    for p in parts:
        entry = {"name": p.name, "qty": p.qty, "printed": p.printed, "color": [round(c, 3) for c in p.color],
                 "filament": p.filament if p.printed or p.filament == "board" else "hardware",
                 "notes": p.notes, "explodes": [[round(v, 3) for v in p.explode_for(i)] for i in range(p.qty)],
                 "placements": [_matrix(loc) for loc in p.placements], "mesh": _mesh_payload(p.solid)}
        if p.name in info:
            size, vol = info[p.name]
            entry["bed"] = [round(x) for x in size]
            entry["grams"] = round(vol * PLA_DENSITY * SOLID_FRACTION)
        out.append(entry)
    (HERE / "viewer").mkdir(exist_ok=True)
    lines = ",\n".join(json.dumps(e, separators=(",", ":")) for e in out)
    (HERE / "viewer" / "parts.json").write_text("[\n" + lines + "\n]\n")
    return sum(e["mesh"]["triangles"] for e in out)


PAGE_HEAD = """<!doctype html>
<!-- Generated by build.py from page.html. Edit page.html, then rebuild. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  :root { color-scheme: light; padding: env(safe-area-inset-top, 0px) 0 env(safe-area-inset-bottom, 0px); }
  body { margin: 0; font: 14px system-ui, sans-serif; }
  img { max-width: 100%; }
  [hidden] { display: none !important; }
</style>
"""
PAGE_BODY_STARTS_AT = '<div class="wrap">'


def write_viewer_page():
    fragment = (HERE / "viewer" / "page.html").read_text()
    cut = fragment.index(PAGE_BODY_STARTS_AT)
    page = PAGE_HEAD + fragment[:cut].rstrip() + "\n</head>\n<body>\n" + fragment[cut:].rstrip() + "\n</body>\n</html>\n"
    (HERE / "viewer" / "index.html").write_text(page)


def write_parts_md(rows):
    lines = ["# Print list", "", "Generated by `build.py`. Sizes are the bounding box in print orientation.",
             "Plastic is a rough estimate at 4 walls and 30% infill.", "",
             "| File | Qty | Size on bed (mm) | Height (mm) | Plastic each (g) | Orientation |", "|---|---|---|---|---|---|"]
    total = 0.0
    for p, size, vol, _ in rows:
        grams = vol * PLA_DENSITY * SOLID_FRACTION
        total += grams * p.qty
        lines.append(f"| `stl/{p.name}.stl` | {p.qty} | {size[0]:.0f} x {size[1]:.0f} | {size[2]:.0f} | {grams:.0f} "
                     f"| {p.notes} |")
    lines += ["", f"Estimated plastic for everything listed: about {total:.0f} g. Print only the foot bars "
              "for the angles you use.", ""]
    (HERE / "PARTS.md").write_text("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    parts = model.build_parts()
    extras = model.build_extras()
    print(f"built {len(parts) + len(extras)} part types in {time.time() - t0:.1f}s")

    printed = [p for p in parts if p.printed] + extras
    ok, rows = check_parts(printed)
    for p, size, vol, problems in rows:
        flag = "OK  " if not problems else "FAIL"
        print(f"  {flag} {p.name:16s} x{p.qty:<2d} {size[0]:6.1f} x {size[1]:6.1f} x {size[2]:6.1f} mm  "
              f"{vol:6.1f} cm3  {', '.join(problems)}")

    failures = []
    inner = carrier_check(parts)
    for alpha, what in inner:
        print(f"  CLASH at belly step {alpha:g}: {what}")
    print(f"knife in the guide, {len(model.BELLY_STEPS)} belly steps: {len(inner)} clash(es)")
    failures += inner

    for alpha in model.BELLY_STEPS:
        area = clamped_area(alpha)
        if area < 400:
            failures.append(alpha)
            print(f"  belly step {alpha:g}: only {area:.0f} mm2 of blade between the jaws")
    print("blade between the jaws: " + ", ".join(f"{a:g} deg {clamped_area(a):.0f} mm2" for a in model.BELLY_STEPS))

    t1 = time.time()
    rest, n, used = resting_check(lambda a: model.build_parts(a), model.FOOT_ANGLES)
    for angle, alpha, side, y, what in rest:
        print(f"  FAIL {angle:g} deg bar, belly step {alpha:g}, side {side}, edge {y:.0f} mm into the plate: {what}")
    print(f"resting on the board: {n} settings, {'all good' if not rest else f'{len(rest)} failed'} "
          f"({time.time() - t1:.0f}s)")
    for alpha in model.BELLY_STEPS:
        where = []
        for angle in model.FOOT_ANGLES:
            got = used.get((alpha, angle), set())
            where.append(f"{angle:g}: " + ("middle of the plate" if "centre" in got else "heel past the end" if got else "nowhere"))
        print(f"  belly step {alpha:g}: " + ", ".join(where))
    failures += rest

    stop = edge_stop_check(parts)
    for what in stop:
        print(f"  EDGE STOP {what}")
    print(f"edge stop: {'fits, jaw seated' if not stop else 'FAILED'}")
    failures += stop

    print("angle with a 1.5 mm and a 3 mm blade, and with the plate 0.2 mm proud of the board:")
    for a, thin, thick, proud in sensitivity():
        print(f"  {a:g} deg bar: {thin:.2f} / {thick:.2f} deg, proud plate {proud:.2f} deg")
    print(f"belly facets, {len(model.BELLY_STEPS)} steps: at most {facet_depth():.2f} mm deep where they meet")

    asm = assembly_compound(parts)
    if not args.no_export:
        export_stls(printed)
        (HERE / "step").mkdir(exist_ok=True)
        export_step(asm, str(HERE / "step" / "assembly.step"))
        write_parts_md(rows)
        tris = export_viewer(parts, rows)
        write_viewer_page()
        print(f"wrote stl/, step/assembly.step, PARTS.md, viewer/ ({tris} triangles)")

    if not args.no_render:
        try:
            import render
            written = render.render_all()
            print(f"wrote {len(written)} renders")
        except ImportError as err:
            print(f"renders NOT updated: {err.name} is not installed")
        except Exception as err:
            print(f"renders NOT updated: {str(err).splitlines()[0]}")

    if not ok or failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
