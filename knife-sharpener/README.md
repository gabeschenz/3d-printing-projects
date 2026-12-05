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
| Stones | 6 x 1 inch format, 150 to 165 mm long, up to 26 mm wide, 5 to 12 mm thick in total |
| Printed parts | 16 part types, 17 pieces, roughly 500 g of filament |
| Printer | any bed of 220 x 220 mm or larger |
| Supports | none |

## How it works

![Exploded view](docs/render-exploded.png)

- **Knife clamp.** Two jaws, 110 mm long, hold the blade near its middle. The
  two clamp screws also act as the stop for the spine, so the blade always sits
  at the same depth. A levelling screw at the back of the top jaw sets the
  jaws parallel for the thickness of the blade. The jaws taper to 1.5 mm at
  the tip so that shallow angles clear them.
- **Flip.** The clamp turns on an M8 axle in two 608 bearings. The axle lies in
  the mid-plane of the blade, so after the half turn the edge is back in the
  same place and the angle does not change. A knob underneath drives a screw
  into a V notch on the clamp flange and locks it at either position.
- **Angle.** The pivot sits on a carriage that slides up a column made of an
  8 mm steel rod and an M8 threaded rod. The carriage rests on an orange
  knurled wheel threaded onto the M8 rod, so turning the wheel raises or
  lowers the pivot. A side knob locks the carriage to the steel rod.
- **Pivot.** A fork turns on a vertical bolt (side to side), and a sleeve turns
  in the fork on two short bolts (up and down). The guide rod slides through
  two LM8UU linear bearings in the sleeve. The guide rod's axis passes through
  both pivot axes.
- **Stone holder.** The stone lies in a channel under the rod. A fixed stop at
  the front and a sliding stop at the back hold it by its ends, and an M4
  thumbscrew pushes the sliding stop. A collar at the back of the rod keeps it
  from pulling out of the pivot.

## What to buy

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
| M5 x 20 button head screw and nut | 2 | Jaw clamp screws |
| M5 x 10 set screw | 1 | Jaw levelling screw |
| M5 x 16 socket head screw | 2 | Pitch axis |
| M5 x 25 socket head screw and nyloc nut | 1 | Yaw axis |
| M5 x 45 hex bolt and nut | 1 | Clamp index lock, in a knob |
| M5 x 12 hex bolt and nut | 1 | Carriage lock, in a knob |
| M5 x 12 socket head screw | 4 | Tower to base |
| M5 x 10 socket head screw and nut | 2 | Base joint |
| M4 x 8 set screw | 3 | Stone holder to rod (2), rod collar (1) |
| M4 x 20 socket head screw | 1 | Stone clamp thumbscrew |
| Wood screws, #8 x 3/4 in flat head | 6 | Base to the board |
| Plywood board, about 300 x 400 x 18 mm | 1 | See "Mounting" |

The 8 mm rods are the smooth rods sold for 3D printers and are usually
listed by length. Rods, LM8UU bearings and 608 bearings are cheap in
multi-packs. The screws that go into plain holes thread straight into the
plastic, so the only nuts are the ones listed.

A metric hex key set covers every screw. Some thin leather or rubber glued
to the jaw faces protects the finish on the knife and adds grip.

### Stones

The holder takes the 6 x 1 inch format used by Hapstone, TSPROF and Edge Pro:
a 150 x 25 mm stone, usually on a 160 x 25 mm aluminum blank. Generic diamond
plates sold for the Ruixin systems also fit, but they are often 20 mm wide.
Center a narrow plate in the 26.5 mm channel with a strip of tape or card down
each side.

Suggested grits for kitchen and pocket knives, including harder steels:

| Grit | Use |
|---|---|
| about 200 to 240 | Setting a new bevel or repairing chips. Use only when the edge needs it |
| about 400 | Normal sharpening of a dull knife |
| about 800 to 1000 | Finishing. Finer than about 1200 adds little for kitchen use |

Three ways to buy them, from cheapest to best. Prices were seen in late 2026
search results and change often:

1. **Generic electroplated diamond plate set** (often listed as Ruixin
   RX-008 replacement stones, around 80 to 3000 grit). Probably $15 to $35 on
   Amazon or AliExpress; I could not confirm a price. Fine for trying the
   sharpener out. Reviews say the plating wears fast.
2. **Hapstone Start electroplated diamond stones**, 150 x 25 mm. About $30 per
   stone, and sets around $136 to $170. Listings disagree on which grits come
   in a set, and the sets were mostly sold out.
3. **Venev bonded diamond stones** (the Orion series, 6 x 1 inch). These are
   the usual upgrade and last far longer than plated stones. The six-stone
   boxed set is about $416 to $480, with Gritomatic around $440. I could not
   see single-stone prices; my guess is roughly $60 to $90 each. A good
   starting three is F240, F400 and F800.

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
- Print `axle_spacer`, `knob` and `rod_collar` first. They are small and show
  whether the 8 mm and M5 fits suit your printer.

See [PARTS.md](PARTS.md) for the full print list.

## Assembly

1. **Base.** Press a nut into the hex pocket under `base_rear` for the
   threaded rod. Lay `base_rear` over the lap at the back of `base_front` and
   join them with two M5 x 10 screws, heads on top and nuts underneath.
2. **Tower.** Press the two 608 bearings into the tower, one in each face. Set
   the tower foot in its pocket in the base and screw it down from underneath
   with four M5 x 12 screws.
3. **Clamp.**
   - Slide an M8 nut into the side slot of `clamp_body` and drop the two M5 nuts
     into the hex pockets under the lower jaw.
   - Put a washer on the M8 x 50 bolt and push it through the tower from the
     back, through the rear bearing, the `axle_spacer` and the front bearing.
   - Put the second washer between the tower and the flange, then thread the
     bolt into the flange nut. Tighten until the clamp turns smoothly with no
     play.
   - Fit the top jaw with the two button-head screws and thread the levelling
     set screw into it from the top.
4. **Index lock.** Thread the M5 nut into the slot in the ear under the
   flange. Push the M5 x 45 bolt into a `knob` and screw it up through the ear
   into the bottom V notch.
5. **Column.**
   - Press the 300 mm steel rod into the base socket until it stands on the
     board.
   - Screw the threaded rod into the captive nut. Run the `height_knob`, with an
     M8 nut pressed into its pocket, down the threaded rod.
   - Slide the `carriage` over both rods and fit the carriage lock: a nut in the
     slot, and the M5 x 12 bolt in the second `knob`.
   - Fit `column_cap` over both rod tops and put a nut on top of the threaded
     rod.
6. **Pivot.**
   - Press the two LM8UU bearings into `rod_sleeve`.
   - Bolt the `fork` to the end of the carriage arm with the M5 x 25 screw. The
     screw head goes in the recess inside the fork, and the nyloc nut goes
     under the arm. Tighten it until the fork turns without play.
   - Hang the sleeve between the fork ears on the two M5 x 16 screws.
7. **Guide rod.**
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
keeps the column and clamp square to each other.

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
4. **Flip.** Lift the guide rod so it rests up and out of the way. Back off
   the index knob about five turns, until the screw clears the notch. Turn the clamp half a turn so that the tip goes
   **down** and under, and the handle goes up and over the top. The handle side
   is too long to pass under the clamp. Retighten the knob into the notch and
   sharpen the second side at the same height setting.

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
  anything.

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

## What has and has not been checked

Checked by the build: everything in the list above.

Not checked: the parts have not been run through a slicer or printed, and the
sharpener has not been assembled. Fits depend on the printer, so treat the
clearances as a starting point. Clamp stiffness is the part most likely to
need work. The jaws are printed plastic, so tighten the clamp screws firmly
but not hard. Reprint the jaws thicker (`JAW_T`) if they flex.
