"""Seam bracket joining panels 2 and 3 of the LED ticker (seam 1-2 is ticker_pi_seam_mount.py,
which carries the Pi).

Two straps, one along each row of brass inserts, each screwed to the end insert of
both panels, tied together by a flat web over the seam. A fin along the inner edge
of each strap stiffens the seam against folding, so the two LED faces stay in one
plane. The straps sit on the panels' full-height rim bands; the web lies over the
seam and stays low (5 mm) so the HUB75 ribbon between the panels can pass over it.
Cable helpers: zip-tie windows through both fins (power leads, the USB-C and
Ethernet extensions running along the bar), and a tunnel along the web under the
HUB75 ribbon, so one tie can hold the ribbon's folded slack (the stock ribbon is
~300 mm for an ~80 mm hop) down on the web.
The X slots let the panels be pushed together before tightening, and take up the
uncertainty in the insert positions (estimated from Waveshare's photo: measure).

Not used: the middle inserts of each panel and the outer end inserts of panels 1
and 3, so those stay free for the shell's retention rails.

Print orientation: as modeled, the face that sits on the panels down (z = 0), fins
up. No overhangs. PETG, 4 perimeters.

Model frame: the seam is at x = 0; the left panel (seen from the back) is at x < 0,
the right one at x > 0. Y up from the panels' bottom edge, Z out of the back, 0 at
the insert tops. In the panel frame of ticker_common, a seam bracket sits at
x = 320.

Fasteners: 4 x M3 x 10 pan head on a flat washer (DIN 125, 7 x 0.5; Dec 28, Shaun's kit) into
the inserts: about 4.5 mm of thread in the 7.67 mm inserts, heads 7.9 above the insert tops
(the rail shelves 15), washers 1.5 from the fins; or M3 x 10 flanged button head (ISO 7380-2),
~5 mm of thread. Snug, about 0.2 N m. Zip-tie
locks go on the fins' inner faces, never on top (the rail shelves are 3 mm above).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Axis, Box, Compound, Polygon, Pos, Align, SlotCenterToCenter, extrude, Plane, fillet, chamfer  # noqa: E402
import ticker_common as T  # noqa: E402

DERIVED: dict = {}


def build(
    strap_t: float = 5.0,       # strap and web thickness
    strap_len: float = 50.0,    # strap length across the seam
    strap_lo: float = 1.0,      # strap edge nearest the panel edge, from that edge
    strap_hi: float = 14.2,     # strap inner edge, from the panel edge (fin clear of flanged heads)
    fin_t: float = 2.25,        # fin thickness (5 extrusion widths)
    fin_h: float = 12.0,        # fin top above the insert tops (rail shelves 15 up: 3 clear)
    web_w: float = 6.0,         # web width over the seam (clear of the end pins [P])
    screw_d: float = 3.6,       # M3 clearance, loose across the bar for the row spacing
    slot: float = 1.5,          # slot travel each way along X
    edge_r: float = 1.0,
    bottom_chamfer: float = 0.4,
    count: int = 1,             # copies side by side on the bed
    tie_xs: tuple = (-22.0, -8.0, 8.0, 22.0),  # zip-tie windows through each fin (x), clear of the screw heads
    tie_w: float = 4.0,         # window width (fits ties up to ~3.6 mm wide)
    tie_h: float = 2.6,         # window height (ties up to ~1.5 mm thick)
    ribbon_tie: bool = True,    # tunnel along the web under the ribbon, for a tie around its folded slack
    ribbon_y: tuple = (25.0, 53.0),  # tunnel span; 45-degree ramps up to the top at each end
                                     # (open over 5.5 mm), roof between; the ribbon (20.3 wide) crosses at y ~29..49
    ribbon_web_w: float = 10.0, # web width along the tunnel (clear of the end pins at y ~24.5, 55.5)
    boss_pocket: float = 0.0,   # pocket in the web's underside over the end bosses; off (Dec 27 audit): its
                                # ceiling printed as unanchored lines and it didn't clear a 9 mm boss anyway
    boss_y: tuple = (34.5, 46.5),   # (9 mm bosses at y ~40.5 [P]), so a proud boss can't rock it
):
    A = (Align.MIN, Align.MIN, Align.MIN)
    half = strap_len / 2
    H = T.PANEL_H
    part = None
    for y0, y1 in ((strap_lo, strap_hi), (H - strap_hi, H - strap_lo)):
        s = Pos(-half, y0, 0) * Box(strap_len, y1 - y0, strap_t, align=A)
        fy = y1 - fin_t if y0 < H / 2 else y0
        s += Pos(-half, fy, 0) * Box(strap_len, fin_t, fin_h, align=A)
        part = s if part is None else part + s
    part += Pos(-web_w / 2, strap_hi - 1, 0) * Box(web_w, H - 2 * strap_hi + 2, strap_t, align=A)
    part = fillet(part.edges().filter_by(Axis.Z), radius=edge_r)
    if ribbon_tie:
        wide = Pos(-ribbon_web_w / 2, ribbon_y[0] + 2, 0) * Box(ribbon_web_w, ribbon_y[1] - ribbon_y[0] - 4, strap_t, align=A)
        part += fillet(wide.edges().filter_by(Axis.Z), radius=edge_r)
    part = chamfer(part.edges().group_by(Axis.Z)[0], length=bottom_chamfer)

    for x in (-T.END_X, T.END_X):
        for y in (T.ROW_Y, H - T.ROW_Y):
            sk = Pos(x, y, 0) * SlotCenterToCenter(2 * slot, screw_d)
            part -= extrude(Plane.XY * sk, amount=strap_t)

    # Zip-tie windows through the fins (bridged tops, no supports).
    for y0, y1 in ((strap_lo, strap_hi), (H - strap_hi, H - strap_lo)):
        fy = y1 - fin_t if y0 < H / 2 else y0
        for tx in tie_xs:
            part -= Pos(tx - tie_w / 2, fy - 0.1, strap_t + 1.5) * Box(tie_w, fin_t + 0.2, tie_h, align=A)
    # Ribbon tie tunnel: 1 mm floor, 3.2 wide, 1.6 to its eaves and 3.2 at its gable peak, with a
    # 45-degree ramp up to the top at each end, so a tie pushed in one end turns up and out of
    # the other by itself; it then goes around the folded ribbon lying on the roof.
    if ribbon_tie:
        y0, y1 = ribbon_y
        rise = strap_t + 0.1 - 1.0
        roof_lo, roof_hi = y0 + rise + 1.5, y1 - rise - 1.5
        tw, eave = 3.2, 2.6        # Dec 28 review: a 45-degree gable roof (peak 4.2), not a flat
        pts = [(y0, strap_t + 0.1), (y0 + rise, 1.0), (y1 - rise, 1.0), (y1, strap_t + 0.1),   # one that sagged
               (roof_hi, strap_t + 0.1), (roof_hi, eave), (roof_lo, eave), (roof_lo, strap_t + 0.1)]
        prof = Plane.YZ * Polygon(*pts, align=None)
        part -= Pos(-tw / 2, 0, 0) * extrude(prof, amount=tw)
        gable = Plane.XZ * Polygon((-tw / 2, eave - 0.01), (tw / 2, eave - 0.01), (0, eave + tw / 2), align=None)
        g = extrude(gable, amount=roof_hi - roof_lo + 0.02)
        part -= Pos(0, roof_lo - 0.01 - g.bounding_box().min.Y, 0) * g

    # Pockets under the web over the end bosses (x beyond the tie tunnel's walls).
    if boss_pocket > 0:
        for sx in (-1, 1):
            x0 = 3.0 if sx > 0 else -ribbon_web_w / 2 - 0.1
            w = ribbon_web_w / 2 - 3.0 + 0.1
            part -= Pos(x0, boss_y[0], 0) * Box(w, boss_y[1] - boss_y[0], boss_pocket, align=A)

    # Clearances worth knowing: the web to the end pins, screw heads (5.7 mm) to the fins.
    pin_gap = min(abs(px - T.PANEL_W if px > T.PANEL_W / 2 else px) for px, _ in T.PINS) - web_w / 2
    if ribbon_tie:   # the wide part of the web must stay clear of the pins in Y
        pin_ys = [py for _, py in T.PINS]
        assert all(py + T.PIN_D / 2 < ribbon_y[0] or py - T.PIN_D / 2 > ribbon_y[1] for py in pin_ys) or \
            ribbon_web_w / 2 < min(abs(px - T.PANEL_W if px > 80 else px) for px, _ in T.PINS) - T.PIN_D / 2
    DERIVED.clear()
    DERIVED.update(
        web_to_pin_center=round(pin_gap, 2),
        head_to_fin=round((strap_hi - fin_t) - (T.ROW_Y + T.M3_HEAD_D / 2), 2),
        holes_across_seam=2 * T.END_X,
    )
    assert pin_gap > 2.0, "web runs into the end pins"
    if count > 1:
        part = Compound(children=[Pos(i * (strap_len + 8), 0, 0) * part for i in range(count)])
    return part


if __name__ == "__main__":
    build()
    print(DERIVED)
