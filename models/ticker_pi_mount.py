"""Raspberry Pi 4 mount for the back of the LED ticker's center panel.

A flat frame that screws to the panel's two middle M3 brass inserts (top row and
bottom row) and carries the Pi on four short standoffs. It sits on the panel's
full-height rim bands at top and bottom and bridges the recess with two ribs under
the Pi's mounting holes, leaving the HUB75 IN, OUT and power plugs open between and
beside the ribs. The open middle also lets air reach the underside of the Pi.

The Pi lies with its SD end toward the panel's HUB75 IN side (the left seen from the
back, toward panel 1 of the chain), Ethernet and USB toward the OUT side, and the
GPIO edge (with the RGB Matrix Bonnet) toward the panel's top. The Bonnet's ribbon
plug then sits near the middle of the center panel; the 30 cm ribbon reaches panel
1's IN with about 50 mm to spare (see refs/waveshare_p25_64x32.md).

Print orientation: as modeled, the face that sits on the panel's inserts on the bed
(z = 0), standoffs up. No overhangs. PETG, 4 perimeters (the standoffs are tapped).

Model frame: the panel frame of ticker_common (X along the panel from its left edge
seen from the back, Y up from its bottom edge, Z out of the back, 0 at the insert
tops). layout="assembled" returns the same part in that frame (it is printed as is).

Fasteners: 2 x M3 x 8 button or pan head into the panel's inserts (plate is 3 mm);
4 x M2.5 x 6 to 8 pan head through the Pi into the standoffs' pilot holes, or set
standoff="insert" for M2.5 heat-set inserts (4.0 mm hole, 4 mm long).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Axis, Box, Cylinder, Pos, Align, SlotCenterToCenter, extrude, Plane, fillet  # noqa: E402
import ticker_common as T  # noqa: E402

DERIVED: dict = {}


def build(
    plate_t: float = 3.0,        # plate thickness
    standoff_h: float = 4.0,     # standoff height above the plate (Pi PCB bottom = plate_t + standoff_h)
    standoff_d: float = 6.5,     # standoff OD (M2.5 pilot: 2.5-3x the pilot)
    standoff: str = "tap",       # "tap": M2.5 screws cut their own thread; "insert": M2.5 heat-set
    pilot_d: float = 2.5,        # M2.5 tapped, axis vertical (refs/joinery/fasteners.md)
    insert_d: float = 4.0,       # M2.5 heat-set insert hole
    pi_x0: float = 46.5,         # Pi's SD end, panel X (keeps the ribs clear of the HUB75 plugs)
    pi_y0: float = None,         # Pi's USB-C edge, panel Y (None: Pi centered on the panel)
    band_w: float = 11.5,        # width of the top and bottom bands (they sit on the rim)
    band_margin: float = 0.75,   # bands stop this far inside the panel's top and bottom edges
    rib_w: float = 8.0,          # ribs under the Pi's hole columns
    screw_d: float = 3.4,        # M3 clearance
    slot: float = 1.5,           # slot travel each way along X for the insert positions [P]
    corner_r: float = 3.0,       # inside corner fillets of the windows
    layout: str = "print",
):
    assert layout in ("print", "assembled"), f"unknown layout {layout!r}"
    assert standoff in ("tap", "insert"), standoff
    if pi_y0 is None:
        pi_y0 = (T.PANEL_H - T.PI_W) / 2
    hole_xs = sorted({pi_x0 + hx for hx, _ in T.PI_HOLES})
    hole_ys = sorted({pi_y0 + hy for _, hy in T.PI_HOLES})

    # Keep the ribs clear of the plugs that stand above the insert tops.
    for cx, _, w, _ in (T.HUB_IN, T.HUB_OUT, T.POWER):
        for hx in hole_xs:
            gap = abs(hx - cx) - (w + rib_w) / 2
            assert gap > 0.5, f"rib at x={hx} runs over a plug at x={cx} (gap {gap:.1f})"

    y_lo, y_hi = band_margin, T.PANEL_H - band_margin
    x_lo = min(hole_xs[0], T.MID_BOT_X, T.MID_TOP_X) - rib_w / 2
    x_hi = max(hole_xs[1], T.MID_BOT_X, T.MID_TOP_X) + rib_w / 2
    A = (Align.MIN, Align.MIN, Align.MIN)

    plate = Pos(x_lo, y_lo, 0) * Box(x_hi - x_lo, y_hi - y_lo, plate_t, align=A)
    win = Pos(hole_xs[0] + rib_w / 2, y_lo + band_w, 0) * Box(
        hole_xs[1] - hole_xs[0] - rib_w, (y_hi - y_lo) - 2 * band_w, plate_t, align=A)
    plate -= win
    plate = fillet(plate.edges().filter_by(Axis.Z), radius=corner_r)

    # Standoffs on the ribs.
    for hx in hole_xs:
        for hy in hole_ys:
            plate += Pos(hx, hy, plate_t) * Cylinder(standoff_d / 2, standoff_h,
                                                     align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Pilot or insert holes, through (open at the bed: easier to print, longer engagement).
    hole_d = pilot_d if standoff == "tap" else insert_d
    for hx in hole_xs:
        for hy in hole_ys:
            plate -= Pos(hx, hy, 0) * Cylinder(hole_d / 2, plate_t + standoff_h,
                                               align=(Align.CENTER, Align.CENTER, Align.MIN))
    # M3 slots at the two middle inserts, slotted along X for the photo estimate.
    for ix, iy in ((T.MID_BOT_X, T.ROW_Y), (T.MID_TOP_X, T.PANEL_H - T.ROW_Y)):
        sk = Pos(ix, iy, 0) * SlotCenterToCenter(2 * slot, screw_d)
        plate -= extrude(Plane.XY * sk, amount=plate_t)

    # Ribs must reach the rim bands for the plate to sit on the frame, and the Pi must
    # clear the plugs (PLUG_ABOVE is an estimate: measure it).
    pi_floor = plate_t + standoff_h
    DERIVED.clear()
    DERIVED.update(
        pi_x0=pi_x0, pi_y0=round(pi_y0, 2), pi_floor=pi_floor,
        pi_clear_over_plugs=round(pi_floor - T.PI_UNDER - T.PLUG_ABOVE, 2),
        led_face_to_ribbon_plug_top=round(T.stack_depth(pi_floor), 1),
        bonnet_idc_xy=(round(pi_x0 + T.IDC_AT[0], 1), round(pi_y0 + T.BONNET_Y0 + T.IDC_AT[1], 1)),
        screw_heads_outside_pi=all(abs(iy - (pi_y0 + T.PI_W / 2)) > T.PI_W / 2 + 2.8
                                   for iy in (T.ROW_Y, T.PANEL_H - T.ROW_Y)),
    )
    return plate


if __name__ == "__main__":
    build()
    print(DERIVED)
