# Guided-rod knife sharpener

A 3D-printable guided-rod sharpener sized for an 8 inch (205 mm) chef's knife.
The knife is clamped flat. The stone rides on a steel guide rod, and the rod
slides and swivels in a pivot set at a chosen height. The pivot height fixes
the angle, so every stroke meets the edge at the same angle. The clamp turns
half a turn on two skate bearings to present the other side of the blade, so
the knife stays clamped from start to finish.

It works the same way as the commercial guided systems (Hapstone, TSPROF and
others). It takes the same 6 x 1 inch stones: 150 x 25 mm, usually on a
160 x 25 mm aluminum blank.

![Assembled sharpener](docs/render.png)

How it comes apart (there is an [interactive version](viewer/) with a slider):

![The sharpener pulling apart into its parts and going back together](docs/pull-apart.gif)

![Side view](docs/render-side.png)

| | |
|---|---|
| Size | base 157 x 254 mm, 317 mm tall; the knife and guide rod reach beyond the base |
| Sharpening angle | 12 to 35 degrees per side |
| Knife | sized for an 8 inch chef's knife, about 335 mm overall; see "Other knives" below |
| Stones | 6 x 1 inch format, 150 to 165 mm long, up to 26 mm wide, 5 to 12 mm thick in total; bare budget plates go on a printed carrier |
| Printed parts | 17 part types, roughly 500 g of filament, plus one 13 g carrier per budget plate |
| Printer | any bed of 220 x 220 mm or larger |
| Supports | none |

## Two versions

- **All printed** (this page). Every structural part is printed. You need
  only a printer, a soldering iron for the inserts, and a board to mount it on.
- **Plywood and print** ([WOODWORKING.md](WOODWORKING.md)). The base, column
  block and tower are 18 mm plywood, cut with printed router templates and
  drill guides. Everything that needs a precise fit is still printed. It
  takes about half the plastic and printer time and is stiffer, but needs a
  router and Forstner bits. Its files are in [`wood/`](wood/).

Both are built from the same `model.py` and pass the same checks.

## How it works

![Exploded view](docs/render-exploded.png)

- **Knife clamp.** Two jaws, 110 mm long, hold the blade near its middle. The
  two clamp screws also act as the stop for the spine, so the blade always sits
  at the same depth. A levelling screw at the back of the top jaw sets the
  jaws parallel for the thickness of the blade. The jaws taper to 1.5 mm at
  the tip so that shallow angles clear them.
- **Flip.** The clamp turns on an M8 axle in two 608 bearings. The axle lies in
  the mid-plane of the blade, so after the half turn the edge is back in the
  same place and the angle does not change. A spring index plunger on the
  side of the tower pushes a steel pin into a slot in the rim of the clamp
  flange.
- **Zero stops.** In each slot, one steel set screw bears on the pin from
  above and one from below. Together they hold the clamp in both directions,
  and they set exactly where it stops. Each side of the blade has its own
  pair of screws, so each side can be levelled on its own. One turn of a set
  screw moves the clamp about 4 degrees, and the pair can trim it by up to
  2.5 degrees either way.
- **Angle.** The pivot sits on a carriage that slides up a column made of an
  8 mm steel rod and an M8 threaded rod. The carriage rests on an orange
  knurled wheel threaded onto the M8 rod, so turning the wheel raises or
  lowers the pivot. A side knob locks the carriage to the steel rod.
- **Pivot.** A fork turns on a vertical bolt (side to side), and a sleeve turns
  in the fork on two short bolts (up and down). The guide rod slides through
  two LM8UU linear bearings in the sleeve. The guide rod's axis passes through
  both pivot axes. The two pitch screws run in brass heat-set inserts, so
  they can be adjusted again and again without wearing out the plastic
  threads. The jaw levelling screw has an insert for the same reason.
- **Stone holder.** The stone lies in a channel under the rod. A fixed stop at
  the front and a sliding stop at the back hold it by its ends, and an M4
  thumbscrew pushes the sliding stop. A collar at the back of the rod keeps it
  from pulling out of the pivot. Bare budget plates are taped to a printed
  carrier that stands in for an aluminum blank; see [SHOPPING.md](SHOPPING.md).

## What to buy

[SHOPPING.md](SHOPPING.md) has links and prices for everything below,
including the budget stone options.

### Hardware

| Item | Qty | Used for |
|---|---|---|
| 8 mm steel rod, 600 mm | 1 | Guide rod |
| 8 mm steel rod, 300 mm | 1 | Column |
| M8 threaded rod, cut to 310 mm | 1 | Height screw |
| M8 nut | 4 | Base, column top, height wheel, clamp flange |
| M8 x 50 hex bolt and 2 washers | 1 | Clamp axle |
| 608 bearing (22 x 8 x 7 mm) | 2 | Clamp axle |
| LM8UU linear bearing | 2 | Pivot sleeve |
| Spring index plunger, M8 x 1, 4 mm pin, lock-out, with lock nut (JW Winco GN 817-4-6-M8X1-CK) | 1 | Clamp index |
| M8 x 1 fine-pitch nut | 1 | Holds the plunger in the tower |
| M5 heat-set insert, short (5.8 mm long) | 3 | Pitch screws (2), levelling screw (1) |
| M5 x 8 set screw | 4 | Zero stops |
| M5 x 20 button head screw and nut | 2 | Jaw clamp screws |
| M5 x 10 set screw | 1 | Jaw levelling screw |
| M5 x 12 socket head screw | 2 | Pitch axis |
| M5 x 25 socket head screw and nyloc nut | 1 | Yaw axis |
| M5 x 12 hex bolt and nut | 1 | Carriage lock, in a knob |
| M5 x 12 socket head screw | 4 | Tower to base |
| M5 x 10 socket head screw and nut | 2 | Base joint |
| M4 x 8 set screw | 3 | Stone holder to rod (2), rod collar (1) |
| M4 x 20 socket head screw | 1 | Stone clamp thumbscrew |
| Wood screws, #8 x 3/4 in flat head | 6 | Base to the board |
| Plywood board, about 300 x 400 x 18 mm | 1 | See "Mounting" |

The 8 mm rods are the smooth rods sold for 3D printers and are usually
listed by length. Rods, LM8UU bearings and 608 bearings are cheap in
multi-packs. The tower screws thread straight into the plastic. Everything
that gets adjusted or turns uses a nut, an insert or the plunger's own
thread.

A metric hex key set covers every screw, and a soldering iron sets the
inserts. Some thin leather or rubber glued to the jaw faces protects the
finish on the knife and adds grip.

### Stones

The holder takes the 6 x 1 inch format used by Hapstone, TSPROF and Edge Pro:
a 150 x 25 mm stone, usually on a 160 x 25 mm aluminum blank. Generic diamond
plates sold for the Ruixin systems also fit, but they are often 20 mm wide.
Most budget plates are bare 2 mm steel with no blank. Tape them to the
printed `stone_carrier`, which centers a 20 mm wide plate, or to a piece of
1 x 1/4 inch aluminum flat bar.

Suggested grits for kitchen and pocket knives, including harder steels:

| Grit | Use |
|---|---|
| about 200 to 240 | Setting a new bevel or repairing chips. Use only when the edge needs it |
| about 400 | Normal sharpening of a dull knife |
| about 800 to 1000 | Finishing. Finer than about 1200 adds little for kitchen use |

The cheapest workable route is a set of plates sold as replacements for the
Ruixin RX-008 sharpener. A 240 / 600 / 1000 set runs about $15, which is $2
to $5 a plate, mounted on printed carriers. Hapstone Start stones (about $30
each) and Venev bonded stones (a six-stone set costs about $440) are the
upgrades. [SHOPPING.md](SHOPPING.md) has the links, and explains why Harbor
Freight's diamond hones do not fit.

Full-size bench plates (for example 8 x 3 inch) are the wrong tool for a
guided rod. They are too wide for the holder, and too heavy on the end of the
rod to stroke with a light, even touch. Keep them for freehand work and for
flattening the plates.

Two more things are worth buying:

- **Digital angle gauge.** You need one to set the angle. The Wixey WR300
  Type 2 is about $35 (Woodcraft, Wicked Edge). Generic magnetic angle cubes
  cost $12 to $20.
- **Strop.** For the final polish, glue leather to a spare 160 x 25 mm blank and
  load it with 3 to 1 micron diamond paste. Paste costs about $13 to $19.

## Printing

- 0.4 mm nozzle, 0.2 mm layers, 4 walls, 30% infill.
- Print the clamp body, clamp jaw, carriage and stone holder in PETG. They take
  screw and clamping loads, and PLA creeps under steady load. PLA is fine for
  everything else.
- Load each STL as it is. The orientation is already set and no part needs
  supports. The tower prints standing on its back face so that the bearing
  seats come out round.
- Print `stone_carrier` recess-down on a smooth bed (glass or smooth PEI):
  the bed side ends up under the plate, and its flatness is what matters.
- Print `axle_spacer`, `knob` and `rod_collar` first. They are small and show
  whether the 8 mm and M5 fits suit your printer.

See [PARTS.md](PARTS.md) for the full print list.

## Assembly

1. **Base.** Press a nut into the hex pocket under `base_rear` for the
   threaded rod. Lay `base_rear` over the lap at the back of `base_front` and
   join them with two M5 x 10 screws, heads on top and nuts underneath.
2. **Inserts.** With a soldering iron, press a heat-set insert into each side
   of `rod_sleeve` and one into the hole at the back of `clamp_jaw`, from the
   top. Let them cool before threading anything in.
3. **Tower.** Press the two 608 bearings into the tower, one in each face. Set
   the tower foot in its pocket in the base and screw it down from underneath
   with four M5 x 12 screws.
4. **Clamp.**
   - Drop an M8 nut into the slot in the top of the `clamp_body` flange, and the two M5 nuts
     into the hex pockets under the lower jaw.
   - Put a washer on the M8 x 50 bolt and push it through the tower from the
     back, through the rear bearing, the `axle_spacer` and the front bearing.
   - Put the second washer between the tower and the flange, then thread the
     bolt into the flange nut. Tighten until the clamp turns smoothly with no
     play.
   - Fit the top jaw with the two button-head screws and thread the levelling
     set screw into its insert.
   - Thread the four M5 x 8 set screws into the flange rim, two above and two
     below the plunger slots, until they just reach the slots.
5. **Index plunger.** Drop the M8 x 1 nut into the slot in the top of the
   tower ear. Screw the plunger into the ear from outside, through that nut,
   until its thread end is flush with the inner face of the ear (the face
   toward the flange). Lock it there with the plunger's own lock nut.
6. **Column.**
   - Press the 300 mm steel rod into the base socket until it stands on the
     board.
   - Screw the threaded rod into the captive nut. Run the `height_knob`, with an
     M8 nut pressed into its pocket, down the threaded rod.
   - Slide the `carriage` over both rods and fit the carriage lock: a nut in the
     slot, and the M5 x 12 bolt in the `knob`.
   - Fit `column_cap` over both rod tops and put a nut on top of the threaded
     rod.
7. **Pivot.**
   - Press the two LM8UU bearings into `rod_sleeve`.
   - Bolt the `fork` to the end of the carriage arm with the M5 x 25 screw. The
     screw head goes in the recess inside the fork, and the nyloc nut goes
     under the arm. Tighten it until the fork turns without play.
   - Hang the sleeve between the fork ears on the two M5 x 12 screws, which
     run into the inserts. Snug them so the sleeve swings freely without play.
8. **Guide rod.**
   - Slide the `stone_holder` onto the 600 mm rod and lock it with two M4 set
     screws.
   - Glue the `handle` onto the front end of the rod.
   - Push the rod through the sleeve from the front and fit the `rod_collar`
     at the back.
   - Put the `stone_slider` in the channel and thread the M4 x 20 thumbscrew
     through the back of the holder into it.

## Mounting

Screw the base to a board, and clamp the board to the bench when you use the
sharpener. A printed base weighs far less than the steel bases on commercial
systems. You press down on the stone in front of the clamp, which would tip
an unmounted base forward. A board of about 300 x 400 mm under the base also
keeps the column and clamp square to each other. (In the wood version, the
plywood base is the board.)

## Setting the zero stops (once)

Do this once after assembly, and again if the clamp ever gets knocked.

1. Put the angle gauge on the board or base and zero it, with its long edge
   running along X (the length of the knife).
2. With the plunger pin in its slot, lay the gauge on the bottom jaw (or on a
   clamped knife), again with its long edge along the blade. It reads how far
   that side tilts from tip to heel.
3. Loosen one set screw above the pin and tighten the one below, or the
   reverse, until the gauge reads 0.0. Work in eighth turns: a full turn is
   about 4 degrees. Finish with both screws snug on the pin, so it slides in
   without play.
4. Pull the plunger, turn the clamp half a turn, let the pin drop into the
   other slot, and level that side with its own pair of screws.

The stops level the blade along its length, which keeps the angle the same
at heel and tip on both sides. A tilt across the blade (spine higher than
the edge) comes from the jaw face itself, and no stop can correct it. That
is why step 2 of "Using it" zeroes the gauge on the blade each time.

## Using it

1. **Clamp the knife.** Slide the blade between the jaws, spine against both
   clamp screws, with the clamp centered on the blade. That leaves about
   20 mm of blade proud of the jaws at the heel. Set the levelling screw so
   the top jaw is parallel to the bottom one, then tighten both clamp screws.
2. **Set the angle.** Lay the angle gauge on the flat of the blade and zero it.
   Then set it on the guide rod and turn the height wheel until it reads the
   angle you want. Lock the carriage. For kitchen knives, 15 to 17 degrees per
   side is typical for thin Japanese blades and 18 to 20 for German ones.
3. **Sharpen.** Work the stone along the edge from heel to tip until you raise
   a burr along the whole length on the far side.
4. **Flip.** Lift the guide rod so it rests up and out of the way. Pull the
   plunger knob out and give it a quarter turn so it stays out (the lock-out).
   Turn the clamp half a turn so that the tip goes **down** and under, and the
   handle goes up and over the top. The handle side is too long to pass under
   the clamp. Turn the knob back to release the pin. Rock the clamp gently
   until the pin snaps into the slot, then sharpen the second side at the
   same height setting.

The pivot is fixed, so the angle drops slightly toward the heel, where the
edge is farther from the pivot. At a 20 degree setting in the middle of the
blade, the heel sees about 18.6 degrees and the belly about 20.0. This is
true of every fixed-pivot guided sharpener, and it matters little as long as
you use the same setting on both sides.

### Other knives

- **Shorter knives** (paring knives, pocket knives) clamp the same way. Below
  about 40 mm of blade height, less blade is held, so clamp them firmly.
- **Longer knives** (10 inch chef's knives, slicers) fit the clamp, but the tip
  may hit the board as it swings under during the flip. Keep the tip side
  shorter than about 115 mm from the center of the clamp.
- **Low angles.** The 12 degree limit assumes about 20 mm of blade proud of
  the jaws. A narrower strip of exposed blade raises the lowest angle the
  stone can reach without touching the jaws.

## Rebuilding and customising

```
pip install -r requirements.txt
python build.py              # checks, STL, STEP, drawings, viewer data, renders, PARTS.md
python build.py --no-draw    # skip the line drawings, which take the longest
python build.py --no-render  # skip the renders and the pull-apart animation
python build.py --variant wood   # the plywood-and-print version, written to wood/
```

A full build takes about two minutes. `build.py` exits with an error if any of
these checks fail:

- every printed part is a single valid solid that fits the bed;
- no two parts overlap in the assembled sharpener;
- the stone, holder, rod and handle clear the clamp, tower, base, column and
  carriage in 108 sharpening positions: 12, 15, 20, 25, 30 and 35 degrees; at
  the heel, middle and belly of the blade; touching with the front, middle and
  back of the stone; on both sides of the blade;
- the guide rod is long enough in every one of those positions, and the
  carriage stays within its travel;
- the clamp, with the knife in it, turns its half turn without hitting
  anything;
- in both clamp positions the plunger pin is held by a stop screw above and
  one below, and the jaw face is level.

The renders work the same way as in the [holy-shotgun](../holy-shotgun/)
project. They open the viewer in a headless browser, which needs
`pip install -r requirements-render.txt` and a Chromium. `CHROMIUM_PATH` and
`THREE_DIR` cover machines without Playwright's own browser, or without access
to the CDN.

Parameters worth knowing about, all at the top of `model.py`:

| Parameter | Default | Effect |
|---|---|---|
| `BED_X`, `BED_Y`, `BED_Z` | 220, 220, 250 | Printer envelope the bed-fit check uses |
| `FIT`, `SLIDE` | 0.15, 0.15 | Radial clearances. Raise them if parts are tight |
| `Z_AX` | 130 | Height of the clamp axis. Raise it for longer knives |
| `JAW_HALF_X`, `JAW_T`, `JAW_TIP_T` | 55, 7, 1.5 | Jaw length, thickness and tip thickness |
| `PIV_Y` | -150 | Distance from the clamp to the pivot. Farther means less angle drift along the blade |
| `STONE_L`, `STONE_W`, `STONE_T` | 160, 25, 7 | Stone used for the clearance checks |
| `CHANNEL_HALF_W` | 13.25 | Half the width of the stone channel |
| `EDGE_Y` | 81 | Where the checks assume the edge is, 20 mm proud of the jaws |
| `PLUNGER_*`, `STOP_X` | GN 817-4-6 | Plunger thread length, pin size and stroke, and where the stop screws bear on the pin. Change them for a different plunger |
| `INSERT_R`, `INSERT_L` | 3.2, 7 | Heat-set insert hole: 6.4 mm across, 7 mm deep |
| `PLATE_L`, `PLATE_W`, `PLATE_THK` | 150, 20, 2 | Bare plate the printed carrier is cut for |
| `PLY_T` | 18 | Wood version: measured plywood thickness. The tower is two layers |
| `WOOD_BEARING_HOLE` | 22 | Wood version: what your Forstner bit actually cuts |

## What has and has not been checked

Checked by the build: everything in the list above.

Not checked: the parts have not been run through a slicer or printed, and the
sharpener has not been assembled. Fits depend on the printer, so treat the
clearances as a starting point. The plunger dimensions come from the
JW Winco catalog table and have not been checked against a real part. Measure
yours, and adjust `PLUNGER_THREAD_L` and `PLUNGER_STROKE` if they differ.
Clamp stiffness is the part most likely to
need work. The jaws are printed plastic, so tighten the clamp screws firmly
but not hard. Reprint the jaws thicker (`JAW_T`) if they flex.
