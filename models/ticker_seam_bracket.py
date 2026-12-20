"""Seam bracket joining two neighboring LED ticker panels (print two: one per seam).

Two straps, one along each row of brass inserts, each screwed to the end insert of
both panels, tied together by a flat web over the seam. A fin along the inner edge
of each strap stiffens the seam against folding, so the two LED faces stay in one
plane. The straps sit on the panels' full-height rim bands; the web lies over the
seam and stays low (5 mm) so the HUB75 ribbon between the panels can pass over it.
The X slots let the panels be pushed together before tightening, and take up the
uncertainty in the insert positions (estimated from Waveshare's photo: measure).

Not used: the middle inserts of each panel (the Pi mount uses the center panel's)
and the outer end inserts of panels 1 and 3, so those stay free for the shell's
retention rails.

Print orientation: as modeled, the face that sits on the panels down (z = 0), fins
up. No overhangs. PETG, 4 perimeters.

Model frame: the seam is at x = 0; the left panel (seen from the back) is at x < 0,
the right one at x > 0. Y up from the panels' bottom edge, Z out of the back, 0 at
the insert tops. In the panel frame of ticker_common, a seam bracket sits at
x = 160 or 320.

Fasteners: 4 x M3 x 10 button or pan head into the inserts (straps are 5 mm).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Axis, Box, Compound, Pos, Align, SlotCenterToCenter, extrude, Plane, fillet, chamfer  # noqa: E402
import ticker_common as T  # noqa: E402

DERIVED: dict = {}


def build(
    strap_t: float = 5.0,       # strap and web thickness
    strap_len: float = 48.0,    # strap length across the seam
    strap_lo: float = 1.0,      # strap edge nearest the panel edge, from that edge
    strap_hi: float = 13.0,     # strap inner edge, from the panel edge (the rim's inner edge)
    fin_t: float = 2.4,         # fin thickness (about 5 extrusion widths)
    fin_h: float = 12.0,        # fin top above the insert tops
    web_w: float = 6.0,         # web width over the seam (clear of the end pins [P])
    screw_d: float = 3.4,       # M3 clearance
    slot: float = 1.5,          # slot travel each way along X
    edge_r: float = 1.0,
    bottom_chamfer: float = 0.4,
    count: int = 2,             # copies side by side on the bed (one per seam); 1 for the in-use part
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
    part = chamfer(part.edges().group_by(Axis.Z)[0], length=bottom_chamfer)

    for x in (-T.END_X, T.END_X):
        for y in (T.ROW_Y, H - T.ROW_Y):
            sk = Pos(x, y, 0) * SlotCenterToCenter(2 * slot, screw_d)
            part -= extrude(Plane.XY * sk, amount=strap_t)

    # Clearances worth knowing: the web to the end pins, screw heads (5.7 mm) to the fins.
    pin_gap = min(abs(px - T.PANEL_W if px > T.PANEL_W / 2 else px) for px, _ in T.PINS) - web_w / 2
    DERIVED.clear()
    DERIVED.update(
        web_to_pin_center=round(pin_gap, 2),
        head_to_fin=round((strap_hi - fin_t) - (T.ROW_Y + 5.7 / 2), 2),
        holes_across_seam=2 * T.END_X,
    )
    assert pin_gap > 2.0, "web runs into the end pins"
    if count > 1:
        part = Compound(children=[Pos(i * (strap_len + 8), 0, 0) * part for i in range(count)])
    return part


if __name__ == "__main__":
    build()
    print(DERIVED)
