# Waveshare RGB-Matrix-P2.5-64x32 (standard), Pi 4 and RGB Matrix Bonnet

Reference for `models/ticker_*.py` (192x32 ticker: three panels side by side, Pi 4 with
the Adafruit RGB Matrix Bonnet #3211). Collected 2026-12-20. Tags: [W] Waveshare's
product page or drawing, [P] estimated from Waveshare's back-view photo (about +-1 mm),
[B] Adafruit's Bonnet board file, [R] Raspberry Pi 4 mechanical drawing, [E] estimate.
The numbers live in `models/ticker_common.py`; change them there after measuring.

## Panel

- Outline 160 x 80 mm, 14.5 mm from the LED face to the back frame [W] (Adafruit lists
  the same-size 2.5 mm panel #5036 as 160 x 80 x 14.7, M3 mounting).
- Six M3 brass inserts in the back frame [P]. Seen from the back, X from the left end,
  Y from the bottom edge: rows at Y 6.75 and 73.25; end inserts at X 16.5 and 143.5 in
  both rows; middle inserts at X 92.5 (top row) and 67.5 (bottom row). The pattern is
  point symmetric, so a panel turned upside down keeps it.
- Full-height rim bands about 13 mm wide along the top and bottom edges [P]; between
  them a recess with the PCB, drivers, capacitors and connectors.
- Seen from the back: HUB75 IN at X ~39 (left), OUT at X ~120 (right), VH4 power at
  X ~75, all near mid-height [W photo, P positions]. Data runs left to right seen from
  the back, so the chain starts at the panel that is on the right seen from the front.
- Small round features near the ends of the back frame, maybe alignment pins: X ~6.5,
  Y ~24.5 and X ~153.5, Y ~55.5 [P].
- The standard version ships a 16-pin ribbon "~30cm" and a power terminal adapter [W].
- Waveshare's 2D drawing exists as a DWG (github.com/waveshareteam/RGB-Matrix-Px-xx,
  hardware/dimensions/RGB-Matrix-Pxx-64x32/RGB-Matrix-P2.5-64x32-2D.dwg, AutoCAD 2018
  format); it couldn't be converted here, so the insert positions come from the photo.

## Pi 4 and Bonnet

- Pi 4: 85 x 56 mm, M2.5 holes 58 x 49 apart, 3.5 mm from the SD end and the long
  edges [R]. Ethernet at the far short edge, next to the GPIO side; USB below it;
  USB-C and micro HDMI on the long edge opposite the GPIO header.
- Bonnet: 65 x 30.66 mm board on the GPIO edge [B] (Adafruit: 66.4 x 30.7 x 13.1, power
  terminal block 11.5 mm tall). 2x8 shrouded IDC at (44.07, 5.08) in the Bonnet frame,
  i.e. 44 mm from the Pi's SD end and 31 mm from its USB-C edge [B]. DC jack overhangs the
  SD end.
- Heat sink: Adafruit #3084, 13 x 13 x 3.3 mm, on the SoC. With the SoC (~1.5 mm [E]) its top is
  about 5 mm above the Pi's PCB, under the Bonnet (11 mm up): ~6 mm of air above it. It
  doesn't change the stack depth or touch the mount, which is under the Pi.
- Stack [E]: Pi PCB bottom to Bonnet PCB bottom 12.4 mm (1.4 PCB + 2.5 header base +
  8.5 socket); a mated ribbon plug with the ribbon folded over stands about 14 mm above
  the Bonnet PCB.

## Where the Pi goes (decided 2026-12-20)

Every panel has its power plug mid-panel, a VH-4 whose wires come straight up and need
6 to 10 mm before they can bend, so the Pi can't sit over the middle of any panel
without a tall stack. It straddles the seam between panels 1 and 2 instead
(`ticker_pi_seam_mount.py`, which is also that seam's bracket): only panel 1's OUT and
panel 2's IN ribbon plugs and the flat ribbon between them are under it. The Bonnet
only lines up with the Pi's two GPIO-side holes (Pi Zero spacing [B]); there its 11 mm
male-female standoffs go male end down through the Pi into the mount.

## Ribbon reach

Chain: panel 1 (left seen from the back) IN <- Bonnet; panel 1 OUT -> panel 2 IN;
panel 2 OUT -> panel 3 IN. The Bonnet's plug sits ~2 mm from the seam, ~122 mm along the
bar from panel 1's IN, plus ~35 mm up and down and two folds: ~170 mm of the 300 mm
ribbon. Neighbor hops are ~80 mm, so those ribbons have ~200 mm of slack. Under the Pi
there's only ~1.5 mm over the plugs, so at seam 1-2 loop the slack out past the Pi's SD
end and fold it flat into panel 1's recess; at seam 2-3 tie it on the bracket's web (tie
tunnel under it). Or use ~100 mm 2x8 IDC ribbons for the two hops.
hzeller's default mapping shows the image the right way round with this chain, as long
as every panel's frame arrows point up (else `--led-pixel-mapper=Rotate:180`).

## Measured (owner, 2026-12-21, calipers, unrounded)

Back frame height 78.77. One top/bottom hole pair: inside edges 62.32, outside 67.39, so
holes 2.54 (M3 thread) and rows 64.86 apart. Left end to the middle holes' near edges:
top 90.22, bottom 65.42 (centers 91.49, 66.69). Facing hole edges: bottom left to middle
47.39 (49.93 centers); across the seam of two butted panels 31.85 (34.39 centers). The
backs taper in from the LED face, so with the panels flat and touching at their faces the
seam holes may be up to ~35.6 apart; the parts are centered on 35.0 and their slots take
32.0 to 38.0. Re-measure the seam with both panels face down on a flat table. Rows assumed centered (6.96 from each edge). The
owner reads the middle holes as mirror images, which implies a back frame ~158 long;
unresolved, and it doesn't affect the printed parts. F: 7.67 mm screw-hole depth (owner, 2026-12-22); the parts' screws put ~5 mm of thread
in the insert: M3 x 8 through the Pi mount, M3 x 10 through the seam bracket, flanged button
heads (ISO 7380-2) or 7 mm washers, since a plain button head on a slot crushes PETG.

## Second team review (Dec 24), printed parts

Applied: flanged heads or 7 mm washers (fins moved out to clear 6.9 mm flanges); M2.5
counterbores 5.6 x 2.2; the mount's bottom fin open from the USB-C port toward the seam
(x -39 to -14) for a side-exit plug; M3 x 8 / x 10; pockets 1 mm deep under the seam
bracket's web over the end bosses; fins 3 mm under the rail shelves (now 15 above the
inserts). Notes: zip-tie locks on the fins' inner faces, never on top; Kapton on the Pi's
solder side or shorter ribbons where the ribbon passes under it (estimates leave 0.3 to
1.5 mm); re-tighten the M2.5 screws after the first long full-white run; never PLA.

## Measure on the real panels before printing

Letters match the diagram `measure-panel-back.png` (panel back, IN on the left).

- A: end holes from each panel end (16.5). B, C: middle holes from the left end (92.5
  top, 67.5 bottom). D: rows from the top and bottom edges (6.75). E: row to row (66.5).
- F: thread depth of the inserts: 7.67 measured (keep screws 1 mm short of it).
- G: a mated HUB75 plug with its ribbon folded, height above the insert tops (design 4). Measured Dec 24: 7.61 (6.75 over a 0.86 card across the insert tops); the ribbon leaves the plug's side below its flat top, so nothing folds over it. The Pi floor is now the solder legs + 7.61 + 1.0 (11.11 with legs at 2.5), and the LED face to the Bonnet's plug top 53.6.
- H: the power plug with its wires bent over, height above the insert tops.
- I: the round features near the panel ends: position, pin or hole, diameter, height.
- K: the IN, PWR and OUT connector edges from the left end and the bottom edge, and which
  way the power plug goes in (straight down or from the side).
- J: the big black bosses, walls and rim: level with the insert tops?
- Also: the real ribbon length; how far the Pi's solder legs stick out under it (2.5);
  the Pi to Bonnet board gap (~11, the standoff length) and the mated ribbon plug height
  on the Bonnet; the heat sink top to the Bonnet's underside pins; the right-angle USB-C
  plug's head past the port (must stay under ~10 mm); the Ethernet plug plus boot length;
  that a screw doesn't bottom out in an insert and push on the LED board (check by hand).
