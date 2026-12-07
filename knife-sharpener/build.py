"""Build, check and export the guided-rod knife sharpener.

    python build.py              # checks + STL + STEP + drawings + renders + PARTS.md
    python build.py --variant wood   # the plywood-and-print version, written to wood/

Checks: every printed part is one valid solid that fits the bed; nothing
overlaps in the assembled sharpener; the stone, holder and rod clear the
clamp, tower, column and carriage across the whole working range (12 to 35
degrees, heel to belly of an 8 inch chef's knife, every part of the stone,
both sides of the blade); and the clamp turns its half turn, knife included,
without hitting anything.
    python build.py --no-draw    # skip the (slow) line drawings
    python build.py --no-render  # skip the README renders and animation

Outputs, relative to this file for the all-printed version and to wood/ for
the wood version (which also gets docs/base-pattern.svg, a full-size
drawing of the plywood base, and STLs for its templates and drill guides):
    stl/<part>.stl            one file per printed part, already in print orientation
    step/assembly.step        full assembly with part names and colours
    docs/*.svg                line drawings of the assembly and the exploded view
    docs/*.png, *.gif         shaded renders and the pull-apart animation (see render.py)
    viewer/parts.json         meshes and part data for the interactive viewer
    viewer/index.html         the viewer as a complete page, built from viewer/page.html
    PARTS.md                  generated print list
"""

from __future__ import annotations

import argparse
import base64
import importlib
import itertools
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from build123d import Axis, Color, Compound, ExportSVG, LineType, Pos, Polyline, export_step, export_stl

HERE = Path(__file__).parent
model = None        # imported in main(), after the variant is chosen
OUT = HERE          # where this variant's outputs go
PLA_DENSITY = 1.24  # g/cm3
SOLID_FRACTION = 0.5   # rough share of the solid volume that is plastic at 4 walls / 30% infill


def print_oriented(part: model.KitPart):
    """The part rotated into print orientation, sitting on Z=0 and centred on the bed origin."""
    s = part.print_rot * part.solid
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s


def placed(part: model.KitPart, exploded=False):
    """The part's solids in assembled position, or pushed apart for the exploded view."""
    out = []
    for i, loc in enumerate(part.placements):
        s = loc * part.solid
        if exploded:
            s = Pos(*part.explode_for(i)) * s
        out.append(s)
    return out


def check_parts(parts):
    """Every printed part must be one valid solid that fits the bed."""
    ok = True
    rows = []
    limit_xy = (model.BED_X - 2 * model.BED_MARGIN, model.BED_Y - 2 * model.BED_MARGIN)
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
        fits = (size[0] <= limit_xy[0] and size[1] <= limit_xy[1]) or (size[1] <= limit_xy[0] and size[0] <= limit_xy[1])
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
            label = p.name if p.qty == 1 else f"{p.name}[{i}]"
            out.append((label, p.group_of(i), s, s.bounding_box()))
    return out


def _overlap(a, ba, b, bb, tol_mm3):
    if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
            or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
        return 0.0
    common = a & b
    vol = getattr(common, "volume", 0.0) if common is not None else 0.0
    return vol if vol > tol_mm3 else 0.0


# The stone touches the knife edge by design, and the clamp screws are meant to
# bear on the knife spine, so those pairs are not clashes.
EXPECTED_CONTACT = {frozenset(("stone", "knife")), frozenset(("stone_carrier", "knife"))}


def check_interference(parts, locs=None, moving=None, skip=(), tol_mm3=1.0):
    """No two parts may occupy the same space.

    With `moving` set, only pairs with exactly one part in those groups are
    tested: that is how the sweep checks show a moving assembly clears the
    fixed one.
    """
    if locs is None:
        locs, _, _ = model.pose(**model.NOMINAL)
    solids = _solids(parts, locs, skip)
    clashes = []
    for (na, ga, a, ba), (nb, gb, b, bb) in itertools.combinations(solids, 2):
        if frozenset((na.split("[")[0], nb.split("[")[0])) in EXPECTED_CONTACT:
            continue
        if moving is not None and ((ga in moving) == (gb in moving)):
            continue
        vol = _overlap(a, ba, b, bb, tol_mm3)
        if vol:
            clashes.append((na, nb, vol))
    return clashes


# Sharpening positions the sweep check covers.
SWEEP_ANGLES = (12.0, 15.0, 20.0, 25.0, 30.0, 35.0)
SWEEP_CONTACTS = (-95.0, 0.0, 70.0)          # heel, middle and belly of the 8 inch blade
SWEEP_STONE = (0.05, 0.5, 0.95)              # front end, middle and back end of the stone


def sweep_check(parts):
    """Run the stone across the knife at each angle, each side, every part of the stone."""
    problems = []
    cases = [(a, c, s, f) for a in SWEEP_ANGLES for c in SWEEP_CONTACTS for s in SWEEP_STONE for f in (0.0, 180.0)]
    heights = []
    for theta, cx, sp, flip in cases:
        locs, pz, t_p = model.pose(theta, cx, sp, flip)
        heights.append(pz)
        rod_room = model.ROD_LEN - 10 - 12 - model.SLEEVE_HALF_L     # collar to the back of the sleeve
        if t_p > rod_room:
            problems.append((theta, cx, sp, flip, f"rod too short: needs {t_p:.0f} mm in front of the pivot"))
        if pz + model.FORK_BOT > model.CAP_Z0 - 1 or pz + model.KNOB_BOT < model.BOSS_Z1 + 1:
            problems.append((theta, cx, sp, flip, f"carriage out of travel: pivot at {pz:.0f} mm"))
        for a, b, vol in check_interference(parts, locs, moving=model.MOVING_GROUPS, skip=("knife",)):
            problems.append((theta, cx, sp, flip, f"{a} / {b}: {vol:.1f} mm3"))
    return problems, len(cases), (min(heights), max(heights))


def flip_check(parts):
    """Turn the clamp, knife included, through the half turn between the two sides."""
    problems = []
    for angle in (30.0, 60.0, 90.0, 120.0, 150.0):
        locs, _, _ = model.pose(flip_deg=angle)
        for a, b, vol in check_interference(parts, locs, moving=model.CLAMP_GROUPS,
                                            skip=("index_plunger",) + RODS):
            problems.append((angle, f"{a} / {b}: {vol:.1f} mm3"))
    return problems


def zero_stop_check(parts):
    """In both clamp positions the plunger pin must sit between a stop screw above and one below,
    and the blade face must be level.  Returns a list of problems."""
    by = {p.name: p for p in parts}
    problems = []
    for flip in (0.0, 180.0):
        locs, _, _ = model.pose(flip_deg=flip)
        pin = by["index_plunger"].place(locs)[0] * by["index_plunger"].solid
        touching = []
        for i, loc in enumerate(by["stop_screw"].place(locs)):
            screw = loc * by["stop_screw"].solid
            c = screw.center()
            if c.X > 0 and pin.distance_to(screw) < 0.02:
                touching.append(c.Z > model.Z_AX)
        if sorted(touching) != [False, True]:
            problems.append(f"clamp at {flip:.0f} deg: pin not held from both sides")
        face = by["clamp_body"].place(locs)[0] * by["clamp_body"].solid
        level = [f for f in face.faces() if f.geom_type.name == "PLANE" and abs(f.normal_at().Z) > 0.999999
                 and abs(f.center().Z - model.Z_AX) < model.BLADE_T]
        if not level:
            problems.append(f"clamp at {flip:.0f} deg: blade face not level")
    return problems


# The guide rod and everything on it are lifted out of the way before flipping.
RODS = ("guide_rod", "stone_holder", "stone", "stone_carrier", "stone_slider", "thumbscrew", "handle", "rod_collar")


def export_stls(parts):
    out = OUT / "stl"
    out.mkdir(exist_ok=True)
    wanted = {f"{p.name}.stl" for p in parts if p.printed}
    for stale in out.glob("*.stl"):          # drop files left over from parts that no longer exist
        if stale.name not in wanted:
            stale.unlink()
    for p in parts:
        if p.printed:
            export_stl(print_oriented(p), str(out / f"{p.name}.stl"), tolerance=0.02, angular_tolerance=0.15)


def assembly_compound(parts, exploded=False):
    children = []
    for p in parts:
        for i, s in enumerate(placed(p, exploded)):
            s.label = p.name if p.qty == 1 else f"{p.name}_{i + 1}"
            s.color = Color(*p.color)
            children.append(s)
    return Compound(label="knife_sharpener", children=children)


def draw(shape, path, origin, look_at, up=(0, 0, 1), width_mm=260):
    visible, _hidden = shape.project_to_viewport(origin, up, look_at)
    bb = Compound(children=visible).bounding_box()
    scale = width_mm / max(bb.max.X - bb.min.X, 1e-6)
    svg = ExportSVG(scale=scale, margin=4)
    svg.add_layer("visible", line_weight=0.18)
    svg.add_shape(visible, layer="visible")
    svg.write(str(path))


def _mesh_payload(solid, crease_deg=32.0):
    """Tessellate for the web viewer: quantised positions and crease-aware normals, base64 encoded."""
    verts, tris = solid.tessellate(0.12, 0.3)
    v = np.array([(p.X, p.Y, p.Z) for p in verts], dtype=np.float64)
    t = np.array(tris, dtype=np.int64)
    corners = v[t]                                             # (n, 3, 3)
    fn = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    area = np.linalg.norm(fn, axis=1, keepdims=True)
    keep = area[:, 0] > 1e-9
    t, corners, fn, area = t[keep], corners[keep], fn[keep], area[keep]
    unit = fn / area
    # Smooth each corner over the neighbouring faces that lie within the crease angle.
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
    """Write viewer/parts.json for the interactive exploded view."""
    info = {p.name: (size, vol) for p, size, vol, _ in rows}
    out = []
    for p in parts:
        entry = {
            "name": p.name,
            "qty": p.qty,
            "printed": p.printed,
            "color": [round(c, 3) for c in p.color],
            "filament": p.filament if p.printed or p.filament == "plywood" else "hardware",
            "notes": p.notes,
            "explodes": [[round(v, 3) for v in p.explode_for(i)] for i in range(p.qty)],
            "placements": [_matrix(loc) for loc in p.placements],
            "mesh": _mesh_payload(p.solid),
        }
        if p.name in info:
            size, vol = info[p.name]
            entry["bed"] = [round(x) for x in size]
            entry["grams"] = round(vol * PLA_DENSITY * SOLID_FRACTION)
        out.append(entry)
    (OUT / "viewer").mkdir(parents=True, exist_ok=True)
    lines = ",\n".join(json.dumps(e, separators=(",", ":")) for e in out)   # one part per line
    (OUT / "viewer" / "parts.json").write_text("[\n" + lines + "\n]\n")
    return sum(e["mesh"]["triangles"] for e in out)


# viewer/page.html is a fragment: the host it was written for supplies the
# document around it.  A static host such as GitHub Pages does not, so the
# build wraps it into a complete page.  The reset below matches what that
# host provides, which keeps the two renderings the same.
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


# Text changes that turn the viewer page into the wood version's page.
WOOD_PAGE_SWAPS = [
    ("<title>Guided Knife Sharpener Print Kit</title>", "<title>Guided Knife Sharpener, Plywood and Print</title>"),
    ('<b id="f-size">157 x 254 mm</b> base, 317 mm tall', '<b id="f-size">162 x 259 mm</b> plywood base, 325 mm tall'),
    ("<h1>Guided Knife Sharpener Print Kit</h1>", "<h1>Guided Knife Sharpener, Plywood and Print</h1>"),
    ("Printed parts plus steel rod, bearings and a handful of screws;",
     "This version has a plywood base and tower, printed parts for everything that needs a precise fit, "
     "and steel rod, bearings and a handful of screws;"),
    ("<h2>What you need besides filament</h2>", "<h2>What you need besides filament</h2>\n      <ul>\n"
     "        <li>18 mm Baltic birch plywood, about 300 x 400 mm, wood glue, 5-minute epoxy, "
     "six #8 x 1-1/4 in and two #8 x 1 in flat-head wood screws. Tools: router with a flush-trim bit, "
     "22 mm and 14 mm Forstner bits, 8 mm drill. See WOODWORKING.md.</li>\n      </ul>"),
    ("<li>M5 screws: 2 button head x 20 with nuts (jaws), 1 set screw x 10 (jaw levelling), 2 socket head x 12 "
     "(pitch axis), 4 set screws x 8 (zero stops), 1 socket head x 25 with a nyloc nut (yaw axis), 1 hex x 12 "
     "with a nut (carriage lock knob), 4 socket head x 12 (tower), 2 socket head x 10 with nuts (base joint).</li>",
     "<li>M5 screws: 2 button head x 20 with nuts (jaws), 1 set screw x 10 (jaw levelling), 2 socket head x 12 "
     "(pitch axis), 4 set screws x 8 (zero stops), 1 socket head x 25 with a nyloc nut (yaw axis), 1 hex x 12 "
     "with a nut (carriage lock knob).</li>"),
    ("<li>A board to screw the base to, about 300 x 400 mm of 18 mm plywood.</li>\n", ""),
    ("M8 threaded rod, 310 mm,", "M8 threaded rod, {rod} mm,"),
    ("meta.textContent = part.printed ? part.filament + ' filament' : 'hardware, not printed';",
     "meta.textContent = part.printed ? part.filament + ' filament' : "
     "(part.filament === 'plywood' ? 'plywood, cut and routed' : 'hardware, not printed');"),
]


def write_viewer_page():
    """Write viewer/index.html, a standalone copy of the viewer page."""
    fragment = (HERE / "viewer" / "page.html").read_text()
    if model.IS_WOOD:
        for old, new in WOOD_PAGE_SWAPS:
            if old not in fragment:
                raise ValueError(f"viewer/page.html no longer contains: {old[:60]}")
            fragment = fragment.replace(old, new.replace("{rod}", str(model.THREADED_ROD_LEN)))
    cut = fragment.index(PAGE_BODY_STARTS_AT)   # title, fonts and styles come before this and belong in <head>
    page = PAGE_HEAD + fragment[:cut].rstrip() + "\n</head>\n<body>\n" + fragment[cut:].rstrip() + "\n</body>\n</html>\n"
    (OUT / "viewer" / "index.html").write_text(page)


def write_base_pattern(path):
    """Full-size drawing of the plywood base: outline, holes, and where the tower and column block go.

    Print it at 100% (no "fit to page"), check the 100 mm bar with a rule,
    spray-glue it to the plywood, then cut and drill through it.
    """
    base = model.plywood_base()
    top = Pos(0, 0, -model.BASE_T) * base.faces().sort_by(Axis.Z)[-1]
    x0 = -model.TOWER_FOOT_HALF_X
    tower = Polyline((x0, model.TOWER_Y0), (-x0, model.TOWER_Y0), (-x0, model.TOWER_Y1), (x0, model.TOWER_Y1),
                     close=True)
    bx0, bx1, by0, by1 = model.BLOCK_OUTLINE
    block = Polyline((bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1), close=True)
    bb = top.bounding_box()
    bar_y = bb.min.Y - 12
    bar = Polyline((bb.min.X, bar_y + 3), (bb.min.X, bar_y), (bb.min.X + 100, bar_y), (bb.min.X + 100, bar_y + 3))
    svg = ExportSVG(scale=1.0, margin=10)
    svg.add_layer("cut", line_weight=0.3)
    svg.add_layer("place", line_weight=0.2, line_type=LineType.DASHED)
    svg.add_shape(top.edges(), layer="cut")
    svg.add_shape([tower, block], layer="place")
    svg.add_shape(bar, layer="cut")
    svg.write(str(path))


def write_parts_md(rows, jig_rows=(), parts=()):
    lines = [
        "# Print list",
        "",
        "Generated by `build.py`. Sizes are the bounding box in print orientation.",
        "Plastic is a rough estimate at 4 walls and 30% infill.",
        "",
        "| File | Qty | Filament | Size on bed (mm) | Height (mm) | Plastic each (g) | Orientation |",
        "|---|---|---|---|---|---|---|",
    ]
    total = 0.0
    for p, size, vol, _ in rows:
        grams = vol * PLA_DENSITY * SOLID_FRACTION
        total += grams * p.qty
        lines.append(
            f"| `stl/{p.name}.stl` | {p.qty} | {p.filament} | {size[0]:.0f} x {size[1]:.0f} | {size[2]:.0f} "
            f"| {grams:.0f} | {p.notes} |"
        )
    if jig_rows:
        lines += ["", "## Templates and drill guides", "",
                  "Printed once and reused. Not part of the sharpener; see WOODWORKING.md.", "",
                  "| File | Size on bed (mm) | Height (mm) | Plastic (g) | Orientation and use |", "|---|---|---|---|---|"]
        for p, size, vol, _ in jig_rows:
            grams = vol * PLA_DENSITY * SOLID_FRACTION
            lines.append(f"| `stl/{p.name}.stl` | {size[0]:.0f} x {size[1]:.0f} | {size[2]:.0f} | {grams:.0f} | {p.notes} |")
    wood = [p for p in parts if getattr(p, "filament", "") == "plywood"]
    if wood:
        lines += ["", "## Plywood parts", "", "| Part | Size (mm) | Notes |", "|---|---|---|"]
        for p in wood:
            bb = p.solid.bounding_box()
            lines.append(f"| {p.name.replace('_', ' ')} | {bb.max.X - bb.min.X:.0f} x {bb.max.Y - bb.min.Y:.0f} "
                         f"x {bb.max.Z - bb.min.Z:.0f} | {p.notes} |")
    lines += ["", f"Estimated plastic in total, sharpener only: about {total:.0f} g.", ""]
    (OUT / "PARTS.md").write_text("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-draw", action="store_true")
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--variant", choices=("printed", "wood"), default="printed",
                    help="printed: the all-printed sharpener (default); wood: plywood base and tower, in wood/")
    args = ap.parse_args()

    global model, OUT
    os.environ["SHARPENER_VARIANT"] = args.variant
    model = importlib.import_module("model")
    OUT = HERE / "wood" if model.IS_WOOD else HERE
    OUT.mkdir(exist_ok=True)
    print(f"variant: {args.variant}, writing to {OUT.relative_to(HERE) if OUT != HERE else '.'}/")

    t0 = time.time()
    parts = model.build_parts()
    print(f"built {len(parts)} part types in {time.time() - t0:.1f}s")

    ok, rows = check_parts(parts)
    jigs = model.build_jigs()
    jig_ok, jig_rows = check_parts(jigs)
    ok &= jig_ok
    for p, size, vol, problems in rows + jig_rows:
        flag = "OK  " if not problems else "FAIL"
        print(f"  {flag} {p.name:16s} x{p.qty:<2d} {size[0]:6.1f} x {size[1]:6.1f} x {size[2]:6.1f} mm  "
              f"{vol:6.1f} cm3  {', '.join(problems)}")

    clashes = check_interference(parts)
    for a, b, vol in clashes:
        print(f"  CLASH {a} / {b}: {vol:.1f} mm3")
    print(f"interference check, assembled: {len(clashes)} clash(es)")

    t1 = time.time()
    swept, n_cases, (z_lo, z_hi) = sweep_check(parts)
    for theta, cx, sp, flip, what in swept:
        print(f"  BLOCKED at {theta:.0f} deg, edge x={cx:.0f}, stone {sp:.2f}, clamp {flip:.0f} deg: {what}")
    print(f"sharpening sweep: {n_cases} positions, {'clear' if not swept else 'blocked'} "
          f"(pivot height {z_lo:.0f} to {z_hi:.0f} mm, {time.time() - t1:.0f}s)")
    flipped = flip_check(parts)
    for angle, what in flipped:
        print(f"  BLOCKED turning the clamp, at {angle:.0f} deg: {what}")
    print(f"clamp flip: {'clear' if not flipped else 'blocked'}")
    stops = zero_stop_check(parts)
    for what in stops:
        print(f"  ZERO STOP {what}")
    print(f"zero stops: {'pin held both ways, blade level, on both sides' if not stops else 'FAILED'}")
    clashes = clashes + swept + flipped + stops

    asm = assembly_compound(parts)
    bb = asm.bounding_box()
    print(f"assembled size: {bb.max.X - bb.min.X:.0f} long x {bb.max.Y - bb.min.Y:.0f} wide x "
          f"{bb.max.Z - bb.min.Z:.0f} tall mm")

    if not args.no_export:
        export_stls(parts + jigs)
        (OUT / "step").mkdir(exist_ok=True)
        export_step(asm, str(OUT / "step" / "assembly.step"))
        write_parts_md(rows, jig_rows, parts)
        tris = export_viewer(parts, rows)
        write_viewer_page()
        print(f"wrote stl/, step/assembly.step, PARTS.md, viewer/index.html, viewer/parts.json ({tris} triangles)")

    if not args.no_draw:
        docs = OUT / "docs"
        docs.mkdir(exist_ok=True)
        if model.IS_WOOD:
            write_base_pattern(docs / "base-pattern.svg")
        centre = (0, -20, 150)
        t1 = time.time()
        draw(asm, docs / "side.svg", (2000, -20, 150), centre)
        draw(asm, docs / "top.svg", (0, -20, 2000), (0, -20, 0), up=(0, 1, 0))
        draw(asm, docs / "iso.svg", (1300, 1200, 900), centre)
        draw(assembly_compound(parts, exploded=True), docs / "exploded.svg", (1400, 1400, 1000), centre)
        print(f"wrote drawings in {time.time() - t1:.1f}s")

    if not args.no_render:
        # Optional step: it needs a browser, so a missing one is reported, not fatal.
        t2 = time.time()
        try:
            import render
            written = render.render_all(OUT / "viewer", OUT / "docs")
            print(f"wrote {len(written)} renders, including the pull-apart animation, in {time.time() - t2:.1f}s")
        except ImportError as err:
            print(f"renders NOT updated: {err.name} is not installed (pip install -r requirements-render.txt)")
        except Exception as err:  # no browser, no network for the 3D library, and so on
            print(f"renders NOT updated: {str(err).splitlines()[0]}")

    if not ok or clashes:
        sys.exit(1)


if __name__ == "__main__":
    main()
