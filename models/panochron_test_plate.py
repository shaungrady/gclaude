"""All-in-one test plate for the Panochron's printed parts (Dec 24).

One plate of small numbered pieces, each settling something a caliper can't, at the
real parts' settings (PETG, 4 perimeters, 40%). It includes the port hatch's latch
test (pieces 1 and 2), so it replaces panochron_hatch_latch_test.py.

1  Hatch latch: the hatch's tab end with one hook pair (panochron_port_hatch).
2  Trial frame for 1: the back pan's opening left end and hook notches, 1.8 thick
   (about the powder-coated 1.6 sheet).
3  USB-C jack rings, 3.6 thick (the hatch's panel), holes 21.8 (3S), 22.2 (3M), 22.6 (3L).
(The Ethernet and XT60 cutouts are a rectangle and two holes each: a caliper on the
jacks settles them, so jack_frame() is kept here but left off the plate.)
4  Solder-leg gauge: 6 fingers 1.6 to 3.6 thick in 0.4 steps, labeled in tenths.
5  Pi mount corner: a 3 mm band with an M3 slot and the fin beside it, three tapped
   M2.5 posts (pilots 2.3 / 2.5 / 2.7, left to right from the "screw up" post) and that post (2.9 through, 5.6 x 2.2
   counterbore under it), all at the mount's post height (Pi floor 11.11).
6  Seam template: the seam bracket's four slots (35 across the seam, rows 64.86 apart,
   +-1.5 slots) in a flat 1.6 H with a tick at each slot's center.

Print orientation: as modeled, everything flat on the bed; piece 1 outer face down.
Labels are raised 0.6 on top faces that don't bear on anything.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Box, Compound, Cylinder, FontStyle, Pos, RectangleRounded,  # noqa: E402
                       SlotCenterToCenter, Text, extrude)
import panochron_port_hatch as HATCH  # noqa: E402
import ticker_common as T  # noqa: E402

A = (Align.MIN, Align.MIN, Align.MIN)
AC = (Align.CENTER, Align.CENTER, Align.MIN)
DERIVED: dict = {}


def label(s: str, x: float, y: float, z: float, size: float = 6.0, h: float = 0.6):
    return Pos(x, y, z) * extrude(Text(s, font_size=size, font_style=FontStyle.BOLD,
                                       align=(Align.MIN, Align.MIN)), h)


def _flat(part, x0, y0):
    """Move a part so its bounding box starts at (x0, y0, 0)."""
    bb = part.bounding_box()
    return Pos(x0 - bb.min.X, y0 - bb.min.Y, -bb.min.Z) * part


def latch_pieces(cut_X=229.0, frame_t=1.8, frame=(183.0, 246.0, 33.0), opening=(197.0, 240.0, 26.0),
                 notch=(203.5, 214.5, 28.0)):
    x = lambda X: HATCH.X0 - X  # noqa: E731
    full = HATCH.build(jacks=False)
    piece = full & HATCH._box(191.0, cut_X, -31, 31, 0, 20)
    bh = 25.5
    top = 2.0 + 1.6
    piece += HATCH._box(cut_X - 2.4, cut_X, -bh, bh, top, top + 6.0)
    piece += label("1", x(220.0) - 2.5, -14.0, top)
    fX0, fX1, fh = frame
    pan = Pos(x((fX0 + fX1) / 2), 0, 0) * extrude(RectangleRounded(fX1 - fX0, 2 * fh, 3.0), frame_t)
    o0, o1, oh = opening
    pan -= Pos(x((o0 + o1) / 2), 0, 0) * extrude(RectangleRounded(o1 - o0, 2 * oh, 2.0), frame_t)
    for s in (-1, 1):
        y0, y1 = sorted((s * (oh - 0.5), s * notch[2]))
        pan -= HATCH._box(notch[0], notch[1], y0, y1, 0, frame_t)
    pan += label("2", x(240.0), -32.6, frame_t, size=2.4)
    return piece, pan


def usbc_rings(ids=(21.8, 22.2, 22.6), wall=3.5, t=3.6, pitch=None):
    parts = []
    od = max(ids) + 2 * wall
    pitch = pitch or od + 3
    for i, d in enumerate(ids):
        cx = i * pitch
        ring = Pos(cx, 0, 0) * (Cylinder(od / 2, t, align=AC) - Cylinder(d / 2, t, align=AC))
        tab = Pos(cx, -od / 2 - 2.5, 0) * Box(16, 9, t, align=AC)   # overlaps the ring: one body
        ring += tab
        ring += label("3" + "SML"[i], cx - 4.3, -od / 2 - 6.2, t, size=4.0)
        parts.append(ring)
    return parts


def jack_frame(num, cut, pitch, slot, hole_d=3.4, border=3.0, t=3.6):
    w = pitch + slot + hole_d + 2 * border
    h = max(cut[1], hole_d) + 2 * border + 5
    f = Pos(0, 2.5, 0) * Box(w, h, t, align=AC)
    f -= Box(*cut, t, align=AC)
    for s in (-1, 1):
        f -= Pos(s * pitch / 2, 0, 0) * extrude(SlotCenterToCenter(slot, hole_d), t)
    f += label(num, -w / 2 + 2, cut[1] / 2 + 0.8, t, size=4.0)
    return f


def leg_gauge(t0=1.6, t1=3.6, step=0.4, w=5.0, pitch=7.0, finger=14.0, root=(8.0, 3.0)):
    n = int(round((t1 - t0) / step)) + 1
    lead = 8.0                       # a plain end for the piece number
    g = Pos(-lead, 0, 0) * Box(n * pitch + lead, root[0], root[1], align=A)
    for i in range(n):
        th = t0 + i * step
        g += Pos(i * pitch + (pitch - w) / 2, root[0], 0) * Box(w, finger, th, align=A)
        g += label(f"{int(round(th * 10))}", i * pitch + 0.9, 2.0, root[1], size=4.0)
    g += label("4", -lead + 1.5, 1.5, root[1], size=5.0)
    return g


def mount_corner(plate_t=3.0, pi_floor=11.11, post_d=6.0, pilots=(2.3, 2.5, 2.7), up_d=2.9,
                 cbore=(5.6, 2.2), screw_d=3.6, slot=1.5, fin=(2.25, 12.0)):
    w, h = 44.0, 27.0
    c = Box(w, h, plate_t, align=A)
    c += Pos(0, 0, 0) * Box(18.0, fin[0], fin[1], align=A)       # outer-edge fin beside the slot
    head_y = fin[0] + 1.01 + T.M3_HEAD_D / 2                     # head_to_fin as on the mount
    c -= Pos(9.0, head_y, 0) * extrude(SlotCenterToCenter(2 * slot, screw_d), plate_t)
    posts_x = (19.5, 28.0, 36.5)
    py = 18.5
    for px, d in zip(posts_x, pilots):
        c += Pos(px, py, 0) * Cylinder(post_d / 2, pi_floor, align=AC)
        c -= Pos(px, py, 1.0) * Cylinder(d / 2, pi_floor, align=AC)
    ux, uy = 9.0, 19.5
    c += Pos(ux, uy, 0) * Cylinder(post_d / 2, pi_floor, align=AC)
    c -= Pos(ux, uy, 0) * Cylinder(up_d / 2, pi_floor, align=AC)
    c -= Pos(ux, uy, 0) * Cylinder(cbore[0] / 2, cbore[1], align=AC)
    c += label("5", 38.5, 2.0, plate_t, size=5.0)
    return c


def seam_template(t=1.6, strap=(1.0, 14.2), strap_len=50.0, web_w=8.0, screw_d=3.6, slot=1.5):
    H = T.PANEL_H
    half = strap_len / 2
    p = Pos(-half, strap[0], 0) * Box(strap_len, strap[1] - strap[0], t, align=A)
    p += Pos(-half, H - strap[1], 0) * Box(strap_len, strap[1] - strap[0], t, align=A)
    p += Pos(-web_w / 2, strap[1] - 1, 0) * Box(web_w, H - 2 * strap[1] + 2, t, align=A)
    for y in (T.ROW_Y, H - T.ROW_Y):
        for s in (-1, 1):
            x = s * T.END_X
            p -= Pos(x, y, 0) * extrude(SlotCenterToCenter(2 * slot, screw_d), t)
            p += Pos(x, y + screw_d / 2 + 1.2, t) * Box(0.6, 1.6, 0.6, align=AC)   # slot center tick
    p += label("6", -2.2, H / 2 - 2.5, t, size=5.0)
    p += label("|", -0.4, strap[0] + 1.0, t, size=4.0)                        # seam line
    return p


def build(gap: float = 6.0):
    piece, pan = latch_pieces()
    rings = usbc_rings()
    gauge = leg_gauge()
    corner = mount_corner()
    seam = seam_template()

    items = []
    # Row 1 (y 0..): frame, latch piece, seam template, mount corner over the Ethernet frame.
    items.append(_flat(pan, 0, 0))
    items.append(_flat(piece, 70 + gap, 0))
    items.append(_flat(seam, 70 + 40 + 2 * gap, 0))
    xr = 70 + 40 + 50 + 3 * gap
    items.append(_flat(corner, xr, 0))
    # Row 2.
    y2 = 78.0 + gap
    x = 0.0
    for r in rings:
        items.append(_flat(r, x, y2))
        x = round(x + r.bounding_box().size.X + gap, 1)
    items.append(_flat(gauge, x, y2))
    from build123d import Mesher
    for it in items:
        assert len(it.solids()) == 1, "a piece is more than one body"
        Mesher().add_shape(it.solids()[0], linear_deflection=0.01, angular_deflection=0.1)  # meshes cleanly
    plate = Compound(children=items)
    bb = plate.bounding_box()
    DERIVED.clear()
    DERIVED.update(plate=[round(bb.size.X, 1), round(bb.size.Y, 1)], pieces=len(items))
    assert bb.size.X <= 245 and bb.size.Y <= 205, "plate too big for the bed"
    return plate


if __name__ == "__main__":
    build()
    print(DERIVED)
