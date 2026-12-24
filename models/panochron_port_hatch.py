"""Port hatch for the Panochron's back pan (DRAFT: jack sizes not measured yet).

A black PETG plate that carries the three jacks (USB-C for the Pi, Ethernet, XT60 for
the LED power) and closes a 128 x 56 opening in the back pan, so the cables are
plugged in last and the pan comes off without unplugging. Spec: the shell thread's
ticker-enclosure/directions/merged/deeper-back/changes.md ("After the team review"),
drawings 6 and 7 beside it.

Section: a 2.0 mm lip with one flat outer face lies 4 mm over the pan's outside face
all round; the body fills the opening (0.5 clear a side) through the pan's 1.6 mm, so
each jack takes a 3.6 mm panel; a 2.4 x 6 rib runs round the body's inside edge, with
two cross ribs between the jacks. Ribs are notched where a jack's nut or washer needs
room. Zip-tie windows through the cross ribs. A pull tab on the bottom edge.

Fastening is separate (`fastening`) and still open: "screws" is the spec's two M3 x 6
flanged button heads through 12 mm end tabs into the pan's clinch nuts (one hole
slotted); "none" is the plate alone. A latch would be another mode.

Frame: x = 264 - X (the case's X along the bar seen from the back, 264 = the
opening's center), y = Y (up from the window center), z = 65.3 - Z (into the case
from the hatch face). So the "bottom" render shows the hatch as seen from behind the
case. Print orientation: as modeled, outer face down on the textured sheet (z = 0),
ribs up. No supports; the tie windows bridge 4 mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Align, Box, Cylinder, Pos, RectangleRounded, SlotCenterToCenter, extrude  # noqa: E402

A = (Align.MIN, Align.MIN, Align.MIN)
AC = (Align.CENTER, Align.CENTER, Align.MIN)
X0 = 264.0          # case X of the opening's center
DERIVED: dict = {}


def build(
    opening: tuple = (128.0, 56.0),   # pan opening (case X 200..328, Y +-28)
    opening_r: float = 3.0,
    body_clear: float = 0.5,          # body to opening, each side (coat and cut tolerance)
    lip_t: float = 2.0,
    lip_over: float = 4.0,            # lip over the pan's outside face
    pan_t: float = 1.6,               # body depth = the pan's thickness
    outline_r: float = 4.0,
    rib_w: float = 2.4,
    rib_h: float = 6.0,               # above the body's inside face
    cross_rib_X: tuple = (243.0, 288.0),   # case X (spec said ~245 and ~287; moved off a vent slot)
    jack_Y: float = -10.0,
    # Jacks, case X. ESTIMATES until measured on the parts.
    usbc_X: float = 224.0, usbc_hole_d: float = 22.2, usbc_nut_d: float = 29.5,
    eth_X: float = 266.0, eth_cut: tuple = (22.0, 18.0), eth_pitch: float = 32.0, eth_hole_d: float = 3.4,
    xt60_X: float = 308.0, xt60_cut: tuple = (16.0, 10.0), xt60_pitch: float = 28.0, xt60_hole_d: float = 3.4,
    washer_d: float = 7.0,            # M3 flat washer / nylock behind the plate
    tool_clear: float = 1.0,          # extra rib notch radius around a nut or washer
    vents_X: tuple = tuple(216.0 + 16 * i for i in range(7)),
    vent: tuple = (5.0, 18.0), vent_Y0: float = 7.0,
    tie_w: float = 4.0, tie_h: float = 2.6, tie_ys: tuple = (-16.0, 2.0),
    tab: tuple = (14.0, 5.0),         # pull tab on the bottom edge (w, out)
    fastening: str = "screws",        # "screws" (spec, pending) or "none"
    screw_X: tuple = (193.0, 335.0), screw_d: float = 3.4, screw_slot: float = 0.8,  # slot 3.4 x 4.2 at the 2nd
    tab_len: float = 12.0,            # lip at the ends with screws
):
    ox, oy = opening
    bx, by = ox - 2 * body_clear, oy - 2 * body_clear
    ends = tab_len if fastening == "screws" else lip_over
    lx, ly = ox + 2 * ends, oy + 2 * lip_over
    x = lambda X: X0 - X  # noqa: E731

    part = extrude(RectangleRounded(lx, ly, outline_r), lip_t)
    part += Pos(0, -ly / 2 + outline_r, 0) * Pos(0, -tab[1] / 2 - outline_r / 2, 0) * extrude(
        RectangleRounded(tab[0], tab[1] + outline_r, 2.0), lip_t)
    part += Pos(0, 0, lip_t) * extrude(RectangleRounded(bx, by, max(opening_r - body_clear, 0.5)), pan_t)
    top = lip_t + pan_t

    # Ribs: round the body's inside edge, and across between the jacks.
    ribs = Pos(0, 0, top) * (extrude(RectangleRounded(bx, by, max(opening_r - body_clear, 0.5)), rib_h)
                             - extrude(RectangleRounded(bx - 2 * rib_w, by - 2 * rib_w, 0.5), rib_h))
    for cX in cross_rib_X:
        ribs += Pos(x(cX), 0, top) * Box(rib_w, by - rib_w, rib_h, align=AC)
    # Room for nuts and washers.
    keep = [(x(usbc_X), jack_Y, usbc_nut_d / 2)]
    keep += [(x(eth_X) + s * eth_pitch / 2, jack_Y, washer_d / 2) for s in (-1, 1)]
    keep += [(x(xt60_X) + s * xt60_pitch / 2, jack_Y, washer_d / 2) for s in (-1, 1)]
    for kx, ky, r in keep:
        ribs -= Pos(kx, ky, top) * Cylinder(r + tool_clear, rib_h, align=AC)
    for cX in cross_rib_X:
        for ty in tie_ys:
            ribs -= Pos(x(cX), ty, top + 1.0) * Box(rib_w + 0.2, tie_w, tie_h, align=AC)
    part += ribs

    # Jack cutouts, through the plate.
    H = top + rib_h + 1
    part -= Pos(x(usbc_X), jack_Y, 0) * Cylinder(usbc_hole_d / 2, H, align=AC)
    part -= Pos(x(eth_X), jack_Y, 0) * Box(*eth_cut, H, align=AC)
    part -= Pos(x(xt60_X), jack_Y, 0) * Box(*xt60_cut, H, align=AC)
    for X, p, d in ((eth_X, eth_pitch, eth_hole_d), (xt60_X, xt60_pitch, xt60_hole_d)):
        for s in (-1, 1):
            part -= Pos(x(X) + s * p / 2, jack_Y, 0) * Cylinder(d / 2, H, align=AC)
    for vX in vents_X:
        part -= Pos(x(vX), vent_Y0 + vent[1] / 2, 0) * Box(*vent, H, align=AC)

    # Fastening (open: see the docstring).
    if fastening == "screws":
        for i, sX in enumerate(screw_X):
            if i == 1 and screw_slot > 0:
                part -= Pos(x(sX), 0, 0) * extrude(SlotCenterToCenter(screw_slot, screw_d), lip_t)
            else:
                part -= Pos(x(sX), 0, 0) * Cylinder(screw_d / 2, lip_t, align=AC)
    elif fastening != "none":
        raise ValueError(f"unknown fastening {fastening!r}")

    # Checks and the clearances worth knowing.
    inner_x, inner_y = bx / 2 - rib_w, by / 2 - rib_w
    xs_feat = [x(usbc_X) - usbc_nut_d / 2, x(usbc_X) + usbc_nut_d / 2]
    for X, p in ((eth_X, eth_pitch), (xt60_X, xt60_pitch)):
        xs_feat += [x(X) - p / 2 - washer_d / 2, x(X) + p / 2 + washer_d / 2]
    edge_rib_gap = min(inner_x - abs(v) for v in xs_feat)
    usbc_nut_to_edge_rib_y = inner_y - (abs(jack_Y) + usbc_nut_d / 2)
    vent_to_cross_rib = min(abs(x(vX) - x(cX)) - vent[0] / 2 - rib_w / 2 for vX in vents_X for cX in cross_rib_X)
    assert vent_to_cross_rib > 0.5, "a cross rib runs over a vent slot"
    assert vent_Y0 + vent[1] < inner_y, "vents run into the edge rib"
    DERIVED.clear()
    DERIVED.update(
        draft="jack sizes and screw spacing are estimates",
        outline=[round(lx, 1), round(ly + tab[1], 1)],
        panel_at_jacks=top,
        nut_or_washer_to_edge_rib_min=round(edge_rib_gap, 2),
        usbc_nut_to_edge_rib_y=round(usbc_nut_to_edge_rib_y, 2),
        vent_to_cross_rib=round(vent_to_cross_rib, 2),
        hatch_inside_face_Z=round(65.3 - top, 2),
        rib_tops_Z=round(65.3 - top - rib_h, 2),
    )
    return part


if __name__ == "__main__":
    build()
    print(DERIVED)
