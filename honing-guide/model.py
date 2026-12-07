"""Parametric model of a knife honing guide for a stationary diamond plate.

The knife is clamped between two printed jaws.  A foot bar on the jaw that
faces the stone carries two steel balls.  The guide rests on three things:
the knife edge on the diamond plate, and the two balls on the board around
the plate.  The plate face and the board top are one plane, so wherever the
guide is pushed, across the plate or along it, the blade keeps the same
angle to the plate.  Each foot bar is made for one angle.

An edge stop sets how far the edge sticks out of the jaws, so every
clamping gives the same angle.  For the belly and tip, the knife is turned
a few degrees in the jaws and set against the stop again.  The stop always
touches the point of the edge that sticks out furthest, and that is the
point that touches the plate, so the angle is the same there too.

Coordinate systems (millimetres):

Carrier frame, used for everything that moves with the knife:
    X  along the jaws (the knife tip toward +X when side A is down)
    U  (the model's Y) in the blade plane, from the edge toward the spine;
       the edge point that touches the plate is at U=0
    V  (the model's Z) normal to the blade; side A's foot bar is at V<0

World frame:
    the board top and the plate face are Z=0
    the plate runs along X; the knife edge faces -Y and the feet ride at +Y
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from build123d import (
    Box,
    Cone,
    Cylinder,
    Line,
    Location,
    Part,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RegularPolygon,
    Rot,
    Sphere,
    Spline,
    extrude,
    fillet,
    make_face,
    offset,
)

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------

BED_X, BED_Y, BED_Z = 220.0, 220.0, 250.0
BED_MARGIN = 7.5

# Board: two pieces of 1/2 in HDPE.  The plate sits on the base; the rail,
# screwed on top of the base behind the plate, is what the balls ride on.
# The rail is the same stock as the base, so its top is BOARD_T above the
# base.  The plate rests on a printed grid on the base, with a thin shim
# that makes up the rest.
BOARD_T = 12.7              # measured 12.6 to 12.7 mm
BOARD_BACK = 105.0          # base behind the plate
BOARD_FRONT = 12.0          # base in front of the plate, for the plate stops
BOARD_END = 12.0            # base past each end of the plate
RAIL_GAP = 0.3              # the rail is the plate's back fence
BOARD_CORNER_R = 6.0

# Diamond plates, as measured.  They share a footprint; only the thickness
# differs.  Thickness is the body alone, without the four corner feet: the
# feet vary from plate to plate, so nothing rests on them.  The body rests
# on a printed grid of ribs, and the feet hang into holes in the grid and
# shallow recesses in the base.  Each plate gets a permanent shim on its
# underside that brings it level with the rail, so plates swap without
# adjusting anything.  The grid is drawn SHIM_MIN low for the thickest
# plate, so every plate takes a shim and a grid that prints a little tall
# or short can be made up either way.
PLATES = {"extra coarse": 9.0, "coarse": 8.9, "fine": 8.9, "extra fine": 9.15}
PLATE_L = 203.5
PLATE_W = 76.3
PLATE_T = PLATES["coarse"]              # the one drawn
SHIM_MIN = 0.15
GRID_H = round(BOARD_T - max(PLATES.values()) - SHIM_MIN, 2)
PLATE_SHIMS = {name: round(BOARD_T - GRID_H - t, 2) for name, t in PLATES.items()}
FOOT_H = 12.5 - 8.9         # coarse plate: 12.5 with feet, 8.9 without
FOOT_D = 11.65              # measured
FOOT_END_INSET = 3.5 + FOOT_D / 2    # foot centre from the plate's end; measured 3.5 +/- 0.25 to the foot's edge
FOOT_SIDE_INSET = 3.25 + FOOT_D / 2  # foot centre from the plate's side; measured 2.5 to 4 to the foot's edge
FOOT_HOLE = 16.0            # grid hole and base recess: a 16 mm or 5/8 in Forstner bit
FOOT_RECESS = 3.0           # depth of the recesses in the base
GRID_RIB = 6.0
GRID_FLOOR = 1.0
GRID_CROSS_X = (-66.0, -33.0, 0.0, 33.0, 66.0)   # ribs across the plate, besides the two ends

# Printed stops at the plate's two front corners.  Their tops stay well
# below the plate face, clear of the knife handle.
STOP_W = 8.0
STOP_TOP = -7.0

# Knife used for the checks: an 8 inch chef's knife.
BLADE_T = 2.0               # thickness where the jaws grip; the foot bars are drawn for this
BLADE_X0, BLADE_X1 = -105.0, 100.0   # heel and tip, knife frame
BELLY_RISE = 29.0           # the edge rises this much from the end of the straight to the tip
HEEL_H, TIP_SPINE_H = 48.0, 29.0
EDGE_BEVEL_DEG = 10.0       # the model's own edge bevel; below every angle the guide makes

# Jaws.
JAW_HALF_X = 60.0
JAW_U0, JAW_U1 = 16.0, 118.0      # front edge 16 mm behind the edge, back edge
JAW_T = 9.0
JAW_TIP_T = 1.5
JAW_TAPER_DEG = 10.0              # outer face slopes back from the front edge at this angle
CLAMP_X, CLAMP_U = 53.0, 100.0    # M5 clamp bolts at +-CLAMP_X
LEVEL_U = 112.0                   # M5 levelling set screws, behind the bolts
BAR_INSERT_X, BAR_INSERT_U = 20.0, 100.0   # M4 inserts the foot bar screws into

# Hardware.
M5_CLEAR_R = 2.75
M5_HEAD_R, M5_HEAD_H = 4.5, 5.2   # socket head counterbore
M5_NUT_AF, M5_NUT_H = 8.1, 4.2
M5_INSERT_R = 3.2                 # 6.4 mm hole for an M5 heat-set insert
M4_INSERT_R, M4_INSERT_L = 2.85, 6.5
M4_CLEAR_R = 2.25
M4_HEAD_R = 3.75
BALL_R = 3.175                    # 1/4 in chrome steel ball

# Foot bars.  One pair (one per jaw) for each angle you want.
FOOT_ANGLES = (15.0, 17.0, 20.0, 25.0)
BALL_U = 90.0               # distance from the edge to the balls, in the blade plane
BALL_X = 38.0
BALL_GAP = 2.0              # the bar's underside rides this far above the board
BAR_HALF_X = 44.0
BAR_U0, BAR_U1 = 85.0, 114.0
BAR_SCREW_GRIP = 5.0        # bar material under each screw head

# Belly and tip: the knife is turned in the jaws by these angles, one
# clamping each.  5 degree steps leave facets about 0.2 mm deep on the belly.
BELLY_STEPS = (0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0)
STRAIGHT_HEEL_X = -65.0     # carrier X of the heel for the straight section

# Colours.
BLACK = (0.18, 0.19, 0.21)
ORANGE = (0.93, 0.42, 0.13)
STEEL = (0.72, 0.74, 0.77)
HARDWARE = (0.45, 0.47, 0.50)
PLATE_COL = (0.36, 0.52, 0.62)
BOARD_COL = (0.90, 0.90, 0.86)


# --------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------


def xcyl(r, x0, x1, y=0.0, z=0.0):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def zcyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def poly(*pts):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    return Polygon(*pts, align=None)


def prism_xy(sketch, z0, z1):
    return Pos(0, 0, z0) * extrude(sketch, amount=z1 - z0)


def prism_yz(sketch, x0, x1):
    """Extrude a sketch drawn as (Y, Z) from x0 to x1."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * sketch, amount=x1 - x0, dir=(1, 0, 0))


def hex_z(af, z0, z1, x=0.0, y=0.0):
    return prism_xy(Pos(x, y) * RegularPolygon(af / 2, 6, major_radius=False), z0, z1)


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    sk = fillet((Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)).vertices(), r)
    return prism_xy(sk, z0, z1)


def ball_center_v(angle_deg, blade_t=BLADE_T):
    """V of the ball centres for a foot bar that gives angle_deg with a blade of the nominal thickness.

    The plate plane passes through the edge (U=0, V=0) at angle_deg to the
    blade; the ball centre is one ball radius above it.
    """
    a = math.radians(angle_deg)
    return (BALL_R - BALL_U * math.sin(a)) / math.cos(a)


def resting_angle(ball_u, ball_v):
    """Angle between the blade and the plate when the edge (U=0, V=0) and a ball at (U, V) both touch it."""
    r = math.hypot(ball_u, ball_v)
    beta = math.atan2(ball_v, ball_u)
    return math.degrees(math.asin(BALL_R / r) - beta)


# --------------------------------------------------------------------------
# Board and plate (world frame)
# --------------------------------------------------------------------------

BOARD_Y0, BOARD_Y1 = -BOARD_FRONT, PLATE_W + BOARD_BACK
RAIL_Y0 = PLATE_W + RAIL_GAP
BASE_Z0 = -2 * BOARD_T
RAIL_SCREWS = [(sx * 70.0, RAIL_Y0 + dy) for sx in (-1, 1) for dy in (20.0, 80.0)]


def base():
    """Bottom piece: the plate sits on its front, the rail on its back.

    The base sits a full plate thickness below the plate face, so it can run
    past the plate's ends without getting in the way of the knife handle.
    Four #8 screws come up through it into the rail; HDPE does not glue.
    """
    half = PLATE_L / 2 + BOARD_END
    b = rounded_box(-half, half, BOARD_Y0, BOARD_Y1, BASE_Z0, -BOARD_T, BOARD_CORNER_R)
    for sx in (-1, 1):
        for x, y in STOP_SCREWS:
            b -= zcyl(1.3, -BOARD_T - 9, -BOARD_T + 1, sx * x, y)
    for x, y in RAIL_SCREWS:
        b -= zcyl(2.3, BASE_Z0 - 1, -BOARD_T + 1, x, y)
        b -= Pos(x, y, BASE_Z0 - 0.5) * Cylinder(5.0, 3.5, align=None)   # counterbore for the head
    for x, y in FEET:
        b -= zcyl(FOOT_HOLE / 2, -BOARD_T - FOOT_RECESS, -BOARD_T + 1, x, y)
    return b


def rail():
    """Top piece behind the plate.  Its top is the surface the balls ride on, level with the plate."""
    r = rounded_box(-PLATE_L / 2, PLATE_L / 2, RAIL_Y0, BOARD_Y1, -BOARD_T, 0, BOARD_CORNER_R)
    for x, y in RAIL_SCREWS:
        r -= zcyl(1.6, -BOARD_T - 1, -BOARD_T + 9, x, y)
    return r


FEET = [(sx * (PLATE_L / 2 - FOOT_END_INSET), y) for sx in (-1, 1) for y in (FOOT_SIDE_INSET, PLATE_W - FOOT_SIDE_INSET)]


def plate():
    """The plate in use, on its shim (not drawn), with its four corner feet."""
    p = box(-PLATE_L / 2, PLATE_L / 2, 0.05, PLATE_W - 0.05, -PLATE_T, 0)
    for x, y in FEET:
        p += zcyl(FOOT_D / 2, -PLATE_T - FOOT_H, -PLATE_T + 0.5, x, y)
    return p


GRID_Z0, GRID_Z1 = -BOARD_T, -BOARD_T + GRID_H
GRID_INSET = 0.5


def plate_grid():
    """Printed grid the plate body rests on: ribs round the edge, down the middle and across.

    It sits on the base inside the rail and the plate stops, which hold it in
    place.  The feet pass through holes at the corners.
    """
    x0, x1 = -PLATE_L / 2 + GRID_INSET, PLATE_L / 2 - GRID_INSET
    y0, y1 = GRID_INSET, PLATE_W - GRID_INSET
    g = box(x0, x1, y0, y1, GRID_Z0, GRID_Z1)
    xs = [x0] + list(GRID_CROSS_X) + [x1]
    ys = [y0, PLATE_W / 2, y1]
    w = GRID_RIB
    for i in range(len(xs) - 1):
        a = xs[i] + (w if i == 0 else w / 2)
        b = xs[i + 1] - (w if i == len(xs) - 2 else w / 2)
        for j in range(len(ys) - 1):
            c = ys[j] + (w if j == 0 else w / 2)
            d = ys[j + 1] - (w if j == len(ys) - 2 else w / 2)
            g -= box(a, b, c, d, GRID_Z0 + GRID_FLOOR, GRID_Z1 + 1)
    for x, y in FEET:
        # The feet sit so near the corners that a round hole would leave thin
        # slivers of rib outside it, so each corner is cut away past the foot.
        g -= zcyl(FOOT_HOLE / 2, GRID_Z0 - 1, GRID_Z1 + 1, x, y)
        cx = x1 + 1 if x > 0 else x0 - 1
        cy = y1 + 1 if y > PLATE_W / 2 else y0 - 1
        g -= box(min(x, cx), max(x, cx), min(y, cy), max(y, cy), GRID_Z0 - 1, GRID_Z1 + 1)
    return g


STOP_SCREWS = [(PLATE_L / 2 - 20.0, -STOP_W / 2), (PLATE_L / 2 + STOP_W / 2, 22.0)]


def plate_stop(side=1):
    """L-shaped stop at a front corner of the plate: it holds the front edge and the end.

    side 1 is the +X corner; side -1 is its mirror image.  #6 x 1/2 in flat-head
    screws hold it to the base; the plate lifts straight out.
    """
    x_end = PLATE_L / 2
    s = box(x_end - 32, x_end + STOP_W, -STOP_W, 0, -BOARD_T, STOP_TOP)
    s += box(x_end, x_end + STOP_W, -STOP_W, 34, -BOARD_T, STOP_TOP)
    for x, y in STOP_SCREWS:
        s -= zcyl(1.9, -BOARD_T - 1, STOP_TOP + 1, x, y)
        s -= Pos(x, y, STOP_TOP - 1.9) * Cone(1.9, 3.9, 2.0, align=None)     # countersink
    if side < 0:
        from build123d import Plane, mirror
        s = mirror(s, about=Plane.YZ)
    return s


# --------------------------------------------------------------------------
# Knife (knife frame: X along the blade, Y up from the edge line, Z normal)
# --------------------------------------------------------------------------


def edge_w(x):
    """Height of the edge above the straight part of the edge, at knife X."""
    if x <= 0.0:
        return 0.0
    return BELLY_RISE * (x / BLADE_X1) ** 2


def contact_x(alpha_deg):
    """Knife X of the edge point whose tangent is turned alpha_deg from the straight part."""
    return math.tan(math.radians(alpha_deg)) * BLADE_X1 ** 2 / (2 * BELLY_RISE)


def edge_points(n=80):
    return [(BLADE_X0 + (BLADE_X1 - BLADE_X0) * i / n, edge_w(BLADE_X0 + (BLADE_X1 - BLADE_X0) * i / n))
            for i in range(n + 1)]


def knife():
    """8 inch chef's knife: straight edge, then a belly up to the tip.  Not printed."""
    n = 24
    edge = [(BLADE_X0 + (BLADE_X1 - BLADE_X0) * i / n, 0.0) for i in range(n + 1)]
    edge = [(x, edge_w(x)) for x, _ in edge]
    tip = edge[-1]
    spine = [(60.0, 42.0), (0.0, 46.5), (BLADE_X0, HEEL_H)]
    outline = make_face([Spline(*edge), Spline(tip, (85.0, 37.0), spine[0]), Line(spine[0], spine[1]),
                         Line(spine[1], spine[2]), Line(spine[2], edge[0])])
    half = BLADE_T / 2
    bevel_w = half / math.tan(math.radians(EDGE_BEVEL_DEG))
    k = Pos(0, 0, -half) * extrude(offset(outline, -bevel_w), amount=BLADE_T)
    k += Pos(0, 0, -0.1) * extrude(outline, amount=0.2)
    return k


def knife_handle():
    """Bolster and handle behind the heel, in the knife frame.  Kept apart from the blade
    so the checks can let the edge touch the plate but not the handle."""
    h = box(BLADE_X0 - 12, BLADE_X0, 20, HEEL_H, -5, 5)
    h += Pos(BLADE_X0 - 12, 34, 0) * Rot(0, -90, 0) * prism_xy(fillet((Rectangle(22, 26)).vertices(), 8), 0, 118)
    return h


def knife_in_carrier(alpha_deg):
    """Where the knife sits in the carrier for a belly step.

    alpha 0 is the straight part, with the heel at STRAIGHT_HEEL_X.  Other
    steps turn the knife in its own plane so the edge point with that
    tangent sticks out furthest, and put that point at the centre of the jaws.
    """
    if alpha_deg == 0.0:
        return Pos(STRAIGHT_HEEL_X - BLADE_X0, 0, 0)
    xc = contact_x(alpha_deg)
    return Rot(0, 0, -alpha_deg) * Pos(-xc, -edge_w(xc), 0)


def placed_edge(alpha_deg, n=200):
    """The edge, as carrier (X, U) points, for a belly step."""
    loc = knife_in_carrier(alpha_deg)
    out = []
    for x, w in edge_points(n):
        p = loc * Pos(x, w, 0)
        out.append((p.position.X, p.position.Y))
    return out


# --------------------------------------------------------------------------
# Jaws (jaw frame: the top jaw with side A down; inner face at Z=0, outer face at +Z)
# --------------------------------------------------------------------------


def jaw():
    """One clamp jaw.  The two jaws are the same part; the bottom one is turned over end for end."""
    taper = math.tan(math.radians(JAW_TAPER_DEG))
    u_full = JAW_U0 + (JAW_T - JAW_TIP_T) / taper
    profile = poly((JAW_U0, 0), (JAW_U1, 0), (JAW_U1, JAW_T), (u_full, JAW_T), (JAW_U0, JAW_TIP_T))
    j = prism_yz(profile, -JAW_HALF_X, JAW_HALF_X)
    # Clamp bolts: a socket head counterbore at +X, a nut pocket at -X.  The
    # other jaw is turned over, so its nut pocket lines up with this head.
    j -= zcyl(M5_CLEAR_R, -1, JAW_T + 1, CLAMP_X, CLAMP_U)
    j -= zcyl(M5_HEAD_R, JAW_T - M5_HEAD_H, JAW_T + 1, CLAMP_X, CLAMP_U)
    j -= zcyl(M5_CLEAR_R, -1, JAW_T + 1, -CLAMP_X, CLAMP_U)
    j -= hex_z(M5_NUT_AF, JAW_T - M5_NUT_H, JAW_T + 1, -CLAMP_X, CLAMP_U)
    # Levelling set screw through an insert at +X; it bears on the other jaw.
    j -= zcyl(M5_INSERT_R, -1, JAW_T + 1, CLAMP_X, LEVEL_U)
    # Inserts for the foot bar.
    for sx in (-1, 1):
        j -= zcyl(M4_INSERT_R, JAW_T - M4_INSERT_L, JAW_T + 1, sx * BAR_INSERT_X, BAR_INSERT_U)
    return j


def jaw_locations(blade_t=BLADE_T):
    """Top jaw and bottom jaw in the carrier frame."""
    top = Pos(0, 0, blade_t / 2)
    bottom = Pos(0, 0, -blade_t / 2) * Rot(0, 180, 0)
    return top, bottom


# --------------------------------------------------------------------------
# Foot bars (carrier frame, on the bottom jaw)
# --------------------------------------------------------------------------


def foot_bar(angle_deg):
    """Foot bar for one angle, as it sits on the bottom jaw.

    Its top face sits on the jaw's outer face.  Its underside is parallel to
    the board, BALL_GAP above it, so a steeper angle makes a thicker bar.
    """
    a = math.radians(angle_deg)
    v_jaw = -(BLADE_T / 2 + JAW_T)

    def v_under(u):              # the underside: BALL_GAP above the plate plane
        return (BALL_GAP - u * math.sin(a)) / math.cos(a)

    profile = poly((BAR_U0, v_jaw), (BAR_U1, v_jaw), (BAR_U1, v_under(BAR_U1)), (BAR_U0, v_under(BAR_U0)))
    b = prism_yz(profile, -BAR_HALF_X, BAR_HALF_X)
    # Ball sockets, square to the board: the ball is pressed in until it
    # bottoms, which puts its centre one radius above the plate plane.
    vb = ball_center_v(angle_deg)
    for sx in (-1, 1):
        # Rot(-angle) turns the cylinder's axis to point straight up from the board.
        b -= (Pos(sx * BALL_X, BALL_U, vb) * Rot(-angle_deg, 0, 0) * Pos(0, 0, -BALL_R - 2)
              * Cylinder(BALL_R - 0.05, 2 * BALL_R + 2, align=None))
    # Screws up into the jaw's inserts, heads sunk in from the underside.
    for sx in (-1, 1):
        x, u = sx * BAR_INSERT_X, BAR_INSERT_U
        b -= zcyl(M4_CLEAR_R, v_under(u) - 1, v_jaw + 1, x, u)
        b -= zcyl(M4_HEAD_R, v_under(u) - 5, v_jaw - BAR_SCREW_GRIP, x, u)
    return b


def ball(sx, angle_deg):
    return Pos(sx * BALL_X, BALL_U, ball_center_v(angle_deg)) * Sphere(BALL_R)


def bar_screw_length(angle_deg):
    return BAR_SCREW_GRIP + M4_INSERT_L - 1.5


# --------------------------------------------------------------------------
# Clamp hardware (carrier frame)
# --------------------------------------------------------------------------


def clamp_bolt(sx):
    """M5 x 16 socket head: head in the jaw on whichever side has the counterbore."""
    zs = 1 if sx > 0 else -1                 # head on the top jaw at +X, on the bottom jaw at -X
    z_out = zs * (BLADE_T / 2 + JAW_T)
    z_head = z_out - zs * M5_HEAD_H
    s = zcyl(M5_HEAD_R - 0.1, *sorted((z_head, z_head + zs * 5.0)), sx * CLAMP_X, CLAMP_U)
    z_tip = z_head - zs * 16.0
    s += zcyl(2.45, *sorted((z_head, z_tip)), sx * CLAMP_X, CLAMP_U)
    return s


def clamp_nut(sx):
    zs = -1 if sx > 0 else 1                 # nut on the opposite jaw from the head
    z_out = zs * (BLADE_T / 2 + JAW_T)
    z_in = z_out - zs * M5_NUT_H
    return hex_z(M5_NUT_AF - 0.1, *sorted((z_out - zs * 0.2, z_in + zs * 0.2)), sx * CLAMP_X, CLAMP_U) \
        - zcyl(2.5, -40, 40, sx * CLAMP_X, CLAMP_U)


def level_screw():
    """M5 x 10 set screw in the top jaw's insert, bearing on the bottom jaw behind the blade."""
    return zcyl(2.45, -BLADE_T / 2, -BLADE_T / 2 + 10.0, CLAMP_X, LEVEL_U)


def level_insert(z_side):
    z0 = z_side * (BLADE_T / 2 + JAW_T)
    z1 = z0 - z_side * 5.8
    return zcyl(M5_INSERT_R - 0.05, *sorted((z0 - z_side * 0.2, z1)), CLAMP_X * z_side, LEVEL_U) \
        - zcyl(2.6, -40, 40, CLAMP_X * z_side, LEVEL_U)


# --------------------------------------------------------------------------
# Edge stop (carrier frame, used with side A down)
# --------------------------------------------------------------------------

STOP_T = 6.0
STOP_FLOOR = -64.0


def edge_stop():
    """Gauge that sets how far the edge sticks out of the jaws.

    The guide sits on two rails with the bottom jaw's outer face down and
    the jaw's back edge against two fence lips.  Push the knife forward
    until its edge touches the wall, then tighten the clamp.  The rails sit
    outside the foot bar, so the bar can stay on.
    """
    v_face = -(BLADE_T / 2 + JAW_T)
    x_in, x_out = BAR_HALF_X + 4, JAW_HALF_X
    g = box(-x_out, x_out, -STOP_T - 6, 0, STOP_FLOOR, STOP_FLOOR + 8)                   # front beam
    g += box(-x_out, x_out, -STOP_T, 0, STOP_FLOOR, 6)                                   # stop wall
    for sx in (-1, 1):
        x0, x1 = sorted((sx * x_in, sx * x_out))
        g += box(x0, x1, -STOP_T, JAW_U1, STOP_FLOOR, STOP_FLOOR + 8)                    # side beam
        g += box(x0, x1, 66, JAW_U1, STOP_FLOOR, v_face)                                 # rail
        g += box(x0, x1, JAW_U1, JAW_U1 + 5, STOP_FLOOR, v_face + 5)                     # fence lip
        g -= zcyl(6.0, v_face - 4, v_face + 1, sx * CLAMP_X, CLAMP_U)                    # room for a bolt end
    return g


# --------------------------------------------------------------------------
# Parts list
# --------------------------------------------------------------------------


@dataclass
class KitPart:
    name: str
    solid: Part
    group: str                       # "board" (fixed) or "carrier" (moves with the knife)
    print_rot: Location = field(default_factory=Location)
    color: tuple = BLACK
    filament: str = "black"
    printed: bool = True
    local: list = field(default_factory=lambda: [Location()])
    explode: object = (0.0, 0.0, 0.0)
    notes: str = ""
    placements: list = field(default_factory=list)

    @property
    def qty(self):
        return len(self.local)

    def place(self, locs):
        return [locs[self.group] * l for l in self.local]

    def explode_for(self, i):
        e = self.explode
        return e[i] if isinstance(e[0], (tuple, list)) else e


FLAT = Location()
UPSIDE_DOWN = Rot(180, 0, 0)
NOMINAL_ANGLE = 17.0


def pose(angle_deg=NOMINAL_ANGLE, alpha_deg=0.0, side="A", edge_xy=(0.0, PLATE_W / 2), blade_t=BLADE_T):
    """Group locations for the guide resting on the board.

    The angle used is the one the foot bar really gives for this blade
    thickness: the jaws sit on the blade faces, so a thicker blade moves the
    bar out from the blade's centre plane.  edge_xy is where the touching
    edge point is on the plate.
    """
    vb = ball_center_v(angle_deg) - (blade_t - BLADE_T) / 2
    phi = resting_angle(BALL_U, vb)
    flip = FLAT if side == "A" else Rot(0, 180, 0)
    carrier = Pos(edge_xy[0], edge_xy[1], 0) * Rot(phi, 0, 0) * flip
    return {"board": Location(), "carrier": carrier}, phi


def build_parts(angle_deg=NOMINAL_ANGLE, alpha_deg=0.0):
    """The guide as assembled with one pair of foot bars and one belly step."""
    hw = dict(color=HARDWARE, filament="hardware", printed=False)
    top, bottom = jaw_locations()
    bar = foot_bar(angle_deg)
    parts = [
        KitPart("base", base(), "board", color=BOARD_COL, filament="board", printed=False,
                explode=(0, 0, -90), notes=f"{BOARD_T:g} mm HDPE, {PLATE_L + 2 * BOARD_END:.1f} x {BOARD_Y1 - BOARD_Y0:.0f} mm."),
        KitPart("rail", rail(), "board", color=BOARD_COL, filament="board", printed=False,
                explode=(0, 0, -55), notes=f"{BOARD_T:g} mm HDPE, {PLATE_L:.1f} x {BOARD_Y1 - RAIL_Y0:.0f} mm, "
                                           "screwed to the base from below. The balls ride on it."),
        KitPart("plate", plate(), "board", color=PLATE_COL, filament="hardware", printed=False,
                explode=(0, 0, -25), notes="Your diamond plate, with its shim underneath. Thickness without the feet, and shim: "
                + ", ".join(f"{n} {t:g} mm, {PLATE_SHIMS[n]:.2f} mm" for n, t in PLATES.items()) + "."),
        KitPart("plate_grid", plate_grid(), "board", FLAT, explode=(0, 0, -45),
                notes=f"Flat, floor on the bed. {GRID_H:g} mm tall; measure it after printing "
                      "and adjust the shims to suit. The plate rests on its ribs."),
        KitPart("plate_stop_right", plate_stop(1), "board", FLAT, explode=(0, 0, -60),
                notes="Flat. Holds the front corner of the plate at the knife-tip end."),
        KitPart("plate_stop_left", plate_stop(-1), "board", FLAT, explode=(0, 0, -60),
                notes="Flat. The mirror image, for the other front corner."),
        KitPart("jaw", jaw(), "carrier", local=[top, bottom], explode=[(0, 0, 100), (0, 0, 45)],
                notes="Flat, inner face on the bed. Print 2. PETG."),
        KitPart(f"foot_bar_{angle_deg:g}", bar, "carrier", UPSIDE_DOWN,
                local=[Location(), Rot(0, 180, 0)], explode=[(0, 0, 10), (0, 0, 150)],
                color=ORANGE, filament="orange",
                notes=f"Top face on the bed. One for each jaw. Gives {angle_deg:g} degrees per side."),
        KitPart("ball", Sphere(BALL_R), "carrier", **{**hw, "color": STEEL},
                local=[Pos(sx * BALL_X, BALL_U, ball_center_v(angle_deg)) for sx in (-1, 1)]
                + [Rot(0, 180, 0) * Pos(sx * BALL_X, BALL_U, ball_center_v(angle_deg)) for sx in (-1, 1)],
                explode=[(0, 0, -15)] * 2 + [(0, 0, 175)] * 2,
                notes="1/4 in chrome steel ball. Two per foot bar."),
        KitPart("clamp_bolt", clamp_bolt(1), "carrier", **hw, local=[Location()], explode=(0, 0, 130),
                notes="M5 x 16 socket head."),
        KitPart("clamp_bolt_b", clamp_bolt(-1), "carrier", **hw, local=[Location()], explode=(0, 0, 20),
                notes="M5 x 16 socket head."),
        KitPart("clamp_nut", clamp_nut(1), "carrier", **hw, local=[Location()], explode=(0, 0, 20),
                notes="M5 nut."),
        KitPart("clamp_nut_b", clamp_nut(-1), "carrier", **hw, local=[Location()], explode=(0, 0, 130),
                notes="M5 nut."),
        KitPart("level_insert", level_insert(1), "carrier", **{**hw, "color": (0.80, 0.62, 0.30)},
                explode=(0, 0, 125), notes="M5 heat-set insert."),
        KitPart("level_insert_b", level_insert(-1), "carrier", **{**hw, "color": (0.80, 0.62, 0.30)},
                explode=(0, 0, 25), notes="M5 heat-set insert."),
        KitPart("level_screw", level_screw(), "carrier", **hw, explode=(0, 0, 140),
                notes="M5 x 10 set screw."),
        KitPart("knife", knife(), "carrier", **{**hw, "color": STEEL}, local=[knife_in_carrier(alpha_deg)],
                explode=(0, -90, 75), notes="8 inch chef's knife, for reference."),
        KitPart("knife_handle", knife_handle(), "carrier", **{**hw, "color": (0.25, 0.2, 0.17)},
                local=[knife_in_carrier(alpha_deg)], explode=(0, -90, 75), notes="Its handle."),
    ]
    # Shown on the straight part, heel just past the end of the board so the handle hangs clear.
    locs, _ = pose(angle_deg, alpha_deg, edge_xy=(-PLATE_L / 2 - 3.0 - STRAIGHT_HEEL_X, PLATE_W / 2))
    for p in parts:
        p.placements = p.place(locs)
    return parts


def build_extras():
    """Printed parts that are not shown in the assembly: other foot bars and the edge stop."""
    extras = [KitPart(f"foot_bar_{a:g}", foot_bar(a), "carrier", UPSIDE_DOWN, color=ORANGE, filament="orange",
                      local=[Location(), Location()],
                      notes=f"Top face on the bed. Print 2 (one per jaw). Gives {a:g} degrees per side.")
              for a in FOOT_ANGLES if a != NOMINAL_ANGLE]
    extras.append(KitPart("edge_stop", edge_stop(), "carrier", FLAT,
                          notes="Floor on the bed. Sets how far the edge sticks out of the jaws."))
    return extras
