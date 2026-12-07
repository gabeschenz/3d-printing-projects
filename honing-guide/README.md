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
screwed to the base behind it. Each plate carries a thin shim that brings it
to the rail's height, so the rail's top is level with the plate's face, so the edge and the balls sit on one flat plane, and the guide can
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
| Plate stop | 2 | Printed, a left and a right. Hold the plate's front corners |
| Base | 1 | 1/2 in (12.7 mm) HDPE, 227.5 x 193 mm |
| Rail | 1 | 1/2 in HDPE, 203.5 x 105 mm, screwed to the back of the base. Also the plate's back fence |
| Diamond plates | 3 | Your plates, 203.5 x 76.3 mm: coarse 12.5, fine 12.2, extra fine 12.6 mm thick. Each one drops in between the rail and the stops |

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
| Shim material | | For each plate: 0.2 mm coarse, 0.5 mm fine, 0.1 mm extra fine. Brass or steel shim stock, or layers of aluminum or polyester tape (see below) |
| Digital angle gauge | 1 | To check the angle the first time. You may already have one |

## Making the base and rail

Your plates (12.2 to 12.6 mm) are almost as thick as the HDPE (12.7 mm), so
they can't be sunk into a pocket. Instead the plate sits on top of the base,
and the rail, cut from the same HDPE, comes up to the same height behind it.
Each plate is a little thinner than the rail, by a different amount, so each
gets its own permanent shim underneath:

| Plate | Thickness | Shim |
|---|---|---|
| Coarse | 12.5 mm | 0.2 mm |
| Fine | 12.2 mm | 0.5 mm |
| Extra fine | 12.6 mm | 0.1 mm |

Once shimmed, every plate is 12.7 mm, so you swap plates without adjusting
anything.

1. Cut the base 227.5 x 193 mm and the rail 203.5 x 105 mm. The rail is the
   plate's length. The base is 12 mm longer at each end and 12 mm deeper at
   the front, for the plate stops.
2. Lay the rail on the back of the base, flush with the back, centred end to
   end. Drill and countersink four holes up through the base (positions are
   in `RAIL_SCREWS` in `model.py`, 70 mm either side of the middle) and drive
   #8 x 3/4 in screws into the rail. HDPE does not take glue, but it holds
   screws well.
3. Shim each plate. Stick the shim to the plate's underside, covering most of
   it, not just the corners, so the plate is supported under the middle.
   Shim stock under a thin layer of double-sided tape works, as do layers of
   aluminum foil tape (about 0.08 mm a layer) or polyester tape. Measure the
   tape you have; thicknesses vary. Allow for the tape that holds the shim on.
4. Put the coarse plate on the base against the rail. Push the two printed
   plate stops against its front corners, with their short arms against the
   ends of the plate, and screw them down with #6 x 1/2 in screws into 7/64 in
   (2.8 mm) pilots. Leave a sheet of paper's clearance so the plates lift out
   easily.
5. Check each plate. Lay a straightedge across the plate and the rail: the
   plate face should be level with the rail within about 0.1 mm, and even
   from end to end. Add or peel a layer to get there.

How much it matters: a plate 0.2 mm high changes the angle by about
0.1 degree. The fine plate without its shim would sit 0.5 mm low and grind
about 0.3 degree steeper than the coarse plate. That is small, but it would
mean each grit works a slightly different bevel, and the fine plate would
have to grind away the coarse plate's edge before it reached the apex.

HDPE is a good surface for the balls: smooth, slippery and kind to them. It
can bow, though, and a bow in the rail shows up as a change in angle. Check
both pieces with a straightedge before you start. Screwing the rail to the
base also helps hold both pieces flat.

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
| `PLATES`, `PLATE_L`, `PLATE_W` | 12.5 / 12.2 / 12.6, 203.5, 76.3 | Your plates' thicknesses and size, as measured. The shims are worked out from these |
| `FOOT_ANGLES` | 15, 17, 20, 25 | Which foot bars to make |
| `BLADE_T` | 2.0 | Blade thickness the bars are drawn for |
| `BELLY_STEPS` | 0 to 30 by 5 | Belly steps the checks cover |
| `BALL_U` | 90 | Distance from the edge to the balls. Longer is less sensitive to blade thickness |

## What has and has not been checked

Checked by the build: everything in the list above.

Not checked:
- Nothing has been printed or built.
- HDPE can bow, and the model assumes both pieces are flat, and every plate
  shimmed level with the rail. Check them
  with a straightedge.
- The steel balls slide rather than roll. On plastic that should be smooth,
  but it is untested.
- The jaws are printed, so they flex more than metal. Keep the pressure
  light and over the blade.
