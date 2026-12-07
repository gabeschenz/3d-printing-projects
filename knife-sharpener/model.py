"""Parametric model of a 3D-printable guided-rod knife sharpener.

The knife is clamped flat between two jaws.  A stone holder rides on an
8 mm steel guide rod, and the rod slides and swivels in a pivot on a
height-adjustable carriage.  The height of the pivot above the edge sets the
sharpening angle, so every stroke meets the edge at the same angle.  The
clamp turns 180 degrees on two ball bearings to present the other side of
the blade without unclamping the knife.

Sized for an 8 inch (205 mm) chef's knife and for the common 6 x 1 inch
stone format: 150 x 25 mm stones, usually mounted on 160 x 25 mm aluminium
blanks (Hapstone, TSPROF, Edge Pro, Venev and generic diamond plates).

Coordinate system for the assembled sharpener (millimetres):
    X  runs along the knife blade, tip toward +X
    Y  points from the column toward the user; the knife edge faces +Y
    Z  is up; the bench is Z=0

Every printed part is modelled in a local frame.  Each copy of a part
belongs to a *group* (base, tower, clamp, carriage, fork, sleeve, rod) and
the group is placed by `group_locations()` for a given sharpening pose.
That lets build.py check the whole range of motion, not just one position.

Two versions share this file.  SHARPENER_VARIANT=printed (the default) is
the all-printed sharpener.  SHARPENER_VARIANT=wood swaps the base, column
block and tower for 18 mm plywood parts, adds a small printed block for the
index plunger, and adds printed router templates and drill guides
(`build_jigs()`).  Everything above the base is the same in both.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

from build123d import (
    Box,
    Circle,
    Cone,
    Cylinder,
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
    Line,
    extrude,
    fillet,
    make_face,
)

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------

VARIANT = os.environ.get("SHARPENER_VARIANT", "printed")
if VARIANT not in ("printed", "wood"):
    raise ValueError(f"SHARPENER_VARIANT must be 'printed' or 'wood', not {VARIANT!r}")
IS_WOOD = VARIANT == "wood"

# Plywood, for the wood version.  Measure your sheet and set PLY_T to it:
# "18 mm" Baltic birch is usually 17.5 to 18.  The tower is two layers.
PLY_T = 18.0
# Bearing holes in the plywood tower.  22 mm Forstner bit; drill a test hole
# in scrap and set this to what the bit really cuts.  A loose hole is fine:
# the bearings are set in epoxy with the axle holding them in line.
WOOD_BEARING_HOLE = 22.0
WOOD_SCREW_PILOT_R = 1.6      # #8 wood screw pilot in birch plywood
WOOD_SCREW_CLEAR_R = 2.3      # #8 clearance

# Printer envelope the parts are sized for.
BED_X, BED_Y, BED_Z = 220.0, 220.0, 250.0
BED_MARGIN = 7.5

# Fits.
FIT = 0.15     # radial clearance for parts pressed or glued together
SLIDE = 0.15   # radial clearance for the rods in printed bores

# Hardware.
ROD_R = 4.0             # 8 mm steel rod: guide rod and column
M8_CLEAR_R = 4.2
M8_NUT_AF = 13.1
M5_CLEAR_R = 2.65
M5_TAP_R = 2.1          # 4.2 mm pilot: M5 screws thread straight into the plastic
INSERT_R = 3.2          # M5 heat-set insert: 6.4 mm hole
INSERT_L = 7.0          # and its depth, for a 5.8 mm short insert with room below it
M5_NUT_AF = 8.1
M5_HEAD_AF = 8.1        # hex-head M5 bolts sit in the knobs
M4_TAP_R = 1.65         # 3.3 mm pilot for M4 set screws and the stone thumbscrew
BEARING_R, BEARING_W = 11.0, 7.0      # 608 skate bearing, 22 x 8 x 7
LM8_R, LM8_LEN = 7.5, 24.0            # LM8UU linear bearing, 15 x 8 x 24
WASHER_T = 1.6

# Knife clamp.  The clamp turns about a horizontal axis along Y that lies in
# the blade's mid-plane, so the edge stays put when the clamp is flipped.
Z_AX = 130.0             # height of the clamp axis and of the blade's mid-plane
BLADE_T = 2.4            # blade thickness the jaws are drawn for
JAW_LO = Z_AX - BLADE_T / 2
JAW_HI = Z_AX + BLADE_T / 2
JAW_HALF_X = 55.0        # jaws are 110 mm long
JAW_T = 7.0              # jaw thickness at the back
JAW_TIP_T = 1.5          # and at the tip, so low angles clear the jaws
FLANGE_R = 14.0
FLANGE_Y0 = WASHER_T     # flange sits on a washer against the front bearing
FLANGE_Y1 = FLANGE_Y0 + 14.0
JAW_Y1 = 61.0            # jaw tip
JAW_CORNER = 12.0        # 45 degree chamfer on the front corners of the jaws
JAW_TAPER_Y = 35.0       # jaws are full thickness behind this line
CLAMP_SCREW_X = 38.0
CLAMP_SCREW_Y = 31.0     # the screws also act as the stop for the knife spine
LEVEL_SCREW_Y = 20.0
NUT_Y = (FLANGE_Y0 + FLANGE_Y1) / 2
# Index plunger and zero stops.  A spring plunger on the side of the tower
# (JW Winco GN 817-4-6-M8X1-CK: M8 x 1 thread 16 mm long, 4 mm pin, 6 mm
# stroke, 16 mm knob, lock-out, lock nut) pushes its pin along -X into a slot
# in the rim of the clamp flange.  Two set screws, above and below the pin,
# decide exactly where the clamp stops: they are the zero adjustment.  The
# flange has a slot on each side, one for each face of the blade.
PLUNGER_Y = 6.8
PLUNGER_PIN_R = 2.0
PLUNGER_STROKE = 6.0
PLUNGER_THREAD_L = 16.0
PLUNGER_X0 = FLANGE_R + 0.5        # pin tip when retracted, clear of the turning flange
STOP_X = 11.0                      # set screws bear on the pin this far from the axle
STOP_SLOT = 2.5                    # half-size of the slot round the pin
EAR_X1 = PLUNGER_X0 + PLUNGER_THREAD_L - 4.0     # the plunger's lock nut sits on the outer face
EAR_Z0, EAR_Z1 = Z_AX - 9.0, Z_AX + 9.0

# Tower that carries the clamp bearings.
TOWER_Y0, TOWER_Y1 = (-2 * PLY_T if IS_WOOD else -37.0), 0.0
TOWER_HALF_X = 16.0     # the top is kept low so shallow angles clear it
BASE_T = 10.0
FOOT_Z0 = BASE_T - 4.0   # the tower foot sits in a 4 mm pocket in the base

# Knife used for the assembly and the clearance checks: an 8 inch chef's knife.
KNIFE_BLADE_X0, KNIFE_TIP_X = -105.0, 100.0
KNIFE_SPINE_Y = CLAMP_SCREW_Y + 2.5
EDGE_Y = 81.0            # straight part of the edge, 20 mm proud of the jaws

# Column, carriage and pivot.
PIV_Y = -150.0           # the pivot sits on X=0, behind the middle of the clamp
COL_X = 70.0
SMOOTH_Y = -162.0        # 8 mm smooth rod
SCREW_Y = -190.0         # M8 threaded rod that sets the height
COL_TOP = 300.5          # top of the 300 mm smooth rod, which stands on the board
CAP_Z0, CAP_Z1 = 288.0, 304.0
BOSS_Z1 = BASE_T + PLY_T if IS_WOOD else 40.0    # top of the boss the column stands in
BASE_Z0 = BASE_T - PLY_T if IS_WOOD else 0.0     # underside of the base (the plywood base is the board)
ROD_Z0 = BASE_Z0 + 1.0                        # bottom of the threaded rod, in a nut under the base
THREADED_ROD_LEN = round((CAP_Z1 + 7.0 - ROD_Z0) / 10.0) * 10
# Heights below the pivot point.
FORK_TOP = -34.0
FORK_BOT = -42.0
ARM_BOT = -54.0
CARRIAGE_BOT = -96.0
KNOB_BOT = -108.0
SLEEVE_HALF_L = 30.0
SLEEVE_HALF_W = 15.5
SLEEVE_HALF_H = 11.5
EAR_IN = SLEEVE_HALF_W + 1.0
EAR_OUT = EAR_IN + 6.0

# Guide rod and stone holder, in the rod's own frame: X along the rod toward
# the handle, origin at the rod's front end, Z up from the rod axis.
ROD_LEN = 600.0
STONE_L, STONE_W, STONE_T = 160.0, 25.0, 7.0   # 160 x 25 blank and stone, 7 mm in all
# Budget diamond plates are bare 2 mm steel, 150 x 20 or 150 x 25 mm.  The
# printed carrier stands in for an aluminium blank: the plate is taped into a
# shallow recess that centres a 20 mm plate.
PLATE_L, PLATE_W, PLATE_THK = 150.0, 20.0, 2.0
CARRIER_RECESS = 0.6
CARRIER_T = STONE_T - PLATE_THK + CARRIER_RECESS
PLATE_TOP = -7.0
PLATE_T = 5.0
PLATE_BOT = PLATE_TOP - PLATE_T                 # the back of the stone rests here
CHANNEL_HALF_W = 13.25                          # takes stones up to 26.5 mm wide
LIP_DEPTH = 2.5
END_DEPTH = 4.5                                 # stones must be at least 5 mm thick
HOLDER_X1 = -40.0
FRONT_WALL = 5.0
STONE_X1 = HOLDER_X1 - FRONT_WALL
STONE_X0 = STONE_X1 - STONE_L
SLIDER_L = 8.0
ABUT_X1 = STONE_X0 - SLIDER_L - 5.0             # 5 mm of thumbscrew travel
HOLDER_X0 = ABUT_X1 - 8.0
STONE_FACE_OFFSET = -(PLATE_BOT - STONE_T)      # rod axis to stone face
THUMB_Z = PLATE_BOT - END_DEPTH / 2

# Colours: a dark frame with orange controls, like most commercial sharpeners.
BLACK = (0.18, 0.19, 0.21)
ORANGE = (0.93, 0.42, 0.13)
STEEL = (0.72, 0.74, 0.77)
HARDWARE = (0.45, 0.47, 0.50)
STONE_COL = (0.36, 0.52, 0.62)
WOOD = (0.62, 0.42, 0.24)

# --------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------


def xcyl(r, x0, x1, y=0.0, z=0.0):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def ycyl(r, y0, y1, x=0.0, z=0.0):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def zcyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def poly(*pts):
    """Polygon through the given points, always wound counter-clockwise."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts = pts[::-1]
    return Polygon(*pts, align=None)


def prism_xy(sketch, z0, z1):
    return Pos(0, 0, z0) * extrude(sketch, amount=z1 - z0)


def prism_xz(sketch, y0, y1):
    """Extrude a sketch drawn as (X, Z) from y0 to y1."""
    plane = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * sketch, amount=y1 - y0, dir=(0, -1, 0))


def prism_yz(sketch, x0, x1):
    """Extrude a sketch drawn as (Y, Z) from x0 to x1."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * sketch, amount=x1 - x0, dir=(1, 0, 0))


def hex_z(af, z0, z1, x=0.0, y=0.0, rotation=0.0):
    """Hexagonal prism along Z, af across the flats."""
    return prism_xy(Pos(x, y) * RegularPolygon(af / 2, 6, major_radius=False, rotation=rotation), z0, z1)


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    """Box with its vertical edges rounded."""
    sk = Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)
    sk = fillet(sk.vertices(), r)
    return prism_xy(sk, z0, z1)


def edge_y(x):
    """Y of the chef's knife edge at position x along the blade: straight, then the belly up to the tip."""
    if x <= 20.0:
        return EDGE_Y
    t = (x - 20.0) / (KNIFE_TIP_X - 20.0)
    return EDGE_Y - 29.0 * t * t


# --------------------------------------------------------------------------
# Base and column
# --------------------------------------------------------------------------

# The base is two prints joined by a lap joint: the front carries the tower,
# the rear carries the column.  It is too long for a 220 mm bed in one piece.
FRONT_OUTLINE = [(-62, 44), (62, 44), (62, -45), (25, -75), (25, -115), (-25, -115), (-25, -75), (-62, -45)]
REAR_OUTLINE = [(-25, -85), (25, -85), (25, -118), (95, -150), (95, -210), (40, -210), (-25, -150)]
LAP_Y0, LAP_Y1 = -115.0, -85.0
LAP_BOLTS = [(-12, -100), (12, -100)]
TOWER_SCREWS = [(-12, -32), (12, -32), (-22, 2), (22, 2)]
FRONT_MOUNTS = [(-54, 36), (54, 36), (-54, -40), (54, -40)]
REAR_MOUNTS = [(87, -202), (-14, -140)]


def _plate(outline):
    return prism_xy(fillet(poly(*outline).vertices(), 6), 0, BASE_T)


def base_front():
    b = _plate(FRONT_OUTLINE)
    b -= box(-30, 30, LAP_Y0 - 1, LAP_Y1 + FIT, BASE_T / 2, BASE_T + 1)          # lap: top half removed
    b -= box(-26 - FIT, 26 + FIT, TOWER_Y0 - FIT, 6 + FIT, FOOT_Z0, BASE_T + 1)  # tower foot pocket
    for x, y in TOWER_SCREWS:
        b -= zcyl(M5_CLEAR_R, -1, BASE_T, x, y)
        b -= zcyl(4.8, -1, 3.0, x, y)                       # head counterbore, underneath
    for x, y in LAP_BOLTS:
        b -= zcyl(M5_CLEAR_R, -1, BASE_T, x, y)
        b -= hex_z(M5_NUT_AF, -1, 4.0, x, y)                # nut pocket, underneath
    for x, y in FRONT_MOUNTS:
        b -= zcyl(2.3, -1, BASE_T + 1, x, y) + _countersink(x, y)
    return b


def base_rear():
    b = _plate(REAR_OUTLINE)
    b -= box(-30, 30, LAP_Y0 - FIT, LAP_Y1 + 1, -1, BASE_T / 2)                  # lap: bottom half removed
    b += rounded_box(COL_X - 14, COL_X + 14, SCREW_Y - 14, SMOOTH_Y + 14, BASE_T - 1, BOSS_Z1, 6)
    for x, y in LAP_BOLTS:
        b -= zcyl(M5_CLEAR_R, 0, BASE_T + 1, x, y)         # M5 x 10, head on top, nut underneath
    # Column sockets: the smooth rod is a press fit, the threaded rod runs into a captive nut.
    b -= zcyl(ROD_R + 0.02, -1, BOSS_Z1 + 1, COL_X, SMOOTH_Y)
    b -= zcyl(M8_CLEAR_R, -1, BOSS_Z1 + 1, COL_X, SCREW_Y)
    b -= hex_z(M8_NUT_AF, -1, 7.0, COL_X, SCREW_Y)
    for x, y in REAR_MOUNTS:
        b -= zcyl(2.3, -1, BASE_T + 1, x, y) + _countersink(x, y)
    return b


def _countersink(x, y):
    return Pos(x, y, BASE_T - 2.5 + 1.3) * Cone(2.3, 4.8, 2.6)


def column_cap():
    c = rounded_box(COL_X - 12, COL_X + 12, SCREW_Y - 12, SMOOTH_Y + 12, CAP_Z0, CAP_Z1, 6)
    c -= zcyl(ROD_R + 0.05, CAP_Z0 - 1, COL_TOP + 0.5, COL_X, SMOOTH_Y)
    c -= zcyl(M8_CLEAR_R, CAP_Z0 - 1, CAP_Z1 + 1, COL_X, SCREW_Y)
    return c


def smooth_rod():
    return zcyl(ROD_R - 0.01, COL_TOP - 300.0, COL_TOP, COL_X, SMOOTH_Y)


def threaded_rod():
    return zcyl(ROD_R - 0.01, ROD_Z0, CAP_Z1 + 7.0, COL_X, SCREW_Y)


# --------------------------------------------------------------------------
# Wood version: plywood base, column block and tower, printed plunger block
# --------------------------------------------------------------------------

# One plywood panel replaces both printed base halves and the board they
# were screwed to.  Its top is at the same height as the printed base, so
# nothing above it moves.
WOOD_OUTLINE = [(-62, 44), (62, 44), (62, -60), (100, -125), (100, -215),
                (35, -215), (-30, -150), (-30, -70), (-62, -45)]
WOOD_CORNER_R = 8.0
# #8 wood screws up through the base: four into the tower (one per layer at
# each end, away from the glue line) and two into the column block.
TOWER_WOOD_SCREWS = [(sx * 32.0, y) for sx in (-1, 1) for y in (TOWER_Y0 / 4, TOWER_Y0 * 3 / 4)]
BLOCK_WOOD_SCREWS = [(COL_X - 10, (SMOOTH_Y + SCREW_Y) / 2), (COL_X + 10, (SMOOTH_Y + SCREW_Y) / 2)]
WOOD_FEET = [(-50, 32), (50, 32), (-18, -140), (88, -203)]
BLOCK_OUTLINE = (COL_X - 16, COL_X + 16, SCREW_Y - 14, SMOOTH_Y + 14)
# Side profile of the tower (X, Z): wide on the base, 32 mm wide at the top
# like the printed tower, so the rod still clears it at low angles.
TOWER_FOOT_HALF_X = 45.0
TOWER_PROFILE = [(-TOWER_FOOT_HALF_X, BASE_T), (TOWER_FOOT_HALF_X, BASE_T), (TOWER_FOOT_HALF_X, BASE_T + 20),
                 (TOWER_HALF_X, Z_AX - 35), (TOWER_HALF_X, Z_AX), (-TOWER_HALF_X, Z_AX),
                 (-TOWER_HALF_X, Z_AX - 35), (-TOWER_FOOT_HALF_X, BASE_T + 20)]
# The plunger block screws to the tower's +X face with two #8 x 1 in screws.
PB_Z0 = Z_AX - 26.0
PB_SCREW_Z = Z_AX - 18.0
PB_SCREWS_Y = (TOWER_Y0 / 4, TOWER_Y0 * 3 / 4)


def _countersink_below(x, y, z_bottom):
    return Pos(x, y, z_bottom - 0.5 + 1.5) * Cone(5.1, 2.3, 3.0)


def plywood_base():
    b = prism_xy(fillet(poly(*WOOD_OUTLINE).vertices(), WOOD_CORNER_R), BASE_Z0, BASE_T)
    b -= zcyl(ROD_R, BASE_Z0 - 1, BASE_T + 1, COL_X, SMOOTH_Y)            # 8 mm drill, rod pressed in
    b -= zcyl(M8_CLEAR_R, BASE_Z0 - 1, BASE_T + 1, COL_X, SCREW_Y)
    b -= hex_z(M8_NUT_AF, BASE_Z0 - 1, BASE_Z0 + 7.0, COL_X, SCREW_Y)     # nut set in epoxy underneath
    for x, y in TOWER_WOOD_SCREWS + BLOCK_WOOD_SCREWS:
        b -= zcyl(WOOD_SCREW_CLEAR_R, BASE_Z0 - 1, BASE_T + 1, x, y) + _countersink_below(x, y, BASE_Z0)
    return b


def column_block():
    """One layer of plywood glued and screwed to the base; the column rods go through both."""
    b = rounded_box(*BLOCK_OUTLINE, BASE_T, BOSS_Z1, 6)
    b -= zcyl(ROD_R, BASE_T - 1, BOSS_Z1 + 1, COL_X, SMOOTH_Y)
    b -= zcyl(M8_CLEAR_R, BASE_T - 1, BOSS_Z1 + 1, COL_X, SCREW_Y)
    for x, y in BLOCK_WOOD_SCREWS:
        b -= zcyl(WOOD_SCREW_PILOT_R, BASE_T - 1, BOSS_Z1 - 3, x, y)
    return b


def wood_tower():
    """Two layers of plywood glued face to face, faces square to the clamp axle."""
    t = prism_xz(poly(*TOWER_PROFILE), TOWER_Y0, TOWER_Y1)
    t += ycyl(TOWER_HALF_X, TOWER_Y0, TOWER_Y1, z=Z_AX)
    r = WOOD_BEARING_HOLE / 2
    t -= ycyl(r, -BEARING_W, 1, z=Z_AX)                                   # Forstner, 7 mm deep, each face
    t -= ycyl(r, TOWER_Y0 - 1, TOWER_Y0 + BEARING_W, z=Z_AX)
    t -= ycyl(7.0, TOWER_Y0 + 1, -1, z=Z_AX)                              # 14 mm through for the spacer
    for x, y in TOWER_WOOD_SCREWS:
        t -= zcyl(WOOD_SCREW_PILOT_R, BASE_T - 1, BASE_T + 22, x, y)
    for y in PB_SCREWS_Y:
        t -= xcyl(WOOD_SCREW_PILOT_R, TOWER_HALF_X - 16, TOWER_HALF_X + 1, y, PB_SCREW_Z)
    return t


def plunger_block():
    """Printed block on the side of the plywood tower that carries the index plunger.

    The front part is the same as the ear on the printed tower; the rear part
    reaches down past the bearing so its two screws miss the bearing holes.
    """
    t = box(TOWER_HALF_X, EAR_X1, TOWER_Y0, PLUNGER_Y + 6.5, EAR_Z0, EAR_Z1)
    t += box(TOWER_HALF_X, EAR_X1, TOWER_Y0, TOWER_Y1, PB_Z0, EAR_Z1)
    t -= xcyl(4.1, PLUNGER_X0 - 1, EAR_X1 + 1, PLUNGER_Y, Z_AX)
    nut_x = PLUNGER_X0 + 3.0
    t -= prism_yz(Pos(PLUNGER_Y, Z_AX) * RegularPolygon(M8_NUT_AF / 2, 6, major_radius=False, rotation=30),
                  nut_x, nut_x + 6.8)
    t -= box(nut_x, nut_x + 6.8, PLUNGER_Y - M8_NUT_AF / 2, PLUNGER_Y + M8_NUT_AF / 2, Z_AX, EAR_Z1 + 1)
    for y in PB_SCREWS_Y:
        t -= xcyl(WOOD_SCREW_CLEAR_R, TOWER_HALF_X - 1, EAR_X1 + 1, y, PB_SCREW_Z)
        t -= Pos(EAR_X1 - 1.3, y, PB_SCREW_Z) * Rot(0, 90, 0) * Cone(2.3, 4.8, 2.6)
    return t


def wood_screw(length):
    """#8 flat-head wood screw, pointing +Z from its head at Z=0."""
    r = WOOD_SCREW_PILOT_R - 0.05          # drawn at the pilot size: the thread cuts into the wood
    s = Cone(4.4, r, 2.6, align=None)
    s += Pos(0, 0, 2.6) * Cylinder(r, length - 2.6, align=None)
    return s


# --------------------------------------------------------------------------
# Wood version: router templates and drill guides (printed, not assembled)
# --------------------------------------------------------------------------

TEMPLATE_T = 6.0          # thick enough for a flush-trim bit's bearing to ride on
MARK_R = 1.5              # 3 mm holes for an awl or a 3 mm pilot drill


def tower_template():
    """Router template for one tower layer, drawn flat (X, Y = tower X, Z).

    Tape it to a blank cut 2 to 3 mm oversize and trim with a flush-trim bit.
    The marking holes give the bearing centre and the base screw pilots.
    """
    prof = [(x, z) for x, z in TOWER_PROFILE]
    t = prism_xy(poly(*prof), 0, TEMPLATE_T)
    t += zcyl(TOWER_HALF_X, 0, TEMPLATE_T, 0, Z_AX)
    t -= zcyl(MARK_R, -1, TEMPLATE_T + 1, 0, Z_AX)
    # Handle: a grip slot so fingers stay off the bit.
    t -= rounded_box(-20, 20, BASE_T + 30, BASE_T + 45, -1, TEMPLATE_T + 1, 7)
    return t


def column_drill_guide():
    """Drill guide that sits flush on the column block and keeps both column holes square.

    Its outline matches the block, so it is also the template for the block.
    Clamp it on the glued-up block and base, and drill 8 mm through both.
    """
    h = 40.0
    g = rounded_box(*BLOCK_OUTLINE, 0, h, 6)
    g -= zcyl(ROD_R + 0.1, -1, h + 1, COL_X, SMOOTH_Y)
    g -= zcyl(ROD_R + 0.1, -1, h + 1, COL_X, SCREW_Y)      # 8 mm here too, opened to 8.5 mm after
    # Lip that hooks over the back edge of the block, so the guide cannot slide.
    g += box(BLOCK_OUTLINE[0], BLOCK_OUTLINE[1], BLOCK_OUTLINE[2] - 4, BLOCK_OUTLINE[2], -PLY_T + 2, h)
    return g


def tower_drill_guide():
    """Forstner guide for the bearing holes: a ring that sits on a tower layer's face.

    Locates the bit on the template's centre mark and keeps it square when
    drilling by hand.  On a drill press it is not needed.
    """
    h = 30.0
    r = WOOD_BEARING_HOLE / 2 + 0.25
    g = zcyl(r + 10, 0, h) - zcyl(r, -1, h + 1)
    # Two flats that line up with the layer's sides at the top of the tower.
    g -= box(TOWER_HALF_X, 60, -60, 60, -1, h + 1) + box(-60, -TOWER_HALF_X, -60, 60, -1, h + 1)
    return g


# --------------------------------------------------------------------------
# Tower, bearings and axle
# --------------------------------------------------------------------------


def tower():
    t = box(-TOWER_HALF_X, TOWER_HALF_X, TOWER_Y0, TOWER_Y1, FOOT_Z0, Z_AX)
    t += ycyl(TOWER_HALF_X, TOWER_Y0, TOWER_Y1, z=Z_AX)
    t += box(-26, 26, TOWER_Y0, 6, FOOT_Z0, 18)                     # foot
    # Ear for the index plunger, full depth so it prints without support.
    t += box(TOWER_HALF_X - 2, EAR_X1, TOWER_Y0, 1.2, EAR_Z0, EAR_Z1)
    t += box(PLUNGER_X0, EAR_X1, TOWER_Y0, PLUNGER_Y + 6.5, EAR_Z0, EAR_Z1)
    # Bearing seats, one in each face, with a shoulder between them.
    t -= ycyl(BEARING_R + 0.05, -BEARING_W, 1, z=Z_AX)
    t -= ycyl(BEARING_R + 0.05, TOWER_Y0 - 1, TOWER_Y0 + BEARING_W, z=Z_AX)
    t -= ycyl(7.0, TOWER_Y0 + 1, -1, z=Z_AX)
    # Plunger: through hole, and an M8 x 1 nut dropped into a slot from the top.
    t -= xcyl(4.1, PLUNGER_X0 - 1, EAR_X1 + 1, PLUNGER_Y, Z_AX)
    nut_x = PLUNGER_X0 + 3.0
    t -= prism_yz(Pos(PLUNGER_Y, Z_AX) * RegularPolygon(M8_NUT_AF / 2, 6, major_radius=False, rotation=30),
                  nut_x, nut_x + 6.8)
    t -= box(nut_x, nut_x + 6.8, PLUNGER_Y - M8_NUT_AF / 2, PLUNGER_Y + M8_NUT_AF / 2, Z_AX, EAR_Z1 + 1)
    for x, y in TOWER_SCREWS:
        t -= zcyl(M5_TAP_R, FOOT_Z0 - 1, FOOT_Z0 + 11, x, y)
    return t


def axle_spacer():
    """Tube between the inner races, so tightening the axle clamps the races and not the tower."""
    return ycyl(5.75, TOWER_Y0 + BEARING_W, -BEARING_W, z=Z_AX) - ycyl(M8_CLEAR_R, TOWER_Y0, 1, z=Z_AX)


def bearing(y0):
    return ycyl(BEARING_R, y0, y0 + BEARING_W, z=Z_AX) - ycyl(ROD_R, y0 - 1, y0 + BEARING_W + 1, z=Z_AX)


def axle_bolt():
    """M8 x 50 hex bolt from the back, threaded into a nut captured in the clamp flange."""
    y_head = TOWER_Y0 - WASHER_T
    b = ycyl(6.5, y_head - 5.3, y_head, z=Z_AX)
    b += ycyl(8.0, y_head, TOWER_Y0, z=Z_AX)                           # washer
    b += ycyl(ROD_R - 0.01, y_head, y_head + 50.0, z=Z_AX)
    b += ycyl(8.0, 0, WASHER_T, z=Z_AX) - ycyl(4.2, -1, 3, z=Z_AX)     # front washer
    return b


def index_plunger():
    """The spring plunger, pin pushed in.  Pin, thread, lock nut, hex collar and knob."""
    y, z = PLUNGER_Y, Z_AX
    tip = PLUNGER_X0 - PLUNGER_STROKE
    p = xcyl(PLUNGER_PIN_R, tip, PLUNGER_X0, y, z)
    p += xcyl(3.99, PLUNGER_X0, PLUNGER_X0 + PLUNGER_THREAD_L, y, z)
    p += xcyl(7.0, EAR_X1, EAR_X1 + 4.0, y, z)                               # lock nut
    p += xcyl(5.5, PLUNGER_X0 + PLUNGER_THREAD_L, PLUNGER_X0 + PLUNGER_THREAD_L + 5.0, y, z)
    k0 = PLUNGER_X0 + PLUNGER_THREAD_L + 5.0
    return p + xcyl(8.0, k0, k0 + 14.0, y, z)


def stop_screw(sx, sz):
    """M5 x 8 set screw in the flange rim, its tip resting on the plunger pin."""
    rim = math.sqrt(FLANGE_R ** 2 - STOP_X ** 2)
    z_tip = Z_AX + sz * PLUNGER_PIN_R
    z_out = Z_AX + sz * (rim - 0.3)
    return zcyl(M5_TAP_R - 0.05, *sorted((z_tip, z_out)), sx * STOP_X, PLUNGER_Y)

# --------------------------------------------------------------------------
# Knife clamp (modelled at flip angle 0)
# --------------------------------------------------------------------------


def jaw_corner_cuts(z0, z1):
    """Take the front outer corners off the jaws so the stone clears them near the tip and heel."""
    cut = Part()
    for s in (1, -1):
        tri = poly((s * (JAW_HALF_X - JAW_CORNER), JAW_Y1 + 1), (s * (JAW_HALF_X + 1), JAW_Y1 + 1),
                   (s * (JAW_HALF_X + 1), JAW_Y1 - JAW_CORNER - 1))
        cut += prism_xy(tri, z0, z1)
    return cut


def jaw_end_chamfers(face_z, outward):
    """Chamfer the outer face of the jaws along both ends.  outward is +1 for the top face, -1 for the bottom."""
    cut = Part()
    for s in (1, -1):
        tri = poly((s * (JAW_HALF_X - 6), face_z + outward), (s * (JAW_HALF_X + 1), face_z + outward),
                   (s * (JAW_HALF_X + 1), face_z - outward * 6))
        cut += prism_xz(tri, 0, JAW_Y1 + 1)
    return cut


def clamp_body():
    """The flange that rides on the axle plus the lower jaw."""
    c = ycyl(FLANGE_R, FLANGE_Y0, FLANGE_Y1, z=Z_AX)
    jaw = poly((FLANGE_Y1 - 0.5, JAW_LO), (JAW_Y1, JAW_LO), (JAW_Y1, JAW_LO - JAW_TIP_T),
               (JAW_TAPER_Y, JAW_LO - JAW_T), (FLANGE_Y1 - 0.5, JAW_LO - JAW_T))
    c += prism_yz(jaw, -JAW_HALF_X, JAW_HALF_X)
    rib = poly((FLANGE_Y1 - 0.5, Z_AX - FLANGE_R + 1.5), (FLANGE_Y1 - 0.5, JAW_LO - JAW_T + 0.1),
               (JAW_TAPER_Y, JAW_LO - JAW_T + 0.1))
    c += prism_yz(rib, -5, 5)
    # Axle bore and the M8 nut, slid in from the side.
    c -= ycyl(M8_CLEAR_R, FLANGE_Y0 - 1, FLANGE_Y1 - 0.5, z=Z_AX)
    nut = RegularPolygon(M8_NUT_AF / 2 + 0.1, 6, major_radius=False)
    c -= prism_xz(Pos(0, Z_AX) * nut, NUT_Y - 3.4, NUT_Y + 3.4)
    c -= box(-M8_NUT_AF / 2 - 0.1, M8_NUT_AF / 2 + 0.1, NUT_Y - 3.4, NUT_Y + 3.4, Z_AX, Z_AX + FLANGE_R + 1)
    # A slot for the plunger pin on each side of the rim, with a stop screw above and below it.
    for sx in (1, -1):
        x0, x1 = sorted((sx * (PLUNGER_X0 - PLUNGER_STROKE - 0.5), sx * (FLANGE_R + 1)))
        c -= box(x0, x1, PLUNGER_Y - STOP_SLOT, PLUNGER_Y + STOP_SLOT, Z_AX - STOP_SLOT, Z_AX + STOP_SLOT)
        c -= zcyl(M5_TAP_R, Z_AX - FLANGE_R - 1, Z_AX + FLANGE_R + 1, sx * STOP_X, PLUNGER_Y)
    for x in (-CLAMP_SCREW_X, CLAMP_SCREW_X):
        c -= zcyl(M5_CLEAR_R, JAW_LO - JAW_T - 1, JAW_LO + 1, x, CLAMP_SCREW_Y)
        c -= hex_z(M5_NUT_AF, JAW_LO - JAW_T - 1, JAW_LO - JAW_T + 4.2, x, CLAMP_SCREW_Y, rotation=30)
    return c - jaw_corner_cuts(JAW_LO - JAW_T - 1, JAW_LO + 0.5) - jaw_end_chamfers(JAW_LO - JAW_T, -1)


def clamp_jaw():
    """Upper jaw.  It rocks on the levelling screw at the back, so set that screw to the blade thickness."""
    prof = poly((FLANGE_Y1 + 0.5, JAW_HI), (JAW_Y1, JAW_HI), (JAW_Y1, JAW_HI + JAW_TIP_T),
                (JAW_TAPER_Y, JAW_HI + JAW_T), (FLANGE_Y1 + 0.5, JAW_HI + JAW_T))
    j = prism_yz(prof, -JAW_HALF_X, JAW_HALF_X)
    for x in (-CLAMP_SCREW_X, CLAMP_SCREW_X):
        j -= zcyl(M5_CLEAR_R, JAW_HI - 1, JAW_HI + JAW_T + 1, x, CLAMP_SCREW_Y)
    j -= zcyl(INSERT_R, JAW_HI - 1, JAW_HI + JAW_T + 1, 0, LEVEL_SCREW_Y)     # heat-set insert
    return j - jaw_corner_cuts(JAW_HI - 0.5, JAW_HI + JAW_T + 1) - jaw_end_chamfers(JAW_HI + JAW_T, 1)


def clamp_screw():
    """M5 x 20 button head, nut captured flush in the lower jaw."""
    top = JAW_HI + JAW_T
    return zcyl(2.5, JAW_LO - JAW_T, top, CLAMP_SCREW_X, CLAMP_SCREW_Y) + zcyl(4.75, top, top + 2.75, CLAMP_SCREW_X, CLAMP_SCREW_Y)


def level_screw():
    """M5 x 10 set screw: its tip rests on the lower jaw."""
    return zcyl(2.45, JAW_LO, JAW_LO + 10.0, 0, LEVEL_SCREW_Y)


def knife():
    """An 8 inch chef's knife: 205 mm blade, 2.4 mm thick, with a bevelled edge.  Not printed."""
    n = 24
    edge = [(KNIFE_BLADE_X0 + (KNIFE_TIP_X - KNIFE_BLADE_X0) * i / n, 0.0) for i in range(n + 1)]
    edge = [(x, edge_y(x)) for x, _ in edge]
    spine = [(KNIFE_TIP_X - 2, edge_y(KNIFE_TIP_X) - 1.0), (60.0, KNIFE_SPINE_Y + 4.0), (20.0, KNIFE_SPINE_Y)]
    outline = make_face([Spline(*edge), Spline(edge[-1], *spine[:2]), Line(spine[1], spine[2]),
                         Line(spine[2], (KNIFE_BLADE_X0, KNIFE_SPINE_Y)), Line((KNIFE_BLADE_X0, KNIFE_SPINE_Y), edge[0])])
    # Flat stock with an 8 mm wide bevel on each face along the edge.
    from build123d import offset
    half = BLADE_T / 2
    blade = Pos(0, 0, Z_AX - half) * extrude(offset(outline, -8.0), amount=BLADE_T)
    thin = Pos(0, 0, Z_AX - 0.15) * extrude(outline, amount=0.3)
    blade += thin
    # Bolster and handle behind the heel.
    hy = KNIFE_SPINE_Y + 9.0
    blade += box(KNIFE_BLADE_X0 - 12, KNIFE_BLADE_X0, KNIFE_SPINE_Y - 1, hy + 9, Z_AX - 5, Z_AX + 5)
    blade += Pos(KNIFE_BLADE_X0 - 12, hy, Z_AX) * Rot(0, -90, 0) * _handle_solid()
    return blade


def _handle_solid():
    from build123d import Ellipse, loft
    return loft([Plane.XY.offset(z) * Ellipse(sy, sx) for z, sx, sy in ((0, 11, 8), (60, 12.5, 9.5), (118, 13.5, 10.5))])


# --------------------------------------------------------------------------
# Carriage (modelled with the pivot point at Z=0)
# --------------------------------------------------------------------------


def carriage():
    c = rounded_box(COL_X - 12, COL_X + 12, SCREW_Y - 12, SMOOTH_Y + 12, CARRIAGE_BOT, FORK_BOT, 5)
    sk = Pos(COL_X / 2 - 4, PIV_Y) * Rectangle(COL_X - 8 + 0.01, 30) + Pos(0, PIV_Y) * Circle(22)
    c += prism_xy(sk, ARM_BOT, FORK_BOT)
    # Web under the arm so it does not droop.
    web = poly((4, ARM_BOT), (COL_X - 12, ARM_BOT), (COL_X - 12, CARRIAGE_BOT + 6))
    c += prism_xz(web, PIV_Y - 5, PIV_Y + 5)
    c -= zcyl(ROD_R + SLIDE, CARRIAGE_BOT - 1, FORK_BOT + 1, COL_X, SMOOTH_Y)
    c -= zcyl(4.75, CARRIAGE_BOT - 1, FORK_BOT + 1, COL_X, SCREW_Y)
    c -= zcyl(M5_CLEAR_R, ARM_BOT - 1, FORK_BOT + 1, 0, PIV_Y)                # yaw bolt
    # Lock screw: a knob on the outside presses the screw tip against the smooth rod.
    lz = (CARRIAGE_BOT + ARM_BOT) / 2
    c -= xcyl(M5_CLEAR_R, COL_X, COL_X + 13, SMOOTH_Y, lz)
    c -= prism_yz(Pos(SMOOTH_Y, lz) * RegularPolygon(M5_NUT_AF / 2, 6, major_radius=False, rotation=30), 75.5, 79.8)
    c -= box(75.5, 79.8, SMOOTH_Y - M5_NUT_AF / 2, SMOOTH_Y + M5_NUT_AF / 2, lz, FORK_BOT + 1)
    return c


CARRIAGE_LOCK_Z = (CARRIAGE_BOT + ARM_BOT) / 2


def height_knob():
    """Knurled wheel with a captive M8 nut.  The carriage rests on it; turning it raises or lowers the pivot."""
    k = zcyl(22, KNOB_BOT, CARRIAGE_BOT, COL_X, SCREW_Y)
    for i in range(24):
        a = 2 * math.pi * i / 24
        k -= zcyl(2.0, KNOB_BOT - 1, CARRIAGE_BOT + 1, COL_X + 23.2 * math.cos(a), SCREW_Y + 23.2 * math.sin(a))
    k -= zcyl(M8_CLEAR_R, KNOB_BOT - 1, CARRIAGE_BOT + 1, COL_X, SCREW_Y)
    k -= hex_z(M8_NUT_AF, CARRIAGE_BOT - 6.6, CARRIAGE_BOT + 1, COL_X, SCREW_Y)
    return k


def carriage_lock_screw():
    """M5 x 12 hex bolt in a knob."""
    x0 = COL_X + 12.5
    return xcyl(M5_TAP_R - 0.05, COL_X + ROD_R + 0.1, x0, SMOOTH_Y, CARRIAGE_LOCK_Z) + \
        xcyl(3.99, x0, x0 + 3.5, SMOOTH_Y, CARRIAGE_LOCK_Z)


def yaw_bolt():
    """M5 x 25 flat-ish socket head from the top of the fork, nyloc nut under the arm."""
    return zcyl(2.5, ARM_BOT - 6, FORK_TOP, 0, PIV_Y) + zcyl(4.25, FORK_TOP - 3.5, FORK_TOP, 0, PIV_Y)


# --------------------------------------------------------------------------
# Pivot: the fork turns about a vertical bolt (yaw), the sleeve turns in the
# fork about a horizontal axis (pitch), and the guide rod slides through two
# linear bearings in the sleeve.  Both are modelled at the pivot point, with
# the rod pointing along +X.
# --------------------------------------------------------------------------


def fork():
    f = zcyl(22, FORK_BOT, FORK_TOP)
    for s in (1, -1):
        y0, y1 = sorted((s * EAR_IN, s * EAR_OUT))
        f += box(-11, 11, y0, y1, FORK_TOP - 0.5, 0)
        f += ycyl(11, y0, y1)
        f -= ycyl(M5_CLEAR_R, y0 - 1, y1 + 1)
    f -= zcyl(M5_CLEAR_R, FORK_BOT - 1, FORK_TOP + 1)
    f -= zcyl(4.5, FORK_TOP - 3.6, FORK_TOP + 1)        # recess for the yaw bolt head
    return f


def rod_sleeve():
    s = box(-SLEEVE_HALF_L, SLEEVE_HALF_L, -SLEEVE_HALF_W, SLEEVE_HALF_W, -SLEEVE_HALF_H, SLEEVE_HALF_H)
    s = fillet(s.edges().filter_by(lambda e: abs(e.tangent_at(0.5).X) > 0.9), 3)
    s -= xcyl(4.5, -SLEEVE_HALF_L - 1, SLEEVE_HALF_L + 1)
    s -= xcyl(LM8_R + 0.1, SLEEVE_HALF_L - LM8_LEN, SLEEVE_HALF_L + 1)
    s -= xcyl(LM8_R + 0.1, -SLEEVE_HALF_L - 1, -SLEEVE_HALF_L + LM8_LEN)
    for sgn in (1, -1):                                  # heat-set inserts for the pitch screws
        y0, y1 = sorted((sgn * (SLEEVE_HALF_W - INSERT_L), sgn * (SLEEVE_HALF_W + 1)))
        s -= ycyl(INSERT_R, y0, y1)
    return s


def _insert_z():
    """M5 heat-set insert, 5.8 mm long, top face at Z=0 and body along +Z."""
    return zcyl(INSERT_R, 0, 5.8) - zcyl(2.5, -1, 7)


def heat_insert():
    """Insert in the +Y face of the sleeve."""
    return Pos(0, SLEEVE_HALF_W, 0) * Rot(90, 0, 0) * _insert_z()


def linear_bearing(x0):
    return xcyl(LM8_R, x0, x0 + LM8_LEN) - xcyl(ROD_R, x0 - 1, x0 + LM8_LEN + 1)


def pitch_bolt(sign):
    """M5 x 12 socket head through the fork ear into a heat-set insert in the sleeve."""
    y_head = sign * EAR_OUT
    shank = ycyl(2.45, *sorted((y_head - sign * 12.0, y_head)))
    head = ycyl(4.25, *sorted((y_head, y_head + sign * 5.0)))
    return shank + head


# --------------------------------------------------------------------------
# Guide rod, stone holder and stone (rod frame)
# --------------------------------------------------------------------------


def guide_rod():
    return xcyl(ROD_R - 0.01, -ROD_LEN, 0)


def stone_holder():
    w = CHANNEL_HALF_W + 3.0
    h = box(HOLDER_X0, HOLDER_X1, -w, w, PLATE_BOT, PLATE_TOP)                         # backing plate
    h += box(HOLDER_X0, HOLDER_X1, -7.5, 7.5, PLATE_TOP - 0.1, 7.5)                     # spine round the rod
    for s in (1, -1):
        y0, y1 = sorted((s * CHANNEL_HALF_W, s * w))
        h += box(HOLDER_X0, HOLDER_X1, y0, y1, PLATE_BOT - LIP_DEPTH, PLATE_BOT + 0.1)  # side lips
    h += box(STONE_X1, HOLDER_X1, -w, w, PLATE_BOT - END_DEPTH, PLATE_BOT + 0.1)        # fixed front stop
    h += box(HOLDER_X0, ABUT_X1, -w, w, PLATE_BOT - END_DEPTH, PLATE_BOT + 0.1)         # thumbscrew block
    h -= xcyl(ROD_R + SLIDE, HOLDER_X0 - 1, HOLDER_X1 + 1)
    for x in (HOLDER_X1 - 25, HOLDER_X0 + 25):
        h -= zcyl(M4_TAP_R, 0, 8.5, x, 0)                                               # set screws onto the rod
    h -= xcyl(M4_TAP_R, HOLDER_X0 - 1, ABUT_X1 + 1, 0, THUMB_Z)
    edges = h.edges().filter_by(lambda e: abs(e.tangent_at(0.5).X) > 0.99 and e.center().Z > 7.4)
    return fillet(edges, 3)


def stone_slider():
    """Sliding end stop, pushed against the end of the stone by the thumbscrew."""
    x0 = STONE_X0 - SLIDER_L
    s = box(x0, STONE_X0, -(CHANNEL_HALF_W - 0.2), CHANNEL_HALF_W - 0.2, PLATE_BOT - END_DEPTH, PLATE_BOT - 0.2)
    return s - xcyl(M4_TAP_R + 0.3, x0 - 1, x0 + 4, 0, THUMB_Z)


def thumbscrew():
    """M4 x 20 socket head: tightened with the same hex key as the clamp screws."""
    x_tip = STONE_X0 - SLIDER_L + 3.5
    return xcyl(M4_TAP_R - 0.05, HOLDER_X0, x_tip, 0, THUMB_Z) + xcyl(3.5, HOLDER_X0 - 4.0, HOLDER_X0, 0, THUMB_Z)


def stone_carrier():
    """Printed blank for bare diamond plates: 160 x 25 mm, with a recess for a 150 x 20 mm plate."""
    c = box(STONE_X0, STONE_X1, -STONE_W / 2, STONE_W / 2, PLATE_BOT - CARRIER_T, PLATE_BOT)
    xm = (STONE_X0 + STONE_X1) / 2
    face = PLATE_BOT - CARRIER_T
    c -= box(xm - PLATE_L / 2 - 0.3, xm + PLATE_L / 2 + 0.3, -PLATE_W / 2 - 0.3, PLATE_W / 2 + 0.3,
             face - 1, face + CARRIER_RECESS)
    return c


def stone():
    """A bare 150 x 20 x 2 mm electroplated diamond plate.  Not printed."""
    xm = (STONE_X0 + STONE_X1) / 2
    top = PLATE_BOT - CARRIER_T + CARRIER_RECESS
    return box(xm - PLATE_L / 2, xm + PLATE_L / 2, -PLATE_W / 2, PLATE_W / 2, top - PLATE_THK, top)


def handle():
    h = Pos(-12, 0, 0) * Sphere(19)
    h -= box(5, 30, -30, 30, -30, 30)
    h -= xcyl(ROD_R + 0.08, -32, 0.5)
    return h


def rod_collar():
    """Stop at the back of the rod so it cannot pull out of the pivot."""
    x0 = -ROD_LEN + 10
    c = xcyl(11, x0, x0 + 12) - xcyl(ROD_R + SLIDE, x0 - 1, x0 + 13)
    return c - zcyl(M4_TAP_R, 0, 12, x0 + 6, 0)


KNOB_R = 7.5


def knob():
    """Fluted knob for an M5 hex-head bolt.  Top face at Z=0; the bolt points along +Z."""
    k = zcyl(KNOB_R, -14, 0)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k -= zcyl(1.8, -15, 1, (KNOB_R + 0.9) * math.cos(a), (KNOB_R + 0.9) * math.sin(a))
    k -= hex_z(M5_HEAD_AF, -3.6, 1)
    return k


# --------------------------------------------------------------------------
# Poses
# --------------------------------------------------------------------------


def about_clamp_axis(angle_deg):
    """Rotation of the clamp about its own axis (positive turns the knife tip downward)."""
    return Pos(0, 0, Z_AX) * Rot(0, angle_deg, 0) * Pos(0, 0, -Z_AX)


def pose(theta_deg=20.0, contact_x=0.0, stone_pos=0.5, flip_deg=0.0):
    """Placement of every moving group for one sharpening position.

    theta_deg   sharpening angle per side
    contact_x   where along the knife the stone touches the edge
    stone_pos   which part of the stone touches: 0 front end, 1 back end
    flip_deg    clamp rotation (0 or 180 when sharpening)

    Returns a dict of group name -> Location, and the pivot height.
    """
    th = math.radians(theta_deg)
    ex, ey, ez = contact_x, edge_y(contact_x), Z_AX
    dx, dy = ex, ey - PIV_Y
    phi = math.atan2(dx, dy)
    horiz = math.hypot(dx, dy)
    o = STONE_FACE_OFFSET
    pz = ez + (horiz * math.sin(th) + o) / math.cos(th)
    v = (math.cos(th) * math.sin(phi), math.cos(th) * math.cos(phi), -math.sin(th))
    t_e = ex * v[0] + (ey - PIV_Y) * v[1] + (ez - pz) * v[2]
    x_contact = STONE_X1 - 0.5 - stone_pos * (STONE_L - 1.0)
    t_p = t_e - x_contact
    yaw = Rot(0, 0, 90 - math.degrees(phi))
    pitch = Rot(0, theta_deg, 0)
    pivot = Pos(0, PIV_Y, pz)
    return {
        "base": Location(),
        "tower": Location(),
        "clamp": about_clamp_axis(flip_deg),
        "carriage": Pos(0, 0, pz),
        "fork": pivot * yaw,
        "sleeve": pivot * yaw * pitch,
        "rod": pivot * yaw * pitch * Pos(t_p, 0, 0),
    }, pz, t_p


NOMINAL = dict(theta_deg=20.0, contact_x=0.0, stone_pos=0.5, flip_deg=0.0)

# --------------------------------------------------------------------------
# Part registry
# --------------------------------------------------------------------------

UPSIDE_DOWN = Rot(180, 0, 0)
FRONT_UP = Rot(90, 0, 0)       # +Y points up on the bed
X_UP = Rot(0, -90, 0)          # +X points up on the bed
X_DOWN = Rot(0, 90, 0)         # -X points up on the bed
AS_IS = Rot(0, 0, 0)


@dataclass
class KitPart:
    name: str
    solid: Part
    group: str
    print_rot: Location = AS_IS
    color: tuple = BLACK
    filament: str = "black"
    printed: bool = True
    local: list = field(default_factory=lambda: [Location()])   # placement within the group
    groups: list = None                                         # per-copy group, when copies differ
    explode: list = None                                        # per-copy exploded offset (world)
    notes: str = ""
    placements: list = field(default_factory=list)              # filled in for the nominal pose

    @property
    def qty(self):
        return len(self.local)

    def group_of(self, i):
        return self.groups[i] if self.groups else self.group

    def place(self, locs):
        """Locations of every copy for a set of group locations."""
        return [locs[self.group_of(i)] * self.local[i] for i in range(self.qty)]

    def explode_for(self, i):
        if not self.explode:
            return (0.0, 0.0, 0.0)
        return self.explode[i] if isinstance(self.explode[0], (tuple, list)) else self.explode


def build_parts():
    hw = dict(color=HARDWARE, filament="hardware", printed=False)
    knob_lock = Pos(COL_X + 12.5, SMOOTH_Y, CARRIAGE_LOCK_Z) * Rot(0, -90, 0)
    parts = [
        KitPart("base_front", base_front(), "base", notes="Flat.", explode=(0, 0, -60)),
        KitPart("base_rear", base_rear(), "base", notes="Flat.", explode=(0, -40, -60)),
        KitPart("tower", tower(), "tower", FRONT_UP, notes="On its back face, bearing seats up.",
                explode=(0, -40, -10)),
        KitPart("axle_spacer", axle_spacer(), "tower", FRONT_UP, notes="Upright.", explode=(0, -40, 60)),
        KitPart("clamp_body", clamp_body(), "clamp", FRONT_UP,
                notes="Standing on the back of the flange, jaw upright. Use PETG.", explode=(0, 35, 0)),
        KitPart("clamp_jaw", clamp_jaw(), "clamp", AS_IS,
                notes="Flat face on the bed. Use PETG.", explode=(0, 35, 45)),
        KitPart("column_cap", column_cap(), "base", UPSIDE_DOWN, notes="Top face on the bed.", explode=(0, 0, 50)),
        KitPart("carriage", carriage(), "carriage", UPSIDE_DOWN,
                notes="Upside down, arm on the bed. Use PETG.", explode=(25, -15, 0)),
        KitPart("height_knob", height_knob(), "carriage", AS_IS, ORANGE, "orange",
                notes="Flat, nut pocket up.", explode=(25, -15, -35)),
        KitPart("fork", fork(), "fork", AS_IS, notes="Base on the bed, ears up.", explode=(0, -15, 25)),
        KitPart("rod_sleeve", rod_sleeve(), "sleeve", X_UP, notes="On end, bearing pocket up.",
                explode=(0, -15, 60)),
        KitPart("stone_holder", stone_holder(), "rod", UPSIDE_DOWN,
                notes="Spine on the bed, stone channel up. Use PETG.", explode=(0, 60, -40)),
        KitPart("stone_slider", stone_slider(), "rod", AS_IS, ORANGE, "orange",
                notes="Flat.", explode=(0, 60, -70)),
        KitPart("handle", handle(), "rod", X_DOWN, ORANGE, "orange",
                notes="Flat end on the bed.", explode=(0, 110, 0)),
        KitPart("rod_collar", rod_collar(), "rod", X_DOWN, ORANGE, "orange",
                notes="On end.", explode=(0, -60, 20)),
        KitPart("knob", knob(), "carriage", AS_IS, ORANGE, "orange", local=[knob_lock],
                explode=(45, 0, 0), notes="Flat, hex pocket up."),
        # Hardware, shown in the assembly and used by the clearance checks.
        KitPart("guide_rod", guide_rod(), "rod", **{**hw, "color": STEEL}, explode=(0, 0, 0),
                notes="8 mm steel rod, 600 mm."),
        KitPart("stone_carrier", stone_carrier(), "rod", AS_IS, notes="Recess down on a smooth bed (glass or "
                "smooth PEI) for the flattest face. Print one per plate.", explode=(0, 60, -85)),
        KitPart("stone", stone(), "rod", **{**hw, "color": STONE_COL}, explode=(0, 60, -110),
                notes="150 x 20 x 2 mm diamond plate, taped to a carrier. A plate on its own 160 x 25 mm "
                      "aluminium blank needs no carrier."),
        KitPart("thumbscrew", thumbscrew(), "rod", **hw, explode=(0, 60, -40), notes="M4 x 20 socket head."),
        KitPart("linear_bearing", linear_bearing(SLEEVE_HALF_L - LM8_LEN), "sleeve", **hw,
                local=[Location(), Rot(0, 0, 180)], explode=(0, -15, 60), notes="LM8UU. Buy 2."),
        KitPart("pitch_bolt", pitch_bolt(1), "sleeve", **hw, local=[Location(), Rot(0, 0, 180)],
                explode=(0, -15, 25), notes="M5 x 12 socket head. Buy 2."),
        KitPart("yaw_bolt", yaw_bolt(), "carriage", **hw, explode=(0, -15, 25), notes="M5 x 25 socket head and a nyloc nut."),
        KitPart("lock_screw", carriage_lock_screw(), "carriage", **hw, explode=(45, 0, 0), notes="M5 x 12 hex bolt."),
        KitPart("smooth_rod", smooth_rod(), "base", **{**hw, "color": STEEL}, explode=(0, 0, 0),
                notes="8 mm steel rod, 300 mm."),
        KitPart("threaded_rod", threaded_rod(), "base", **hw, explode=(0, 0, 0), notes="M8 threaded rod, 310 mm, with a nut at each end."),
        KitPart("bearing", bearing(-BEARING_W), "tower", **hw,
                local=[Location(), Pos(0, TOWER_Y0 + BEARING_W, 0)], explode=[(0, -40, 30), (0, -80, 30)],
                notes="608 bearing. Buy 2."),
        KitPart("axle_bolt", axle_bolt(), "tower", **hw, explode=(0, -110, 0), notes="M8 x 50 hex bolt, 2 washers."),
        KitPart("index_plunger", index_plunger(), "tower", **{**hw, "color": ORANGE}, explode=(60, 0, 0),
                notes="Spring index plunger, M8 x 1, 4 mm pin, with lock nut."),
        KitPart("stop_screw", stop_screw(1, 1), "clamp", **hw,
                local=[Location(),
                       Pos(0, 0, Z_AX) * Rot(0, 180, 0) * Pos(0, 0, -Z_AX),                  # bottom, -X
                       Pos(0, PLUNGER_Y, 0) * Rot(0, 0, 180) * Pos(0, -PLUNGER_Y, 0),        # top, -X
                       Pos(0, PLUNGER_Y, Z_AX) * Rot(180, 0, 0) * Pos(0, -PLUNGER_Y, -Z_AX)],  # bottom, +X
                explode=(0, 35, 0), notes="M5 x 8 set screw. Buy 4."),
        KitPart("clamp_screw", clamp_screw(), "clamp", **hw, local=[Location(), Pos(-2 * CLAMP_SCREW_X, 0, 0)],
                explode=(0, 35, 80), notes="M5 x 20 button head and nut. Buy 2."),
        KitPart("insert", heat_insert(), "sleeve", **{**hw, "color": (0.80, 0.62, 0.30)},
                local=[Location(), Rot(0, 0, 180)], explode=(0, -15, 40), notes="M5 heat-set insert. Buy 3."),
        KitPart("level_insert", Pos(0, LEVEL_SCREW_Y, JAW_HI + JAW_T) * Rot(180, 0, 0) * Pos(0, 0, 0) * _insert_z(),
                "clamp", **{**hw, "color": (0.80, 0.62, 0.30)}, explode=(0, 35, 60), notes="M5 heat-set insert."),
        KitPart("level_screw", level_screw(), "clamp", **hw, explode=(0, 35, 80), notes="M5 x 10 set screw."),
        KitPart("knife", knife(), "clamp", **{**hw, "color": STEEL}, explode=(0, 120, 0),
                notes="8 inch chef's knife, for reference."),
    ]
    if IS_WOOD:
        parts = _wood_swap(parts, hw)
    locs, _, _ = pose(**NOMINAL)
    for p in parts:
        p.placements = p.place(locs)
    return parts


def _wood_swap(parts, hw):
    """Replace the printed base and tower with the plywood parts."""
    ply = dict(color=WOOD, filament="plywood", printed=False)
    wood = {
        "base_front": KitPart("plywood_base", plywood_base(), "base", **ply, explode=(0, 0, -60),
                              notes=f"{PLY_T:g} mm plywood. Cut to the full-size drawing."),
        "base_rear": KitPart("column_block", column_block(), "base", **ply, explode=(0, 0, -25),
                             notes=f"{PLY_T:g} mm plywood, glued and screwed to the base."),
        "tower": KitPart("tower", wood_tower(), "tower", **ply, explode=(0, -40, -10),
                         notes=f"Two layers of {PLY_T:g} mm plywood, glued face to face. Cut with the tower template."),
    }
    out = [wood.get(p.name, p) for p in parts]
    for p in out:
        if p.name == "threaded_rod":
            p.notes = f"M8 threaded rod, {THREADED_ROD_LEN} mm, with a nut at each end."
    up = Rot(180, 0, 0)
    out += [
        KitPart("plunger_block", plunger_block(), "tower", X_DOWN, explode=(60, 0, 0),
                notes="Outer face on the bed. Screws to the side of the tower."),
        KitPart("tower_screw", wood_screw(32.0), "base", **hw, explode=(0, 0, -100),
                local=[Pos(x, y, BASE_Z0) for x, y in TOWER_WOOD_SCREWS + BLOCK_WOOD_SCREWS],
                notes="#8 x 1-1/4 in flat-head wood screw. Buy 6."),
        KitPart("block_screw", wood_screw(25.0), "tower", **hw, explode=(90, 0, 0),
                local=[Pos(EAR_X1, y, PB_SCREW_Z) * Rot(0, -90, 0) for y in PB_SCREWS_Y],
                notes="#8 x 1 in flat-head wood screw. Buy 2."),
    ]
    return out


def build_jigs():
    """Printed router templates and drill guides for the wood version, as KitParts with no placement."""
    if not IS_WOOD:
        return []
    return [
        KitPart("tower_template", tower_template(), "jig", AS_IS,
                notes="Flat. Router template for both tower layers; the hole marks the bearing centre."),
        KitPart("tower_drill_guide", tower_drill_guide(), "jig", AS_IS,
                notes="Flat. Keeps the 22 mm Forstner bit square when drilling by hand."),
        KitPart("column_drill_guide", column_drill_guide(), "jig", UPSIDE_DOWN,
                notes="Top face on the bed. Drill guide for both column holes, and the block's outline."),
    ]


# Groups that move while sharpening, and the ones they must clear.
MOVING_GROUPS = ("rod",)
CLAMP_GROUPS = ("clamp",)
