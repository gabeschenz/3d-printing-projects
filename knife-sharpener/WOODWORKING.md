# Wood version: plywood base and tower

This version of the sharpener makes the base, the column block and the
tower from 18 mm plywood. Everything that needs a precise fit is still
printed: the clamp, carriage, pivot, stone holder and knobs. A small printed
block holds the index plunger on the side of the plywood tower. Everything
above the base is the same as in the all-printed version, so the
`README.md` instructions for the clamp, column, pivot and guide rod still apply.

![Wood version, assembled](wood/docs/render.png)

![Wood version, pulled apart](wood/docs/render-exploded.png)

There is an [interactive viewer](wood/viewer/) for this version too.

Why build it this way:

- **Less printing.** About 236 g of plastic instead of 500 g, and roughly half
  the printer time. The large, slow prints are the ones that move to wood.
- **Stiffer.** An 18 mm plywood base and a 36 mm laminated tower are stiffer
  than 30% infill plastic.
- **No separate board.** The plywood base is the board. Clamp it to the bench.

The trade is shop time and tools: a router with a flush-trim bit, a drill
press (or a hand drill and the printed guides), and Forstner bits.

## What is wood and what is printed

| Part | Material | Made with |
|---|---|---|
| Base, 162 x 259 mm | 18 mm plywood | The full-size drawing `wood/docs/base-pattern.svg` |
| Column block, 32 x 56 mm | 18 mm plywood | `column_drill_guide`, whose outline matches the block |
| Tower, two layers, 90 x 136 mm each | 18 mm plywood | `tower_template` and `tower_drill_guide` |
| Plunger block | Printed | |
| Everything else | Printed, as in the all-printed version | |

The STL files, the print list and the plywood cut list are in
[`wood/PARTS.md`](wood/PARTS.md). The three templates and guides are printed
once and reused.

## Tools

- Router with a flush-trim bit (bearing on the end; a 1 inch cut length
  covers one 18 mm layer), or a router table with the same bit
- Bandsaw or jigsaw
- Drill press if you have one. Otherwise a hand drill and the printed guides
- 22 mm Forstner bit for the bearings. A 7/8 inch bit (22.2 mm) also works,
  because the bearings are set in epoxy
- 14 mm Forstner bit (9/16 inch is close enough) for the hole between the
  bearings
- 8 mm brad-point bit, and 8.5 mm or 11/32 inch for the threaded rod
- 1/8 inch (3.2 mm) bit for screw pilots, 3/16 inch (4.6 mm) for screw
  clearance, and a countersink
- Clamps, a square, and an awl

## Materials

| Item | Qty | Notes |
|---|---|---|
| 18 mm Baltic birch plywood, about 300 x 400 mm | 1 | A 2 x 2 ft project panel is plenty. Measure its real thickness (see below) |
| #8 x 1-1/4 in flat-head wood screws | 6 | Up through the base into the tower (4) and column block (2) |
| #8 x 1 in flat-head wood screws | 2 | Plunger block to tower |
| Wood glue | | |
| 30-minute epoxy | | Bearings and the column nut. The slower kind gives time to line things up |
| Finish: wipe-on polyurethane or shellac | | The stones are used wet |
| Rubber feet | 4 | Optional, if you will not clamp the base to the bench |

Compared with the all-printed version, this one does **not** need the four
M5 x 12 tower screws or the two M5 x 10 screws and nuts for the base joint.
The threaded rod is 320 mm instead of 310 mm, because the base is thicker.
Cut it from the same 1 m rod.

## Before you start: measure the plywood

"18 mm" Baltic birch usually measures 17.5 to 18 mm. Measure your sheet with
calipers. If it is not 18.0 mm, set `PLY_T` at the top of `model.py` and
rebuild (`python build.py --variant wood`). The tower depth, the bearing
spacing and the drill guides follow it.

If your 22 mm bit cuts a different size, drill a test hole in scrap, measure
it, and set `WOOD_BEARING_HOLE` the same way. It only changes the drawings and
renders. The epoxy takes up a loose fit.

## Building it

### 1. Print the templates

Print `tower_template`, `tower_drill_guide` and `column_drill_guide` from
`wood/stl/`, plus all the sharpener parts. Print the templates with 4 walls
or more, so a router bearing running on the edge does not wear them down.

### 2. Cut the base

1. Print `wood/docs/base-pattern.svg` at 100% (turn off "fit to page"). Check
   the 100 mm bar along the bottom with a rule. The pattern is too long for
   one letter sheet, so print it across two sheets, or on legal or A3 paper.
2. Spray-glue it to the plywood. Solid lines are cuts and holes. Dashed lines
   show where the tower and the column block go.
3. Cut just outside the line with a bandsaw or jigsaw, and sand to the line.
   The outline does not need to be precise.
4. Drill the six small holes with a 3/16 inch bit. Countersink them on the
   **underside**, because the screws go in from below.
5. Leave the two large column holes for now. They are drilled through the
   block and the base together in step 4.

### 3. Make the tower

The tower is two layers of plywood glued face to face. Make the layers one
at a time with the template.

1. Cut two blanks about 95 x 140 mm.
2. Tape the template to a blank with double-sided tape. Cut around it on the
   bandsaw about 2 mm outside the edge, then trim flush with the router.
   Repeat for the second blank.
3. Before you take the template off, push an awl through its centre hole to
   mark the bearing centre.
4. On the **outer** face of each layer, drill the 22 mm bearing hole 7 mm
   deep, centred on the mark. On a drill press, set the depth stop. With a
   hand drill, clamp the `tower_drill_guide` on the layer with its flats
   lined up with the sides at the top, and wrap tape on the bit at the depth.
5. Drill the 14 mm hole the rest of the way through, starting from the
   centre left by the first bit.
6. Glue the two layers together, outer faces out. To line them up, drop
   the bearings into their holes, slide the `axle_spacer` between them, and
   push the M8 x 50 axle bolt through all of it before clamping. The bolt
   holds the two holes in line while the glue sets. Wipe off any glue that
   squeezes into the holes.
7. Once dry, take the bolt and bearings out. Sand the bottom edge flat if the
   layers have shifted, so the tower stands square.

### 4. Column block and column holes

1. Cut a 32 x 56 mm block from the plywood and round the corners to about
   6 mm. You can trace the `column_drill_guide` to mark it.
2. Glue it to the base on its dashed outline. Once dry, drive two
   #8 x 1-1/4 in screws up through the base into it.
3. Put the `column_drill_guide` on top of the block, with its lip hooked
   over the back edge. Clamp it, and drill both holes 8 mm straight through
   the block and the base.
4. Open the threaded-rod hole (the one nearer the back) to 8.5 mm, or
   11/32 inch.
5. Under the base, enlarge the bottom of the threaded-rod hole into a pocket
   for an M8 nut, 7 mm deep. Either chisel a hex, or bore 16 mm across and set
   the nut in epoxy. Thread the rod into the nut while the epoxy sets, so the
   nut stays in line with the hole.
6. The 8 mm steel rod should be a firm press fit in the other hole. If it is
   loose, set it in epoxy with the carriage and column cap fitted, so they
   hold it upright and parallel to the threaded rod.

### 5. Tower onto the base

1. Stand the tower on its dashed outline, with its bearing holes facing the
   front and back of the base.
2. Check with a square that the faces are square to the base, then glue it
   and drive four #8 x 1-1/4 in screws up through the base.

The screws go into the end grain of the plywood, which grips less than the
face. The glue carries the load, and the screws clamp it while it dries.

### 6. Bearings and clamp

Fit the clamp as in step 4 of the README, with one change: set the bearings
in epoxy.

1. Put a thin coat of epoxy around the **outside** of each bearing only.
   Keep it off the shields and the inner ring.
2. Press the bearings into the tower and fit the axle bolt, spacer, washers and
   clamp body. The bolt lines the bearings up.
3. Turn the clamp a few times before the epoxy sets, to make sure nothing
   binds. Then leave it to cure.

### 7. Plunger block

The clamp locates the plunger block, so its position does not need
measuring.

1. Drop the M8 x 1 nut into the slot in the top of the `plunger_block`, and
   screw in the plunger as in step 5 of the README.
2. Turn the clamp so the jaws are level. Push the block against the tower's
   right-hand side (the knife-tip side), with its back flush with the back
   of the tower, and let the plunger pin drop into the slot in the flange.
3. Drill 1/8 inch pilots into the tower through the block's two screw holes,
   and drive the two #8 x 1 in screws.
4. Set the zero stops as described in the README.

### 8. The rest

The column, pivot and guide rod go together as in steps 6 to 8 of the
README. Then:
- Finish the plywood with two coats of wipe-on polyurethane or shellac,
  especially near the front, where water from the stones collects.
- Clamp the base to the bench when you use it. Rubber feet stop it sliding
  when it is not clamped.

## What has and has not been checked

The build runs the same checks on this version as on the all-printed one.
Both pass: no parts overlap, all 108 sharpening positions are clear, the
clamp flips clear, and the zero stops work. It also checks that the
templates and guides fit the printer bed.

Not checked: none of it has been built. The model assumes plywood that is
flat and the thickness you set. The column hole spacing depends on drilling
square through 36 mm of wood, which is why the guide is there. The
strength of screws in plywood end grain is an estimate. The glue is meant
to carry the load.
