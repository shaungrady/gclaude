"""Raspberry Pi 4 mount that is also the seam bracket between panels 1 and 2 of the
LED ticker (panel 1 is the left one seen from the back, the first in the data chain).

Two wide bands, one along each row of brass inserts, each screwed to the end insert
of both panels at the seam, carry the Pi on four short standoffs. The Pi straddles
the seam, over the panels' end regions, where the only things below it are the flat
ribbon plugs (panel 1 OUT, panel 2 IN) and the ribbon between them; both panels'
power plugs (mid-panel, wires straight up) stay clear. Nothing ties the bands
together under the Pi, so the inter-panel ribbon passes freely under it; a web beyond
the Pi's SD end (outboard of panel 1's OUT plug) ties them into one part. A fin along
each band's outer edge stiffens the seam against folding; the bottom fin has a gap
under the Pi's USB-C port for the plug. Zip-tie windows through the fins hold the
power leads, the USB-C and Ethernet extensions, and the Bonnet's ribbon.

The bands are 3 mm thick everywhere: under the Pi they must clear its bottom-side
solder legs (Ethernet, USB, GPIO; about 1.79 mm, measured). The middle inserts of all panels stay
free for the shell's retention rails.

The Pi lies with its SD end toward panel 1, Ethernet and USB toward panel 2, and the
GPIO edge (Bonnet) toward the panels' top. The Bonnet's ribbon plug is then near the
seam; the ribbon runs ~125 mm along the bar to panel 1's IN.

Bonnet: the Bonnet uses Pi Zero hole spacing, so only the Pi's two GPIO-side holes
line up with it. There two BRASS M2.5 x 11 male-female standoffs (6 mm stud) thread
their studs down through the Pi into the tapped posts (about 4.6 mm of thread; nylon
studs can't cut PETG), and the Bonnet sits on their female ends with M2.5 x 5 or 6
screws. The other two Pi holes take the same standoffs (Dec 28: one M2.5 kit, its 5 mm screws
too short for these holes; checked clear of the USB-C, HDMI and audio jacks, the up-angle plug,
the Bonnet and the case back), or M2.5 x 8 steel pan heads into tapped posts. So
the mount goes on the panels first (its M3 screws and the ribbon plugs under the Pi
stay reachable), then the Pi. gpio_side="screw_up" is the older way (M2.5 x 14 up
through a counterbore into a female-down standoff; its thread depended on the solder
legs and its counterbore ceiling prints in air). standoff="insert" for heat-set
inserts instead (M2.5 x 4, 4.2 mm hole).

Print orientation: as modeled, the face that sits on the panels down (z = 0), fins
and standoffs up. No overhangs. PETG, 4 perimeters (the standoffs are tapped). The post
height rounds up to a 0.2 mm layer, and each pilot has a 0.4 x 45-degree lead-in.

Model frame: the seam is at x = 0, panel 1 at x < 0, panel 2 at x > 0 (seen from the
back); Y up from the panels' bottom edge; Z out of the back, 0 at the insert tops. In
the panel frame of ticker_common it sits at x = 160.

Fasteners: 4 x M3 x 10 pan head on a flat washer (DIN 125, 7 x 0.5; Dec 28, Shaun's kit) into
the inserts: about 6.5 mm of thread in the 7.67 mm inserts, heads 5.9 above the insert tops
(the Pi's board 10.6), washers 0.96 from the fins; or M3 x 8 flanged button head (ISO 7380-2),
~5 mm of thread. Snug, about 0.2 N m. Zip ties:
put the locks on the fins' inner faces, never on top (the rail shelves are 3 mm above). Kapton
on the Pi's solder side helps where the ribbon passes under it. M2.5 into the tapped posts
(screws and standoff studs): by hand, about 0.15 N m at most, and don't re-tighten later
(a printed thread strips; the joint needs no preload). Re-snug the M3s once after the
first warm day.

Pi floor 10.6 (Dec 26): the soldered pins stick out about 1.79 below the board (M), the
mated ribbon plugs stand 7.61 above the insert tops (M), plus 1.2 between them (1.0 and
0.2 for the "about"), rounded up to 0.2. If the pins at the USB and Ethernet end run
longer than about 2.0, raise pi_floor by the difference.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Axis, Box, Cone, Cylinder, Pos, Align, SlotCenterToCenter, extrude,  # noqa: E402
                       Plane, fillet, chamfer)
import ticker_common as T  # noqa: E402

DERIVED: dict = {}


def build(
    plate_t: float = 3.0,        # band thickness (also under the Pi: clears its solder legs)
    pi_floor: float = None,      # Pi PCB bottom above the insert tops; None: legs + plug + PLUG_CLEAR
    standoff_d: float = None,    # standoff OD (None: 6.0 tapped, 8 with inserts)
    standoff: str = "tap",       # "tap": M2.5 screws or standoff studs cut their own thread; "insert"
    pilot_d: float = 2.5,        # M2.5 tapped, axis vertical (refs/joinery/fasteners.md)
    insert_d: float = 4.2,       # M2.5 heat-set insert hole
    pi_x0: float = -42.5,        # Pi's SD end (x); default centers the Pi on the seam
    pi_y0: float = None,         # Pi's USB-C edge (y); None centers it on the panels
    band_in: float = 4.0,        # band reaches this far past the Pi's hole rows toward the middle
    band_lo: float = 0.25,       # band starts this far inside the panel edge (fin outboard of the flanged heads)
    end_margin: float = 5.0,     # band reaches past the outermost hole or standoff
    fin_t: float = 2.25,         # outer-edge fin (5 extrusion widths)
    fin_h: float = 12.0,         # fin top above the insert tops (the shell's rails sit 16 up: keep 4 clear)
    tie_web: tuple = (-53.0, -47.0),  # web tying the bands, beyond the Pi's SD end and panel 1's OUT plug
    usbc_gap: float = 16.0,      # gap in the bottom fin under the Pi's USB-C port...
    usbc_open_to: float = -14.0, # ...running on toward the seam to here, for a side-exit plug and its cable
    screw_d: float = 3.6,        # M3 clearance, loose across the bar for the row spacing
    slot: float = 1.5,           # slot travel each way along the bar
    edge_r: float = 1.0,
    bottom_chamfer: float = 0.4,
    gpio_side: str = "tap",      # GPIO-side Pi holes: "tap" (brass M-F standoff studs), "screw_up" or "insert"
    lead_in: float = 0.4,        # 45-degree chamfer at the top of each tapped pilot
    post_foot: float = 0.6,      # 45-degree foot around each post's base (keeps 0.9 to an M3 head)
    up_hole_d: float = 2.9,      # M2.5 clearance through the column
    cbore_d: float = 5.6,        # counterbore for an M2.5 pan head (ISO 7045: 5.0 x 1.75)
    cbore_h: float = 2.2,
    tie_xs_lo: tuple = (-9.0, 10.0, 19.5),         # zip-tie windows in the bottom fin (x); off the seam
    tie_xs_hi: tuple = (),       # top fin: none (the shell's top rail runs over it; shell spec Dec 21)
    tie_groove: float = 1.0,     # groove in the fin's outer face over each window, so a tie sits flush
                                 # with the panel edge (the shell wall is right there)
    tie_w: float = 4.0,
    tie_h: float = 2.6,
):
    assert standoff in ("tap", "insert"), standoff
    assert gpio_side in ("screw_up", "tap", "insert"), gpio_side
    if standoff_d is None:
        standoff_d = 8.0 if "insert" in (standoff, gpio_side) else 6.0   # 6.0: inside the Pi's 6 mm hole keep-out pads
    if standoff == "insert":
        assert standoff_d >= 4.6 + 2 * 1.6 - 1e-6, "wall around the M2.5 insert (4.6 OD) < 1.6 mm (refs/joinery)"
    if pi_floor is None:
        import math
        pi_floor = round(math.ceil((T.PI_UNDER + T.PLUG_ABOVE + T.PLUG_CLEAR) / 0.2 - 1e-6) * 0.2, 2)
    H = T.PANEL_H
    if pi_y0 is None:
        pi_y0 = (H - T.PI_W) / 2
    hole_xs = sorted({pi_x0 + hx for hx, _ in T.PI_HOLES})
    hole_ys = sorted({pi_y0 + hy for _, hy in T.PI_HOLES})
    standoff_h = pi_floor - plate_t
    assert standoff_h >= 1.0

    # Plugs near the seam (seam frame): panel 1's OUT and power, panel 2's IN and power.
    plugs = [(c[0] - T.PANEL_W, c) for c in (T.HUB_OUT, T.POWER)] + [(c[0], c) for c in (T.HUB_IN, T.POWER)]
    pi_lo, pi_hi = pi_x0, pi_x0 + T.PI_L
    for x, (_, cy, w, h) in plugs:
        if T.POWER[1] == cy and abs(x - (pi_lo + pi_hi) / 2) < (T.PI_L + w) / 2:
            raise AssertionError(f"a power plug at x={x:.1f} is under the Pi")
    band_hi_lo = hole_ys[0] + band_in        # top of the bottom band
    band_lo_hi = hole_ys[1] - band_in        # bottom of the top band
    plug_y = min(cy - h / 2 for _, (_, cy, _, h) in plugs)
    assert band_hi_lo < plug_y and band_lo_hi > H - plug_y, "bands run into the plug zone"

    out_edge = T.HUB_OUT[0] - T.PANEL_W - T.HUB_OUT[2] / 2
    assert tie_web[1] < out_edge - 1.0, f"web runs into panel 1's OUT plug at x={out_edge:.1f}"
    x_lo = min(hole_xs[0] - end_margin, -T.END_X - end_margin, tie_web[0])
    x_hi = max(hole_xs[1], T.END_X) + end_margin
    A = (Align.MIN, Align.MIN, Align.MIN)
    part = None
    usbc_x = pi_x0 + 11.2                    # [R] USB-C center from the SD end
    for y0, y1, outer in ((band_lo, band_hi_lo, "lo"), (band_lo_hi, H - band_lo, "hi")):
        b = Pos(x_lo, y0, 0) * Box(x_hi - x_lo, y1 - y0, plate_t, align=A)
        fy = y0 if outer == "lo" else y1 - fin_t
        if outer == "lo":   # fin with a gap for the USB-C plug
            for a, c in ((x_lo, usbc_x - usbc_gap / 2), (max(usbc_x + usbc_gap / 2, usbc_open_to), x_hi)):
                if c - a > 2:
                    b += Pos(a, fy, 0) * Box(c - a, fin_t, fin_h, align=A)
        else:
            b += Pos(x_lo, fy, 0) * Box(x_hi - x_lo, fin_t, fin_h, align=A)
        part = b if part is None else part + b
    part += Pos(tie_web[0], band_hi_lo - 1, 0) * Box(tie_web[1] - tie_web[0], band_lo_hi - band_hi_lo + 2, plate_t, align=A)
    part = fillet(part.edges().filter_by(Axis.Z), radius=edge_r)
    part = chamfer(part.edges().group_by(Axis.Z)[0], length=bottom_chamfer)

    AC = (Align.CENTER, Align.CENTER, Align.MIN)
    for hx in hole_xs:
        for hy in hole_ys:
            part += Pos(hx, hy, plate_t) * Cylinder(standoff_d / 2, standoff_h, align=AC)
            if post_foot > 0:   # 45-degree foot: no sharp corner where a plug's push bends the post
                part += Pos(hx, hy, plate_t) * Cone(standoff_d / 2 + post_foot, standoff_d / 2, post_foot, align=AC)
    for hx in hole_xs:
        for hy in hole_ys:
            mode = gpio_side if hy == hole_ys[1] else standoff
            if mode == "screw_up":
                part -= Pos(hx, hy, 0) * Cylinder(up_hole_d / 2, pi_floor, align=AC)
                part -= Pos(hx, hy, 0) * Cylinder(cbore_d / 2, cbore_h, align=AC)
            else:
                d = pilot_d if mode == "tap" else insert_d
                part -= Pos(hx, hy, 0) * Cylinder(d / 2, pi_floor, align=AC)
                if mode == "tap" and lead_in > 0:
                    part -= Pos(hx, hy, pi_floor - lead_in) * Cone(d / 2, d / 2 + lead_in, lead_in, align=AC)
    for x in (-T.END_X, T.END_X):
        for y in (T.ROW_Y, H - T.ROW_Y):
            part -= extrude(Plane.XY * (Pos(x, y, 0) * SlotCenterToCenter(2 * slot, screw_d)), amount=plate_t)

    # Zip-tie windows through the fins, for the power leads and the USB-C and Ethernet
    # extensions along the top and bottom edges, with a groove up the outer face and
    # over the top so the tie sits flush with the panel edge.
    for xs, fy, outer_y in ((tie_xs_lo, band_lo, band_lo), (tie_xs_hi, H - band_lo - fin_t, H - band_lo)):
        for tx in xs:
            if fy < H / 2 and usbc_x - usbc_gap / 2 - tie_w < tx < max(usbc_x + usbc_gap / 2, usbc_open_to) + tie_w:
                continue
            assert x_lo + 1.5 < tx - tie_w / 2 and tx + tie_w / 2 < x_hi - 1.5, f"tie window at x={tx} is off the part"
            part -= Pos(tx - tie_w / 2, fy - 0.1, plate_t + 1.5) * Box(tie_w, fin_t + 0.2, tie_h, align=A)
            if tie_groove > 0:
                gy = outer_y - tie_groove if outer_y > H / 2 else outer_y
                gw = tie_w + 0.4
                part -= Pos(tx - gw / 2, gy, plate_t + 1.5) * Box(gw, tie_groove, fin_h, align=A)
                part -= Pos(tx - gw / 2, fy - 0.1, fin_h - tie_groove) * Box(gw, fin_t + 0.2, tie_groove + 0.1, align=A)

    head = T.M3_HEAD_D / 2
    assert fin_h <= T.SHELF_ABOVE - 3.0 + 1e-6, "fins must stay 3 mm under the shell's rail shelves"
    DERIVED.clear()
    DERIVED.update(
        pi_x0=pi_x0, pi_y0=round(pi_y0, 2), pi_floor=pi_floor, standoff_d=standoff_d,
        pi_clear_over_ribbon_plugs=round(pi_floor - T.PI_UNDER - T.PLUG_ABOVE, 2),
        pi_legs_over_bands=round(pi_floor - T.PI_UNDER - plate_t, 2),
        led_face_to_ribbon_plug_top=round(T.stack_depth(pi_floor), 1),
        bonnet_idc_x=round(pi_x0 + T.IDC_AT[0], 1),
        bonnet_ribbon_run_along_bar=round(pi_x0 + T.IDC_AT[0] - (T.HUB_IN[0] - T.PANEL_W), 1),
        head_to_fin=round(T.ROW_Y - head - (band_lo + fin_t), 2),
        head_to_pi_edge=round(pi_y0 - (T.ROW_Y + head), 2),
    )
    return part


if __name__ == "__main__":
    build()
    print(DERIVED)
