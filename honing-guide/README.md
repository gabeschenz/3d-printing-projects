# Knife honing guide

A clamp that holds a knife at a fixed angle to a stationary diamond plate.
The plate stays put and the knife moves. This turns the guided-rod
[knife sharpener](../knife-sharpener/) around, with far fewer parts.

![Honing guide on its board](docs/render.png)

![Pulled apart](docs/render-exploded.png)

There is an [interactive viewer](viewer/) with a pull-apart slider.

## The idea

A sharp edge comes from holding the same angle on every stroke. The angle
is the angle between two flat surfaces: the face of the blade and the face
of the stone. Whether the stone or the knife moves does not matter. What
matters is that the knife's tilt to the stone never changes.

This guide rests on three points:

- the knife edge, on the diamond plate;
- two steel balls under a foot bar, on the rail behind the plate.

The plate sits on a base of 1/2 in HDPE, and a rail of the same HDPE is
screwed to the base behind it. The plate rests on a printed grid, and each
plate carries a thin shim that brings it to the rail's height, so the rail's top is level with the plate's face, so the edge and the balls sit on one flat plane, and the guide can
slide across the plate, along it, or turn on it without changing the angle.
You only have to keep the guide down on the board.

Each foot bar is made for one angle: 15, 17, 20 or 25 degrees per side. A
fixed angle has nothing to drift or come loose, and the angle you set is the
angle you get on every clamping. There is one bar on each jaw, so turning the
guide over does the other side of the blade.

**The belly and tip.** Lifting the handle to reach the belly, as you would
freehand, makes the angle steeper: a 10 degree lift on a 15 degree bevel
grinds the belly at about 18 degrees. Instead, you turn the knife a few
degrees in the clamp. The edge stop always meets the point of the edge that
sticks out furthest, and that is the point that touches the plate, so the
angle stays the same. Steps of 5 degrees cover an 8 inch chef's knife's
belly in six clampings, and leave facets on the belly no more than 0.23 mm
deep where they meet. They blend in with a few light strokes on the finest
plate.

## What is in it

| Part | Qty | Made from |
|---|---|---|
| Jaw | 2 | Printed, PETG. The two are the same part |
| Foot bar | 2 per angle | Printed. One for each jaw. Print the angles you use |
| Edge stop | 1 | Printed. Sets how far the edge sticks out of the jaws |
| Plate grid | 1 | Printed. The plate rests on its ribs; the plate's feet pass through holes at the corners |
| Plate stop | 2 | Printed, a left and a right. Hold the plate's front corners |
| Base | 1 | 1/2 in (12.7 mm) HDPE, 227.5 x 193 mm |
| Rail | 1 | 1/2 in HDPE, 203.5 x 105 mm, screwed to the back of the base. Also the plate's back fence |
| Diamond plates | 4 | Your plates, 203.5 x 76.3 mm, about 9 mm thick without their feet. Each one drops in between the rail and the stops |

The print list with sizes is in [PARTS.md](PARTS.md). The STL files are in
`stl/`, already turned the way they print, with no supports.

## What to buy

| Item | Qty | Notes |
|---|---|---|
| 1/4 in chrome steel balls | 4 per pair of foot bars | Sold in packs of 50 or 100 for a few dollars |
| M5 x 16 socket head screw, M5 nut | 2 each | Clamp |
| M5 heat-set insert | 2 | Levelling screw, one in each jaw |
| M5 x 10 set screw | 1 | Levelling. A second one is optional |
| M4 heat-set insert, 5.7 mm hole | 4 | Foot bar mounts, two in each jaw |
| M4 x 10 socket head screw | 4 | Foot bars |
| #8 x 3/4 in flat-head wood screws | 4 | Up through the base into the rail |
| #6 x 1/2 in flat-head wood screws | 4 | Plate stops to the base |
| Shim material | | About 0.15 to 0.4 mm for each plate (see below). Brass or steel shim stock, or layers of aluminum or polyester tape |
| 3M 9472LE adhesive transfer tape | 1 small roll | Optional. Thin (about 0.13 mm) double-sided tape made for polyethylene. Rail to base and grid to base. See "Adhesives" below |
| 3M 467MP adhesive transfer tape, or thin double-sided tape | 1 small roll | Shims to the plates |
| Loctite Plastics Bonding System | 1 | Optional. Superglue with a primer pen that makes it stick to HDPE. Small spot repairs |
| Digital angle gauge | 1 | To check the angle the first time. You may already have one |

## Making the base and rail

![The plate lifted off its grid](docs/render-plate-lifted.png)

![The same, from the back, with the rail in front](docs/render-plate-lifted-back.png)

![The plate in place, level with the rail](docs/render-plate.png)

The board is two layers of the 1/2 in HDPE: the base underneath, and the
rail screwed on top of it at the back. The rail's top is the surface the
balls ride on. In front of the rail, the plate stands on the base, raised
on the grid, so its face comes up level with the rail's top.

Each plate stands on four feet at its corners, and the feet are not all the
same height, so nothing in this design rests on them. Instead the plate's
flat body rests on a printed grid: ribs around the edge, one down the middle,
and five across. The feet hang into holes at the grid's corners and into
shallow recesses in the base, clear of everything. The feet are 11.65 mm
across and close to the corners, so the grid's corners are cut away past
each foot.

The rail is 12.7 mm HDPE, so the plate face has to end up 12.7 mm above the
base. The grid is 3.4 mm tall, and a thin shim under each plate makes up the
rest. Measured without the feet:

| Plate | Thickness | Shim |
|---|---|---|
| Extra coarse | 9.0 mm | 0.30 mm |
| Coarse | 8.9 mm | 0.40 mm |
| Fine | 8.9 mm | 0.40 mm |
| Extra fine | 9.15 mm | 0.15 mm |

The grid is drawn 0.15 mm short for the thickest plate on purpose, so every
plate takes some shim. If your grid prints a little tall or short, you
change the shims rather than reprint. Once shimmed, every plate sits at the
same height, and you swap plates without adjusting anything.

1. Cut the base 227.5 x 193 mm and the rail 203.5 x 105 mm. The rail is the
   plate's length. The base is 12 mm longer at each end and 12 mm deeper at
   the front, for the plate stops.
2. Lay the rail on the back of the base, flush with the back, centred end to
   end. Drill and countersink four holes up through the base (positions are
   in `RAIL_SCREWS` in `model.py`, 70 mm either side of the middle) and drive
   #8 x 3/4 in screws into the rail. The screws do the real work; HDPE holds
   screws well. If you want the joint sealed as well, put 9472LE tape on the
   rail's underside first (see "Adhesives" below).
3. Print the grid, set it on the base against the rail, and drill a 16 mm
   (or 5/8 in) Forstner recess 3 mm deep in the base through each corner
   hole. The holes are 16 mm for 11.65 mm feet, which leaves about 2 mm all
   round, enough for feet that sit anywhere from 2.5 to 4 mm from the side.
   Then stick the grid down, or leave it loose; the rail and stops hold it
   either way.
4. Measure how far the rail's top stands above the grid's ribs: lay a
   straightedge on the rail so it reaches out over the grid, and measure
   down to a rib with the depth rod of your calipers. It should be about
   9.3 mm. Measuring this way takes in any tape under the rail or the grid,
   and how tall the grid actually printed. The shim for each plate is that
   measurement minus the plate's thickness. Stick the shim to the plate's
   underside, covering most of it so it bears on the ribs everywhere, not
   just at a few spots. Shim stock on a thin layer of transfer tape works,
   as do layers of aluminum foil tape (about 0.08 mm a layer) or polyester
   tape. Measure the tape you have, and count the tape that holds the shim
   on as part of the shim.
5. Put the coarse plate on the grid against the rail. Push the two printed
   plate stops against its front corners, with their short arms against the
   ends of the plate, and screw them down with #6 x 1/2 in screws into 7/64 in
   (2.8 mm) pilots. Leave a sheet of paper's clearance so the plates lift out
   easily. The rail and the stops also keep the grid in place.
6. Check each plate. Lay a straightedge across the plate and the rail: the
   plate face should be level with the rail within about 0.1 mm, and even
   from end to end. Add or peel a layer to get there. Make sure the plate
   does not rock; if it does, a foot is touching something.

How much it matters: a plate 0.2 mm high or low changes the angle by about
0.1 degree. Without shims, the coarse and fine plates would sit 0.25 mm
lower than the extra fine and grind slightly steeper. That is small, but it
means each grit works a slightly different bevel, and the finer plate has to
wear away the coarser plate's bevel before it reaches the edge.

Print the grid flat, floor down, in PETG or PLA. Its top is the last layer
printed, so it is only as flat as your bed. Check it with the straightedge.
If it has a low spot, a piece of tape on the rib there fixes it.

HDPE is a good surface for the balls: smooth, slippery and kind to them. It
can bow, though, and a bow in the rail shows up as a change in angle. Check
both pieces with a straightedge before you start. Screwing the rail to the
base also helps hold both pieces flat.

### Adhesives

HDPE is hard to glue. Its surface is waxy and chemically inert, so wood
glue, ordinary epoxy, ordinary superglue, construction adhesive and hot glue
all peel off it, often cleanly. Only adhesives made for "low surface energy"
plastics (polyethylene and polypropylene) hold. Nothing here depends on
glue, because the rail and stops are screwed and the plates sit loose, so
use it to keep parts from shifting and to keep water and grit out of the
joints, not to carry load.

What works:

- **3M 300LSE adhesive transfer tape, such as 9472LE.** A thin film of
  adhesive with no foam or plastic carrier, about 0.13 mm thick, made for
  polyethylene. It is the best fit here: it goes on as an even layer, so it
  raises the rail or grid by a known, uniform amount, and it seals the
  joint against water. Use it between the rail and the base, and under the
  grid. Press hard for a few seconds with a roller or a block of wood; the
  bond builds over a day.
- **Loctite Plastics Bonding System.** A tube of superglue with a primer
  pen. Wipe the primer on both HDPE surfaces, wait a minute, then glue. It
  is strong, but it leaves an uneven layer, so keep it to spots and to
  places where height doesn't matter, such as a cracked stop or a loose
  grid corner.
- **3M Scotch-Weld DP8010 Blue**, a structural acrylic for polyolefins, is
  the strongest option but needs a dispensing gun and is more than this
  build needs.

Avoid foam mounting tape, including 3M VHB foam tapes. It is 0.6 to 1.1 mm
thick and squashes under load, so it would let the rail or grid sink and
change the angle.

The shims are a different case: they go on the plates, not on HDPE. If the
plate's underside is metal or a hard plastic, any thin double-sided tape
holds, and 3M 467MP transfer tape (about 0.05 mm) is a good choice because
it adds almost nothing to the shim.

Before taping or gluing HDPE, wipe it with isopropyl alcohol and let it dry.
Lightly scuffing it with 220 grit helps the superglue and primer, but not
the transfer tape, which wants a smooth surface.

## Assembly

1. **Inserts.** Press an M5 insert into the levelling hole at the back corner
   of each jaw, and two M4 inserts into the holes for the foot bar, all from
   the outer face (the side whose front slopes down to the thin edge). Let
   them cool.
2. **Balls.** Press two balls into each foot bar until they bottom in their
   sockets. A vise with soft jaws does it.
3. **Foot bars.** Screw a foot bar onto the outer face of each jaw with two
   M4 x 10 screws, heads in the bar's counterbores.
4. **Clamp.** Put the jaws together face to face, turned end for end, so the
   wedge fronts line up and each socket head counterbore is over the other
   jaw's nut pocket. Put the nuts in their pockets and the two M5 x 16
   screws through. Thread the levelling set screw into one of the inserts.

## Using it

1. **Set the knife.**
   - Loosen the clamp. Slide the knife in with its edge toward the wedge
     fronts.
   - Put the guide on the edge stop, foot bar down between the rails, with
     the back of the jaw against the two fence lips.
   - Push the knife forward until its edge touches the wall, then snug the
     clamp screws.
   - Turn the levelling screw until the jaws are parallel behind the blade,
     then tighten the clamp screws.
2. **First time only: check the angle.** Zero the angle gauge on the plate,
   rest the guide on the board, and read the angle on the blade face above
   the jaws. Blade thickness moves it a little: a 15 degree bar gives about
   14.85 degrees with a 1.5 mm blade and 15.3 with a 3 mm blade.
3. **Sharpen the straight part.**
   - Put the guide down with the edge on the plate and the balls on the
     rail, and the heel at the end of the board so the handle hangs
     clear.
   - Press on the top jaw over the blade, not on the handle or behind the
     balls, and work the guide across the plate.
   - When you feel a burr along the whole straight part, turn the guide
     over and do the other side the same way.
4. **Sharpen the belly and tip.** Loosen the clamp, turn the knife about
   5 degrees with the tip rising toward the jaws, set it against the edge
   stop again, and tighten. Sharpen both sides, then turn it another
   5 degrees. Six steps reach the tip of an 8 inch chef's knife. From
   the first step on, the handle is high enough that the guide can be
   anywhere on the plate.
5. **Finish.** Do the same at each finer grit, then strop.

## Rebuilding and checks

```
pip install -r requirements.txt
python build.py              # checks, STL, STEP, viewer, renders, PARTS.md
python build.py --no-render  # skip the renders
```

`build.py` exits with an error if any of these fail:

- every printed part is one valid solid that fits a 220 mm bed;
- the knife clears the screws, inserts and everything else in the guide for
  every belly step from 0 to 30 degrees;
- resting on the board, for every foot bar, both sides of the blade, every
  belly step, and with the edge near the front and near the back of the
  plate (112 cases):
  - the bevel angle measured from the placed parts is the foot bar's angle;
  - the touching edge point is on the plate, and every other point of the
    edge is above it;
  - both balls are on the rail, not on the plate or off the end;
  - nothing else touches the base, the rail or the plate;
- the edge stop holds the jaws and leaves room for the foot bars.

It also prints how far the angle moves with blade thickness and with a proud
plate, how deep the belly facets get, and how much blade sits between the
jaws at each step. At the tip step that is only about 740 mm², so use light
pressure there.

Parameters worth knowing about, at the top of `model.py`:

| Parameter | Default | Effect |
|---|---|---|
| `BOARD_T` | 12.7 | Thickness of your HDPE |
| `PLATES`, `PLATE_L`, `PLATE_W` | 9.0 / 8.9 / 8.9 / 9.15, 203.5, 76.3 | Your plates' thicknesses without feet, and size. The grid height and shims are worked out from these |
| `FOOT_D`, `FOOT_END_INSET`, `FOOT_SIDE_INSET`, `FOOT_HOLE` | 11.65, 9.3, 9.1, 16 | Feet size, centre positions from the plate's end and side, and the hole and recess size |
| `FOOT_ANGLES` | 15, 17, 20, 25 | Which foot bars to make |
| `BLADE_T` | 2.0 | Blade thickness the bars are drawn for |
| `BELLY_STEPS` | 0 to 30 by 5 | Belly steps the checks cover |
| `BALL_U` | 90 | Distance from the edge to the balls. Longer is less sensitive to blade thickness |

## What has and has not been checked

Checked by the build: everything in the list above.

Not checked:
- Nothing has been printed or built.
- HDPE can bow, and the model assumes both pieces are flat, the grid
  prints flat, and every plate is shimmed level with the rail. Check them
  with a straightedge.
- The steel balls slide rather than roll. On plastic that should be smooth,
  but it is untested.
- The jaws are printed, so they flex more than metal. Keep the pressure
  light and over the blade.
