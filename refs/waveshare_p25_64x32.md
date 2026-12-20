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

## Ribbon reach (Pi on the center panel)

Chain: panel 1 (left seen from the back) IN <- Bonnet; panel 1 OUT -> panel 2 IN;
panel 2 OUT -> panel 3 IN. With `ticker_pi_mount` defaults the Bonnet's plug sits at
center-panel X ~91, so it is ~210 mm along the bar to panel 1's IN (X ~39) plus ~35 mm
up and down: about 250 mm of the 300 mm ribbon. Neighbor hops are ~80 mm, so those
ribbons have ~200 mm of slack to fold. The center panel is the farthest the Pi can go
from panel 1: on panel 3 the Bonnet ribbon would need ~330 mm.

## Measure on the real panels before printing

1. Insert positions with calipers on one panel: end inserts from each end (16.5), middle
   inserts from the left end seen from the back, IN side on the left (top 92.5, bottom
   67.5), rows from the top and bottom edges (6.75). Slots allow +-1.5 mm along the bar.
2. Thread depth of the inserts (M3 x 10 for the brackets needs ~5 mm, M3 x 8 for the
   Pi mount ~5 mm).
3. That the rim bands are flush with the insert tops, and their width (13).
4. On the center panel, how far a mated HUB75 plug (ribbon folded) and the power plug
   stand above the insert tops (design: 4 mm or less; else raise `standoff_h`).
5. The round features near the panel ends: pin or hole, position, height above the frame.
6. With two panels butted together, the X distance between neighboring end inserts
   across the seam (33.0).
