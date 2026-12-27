"""All-in-one test plate for the Panochron's printed parts (Dec 26, after the second review).

One plate of small numbered pieces, each settling something a caliper can't, at the
real parts' settings (PETG, 4 perimeters, 40%). It includes the port hatch's latch
test (pieces 1 and 2), so it replaces panochron_hatch_latch_test.py. The seam bracket
is not here: print the real one (ticker_seam_bracket), which checks both seams' holes.

1  Hatch latch: the real hatch's left end to case X 245 (panochron_port_hatch as of the
   Dec 26 review), with the USB-C hole and nut notch beside the bottom hook, one hook
   pair (6 wide, 3 out, 2.0 gap), the spring tab freed to its root at X 213 with its
   grip grooves, and a rib closing the cut. The top hook ("L") is the hatch's land
   shape (flat 1.2 bearing face, then 45 degrees up to the tip); the bottom one ("W") is
   the wedge option, bearing on the pan's edge. Both print without a hanging ledge.
2  Trial frame for 1: the pan's opening left end (X 197, Y +-26), one hook notch pair
   (X 208..216, to |Y| 29), and the closed stop (opening to X 246, 1.0 past the
   piece's end), 1.8 thick (the coated 1.6 sheet is about 1.7 to 1.86; the print is
   far less stiff than the aluminum).
3  Solder-leg gauge: 11 fingers 1.4 to 3.4 thick in 0.2 steps, labeled in tenths.
4  Pi mount corner: a 3 mm band with an M3 slot and the fin beside it, and three tapped
   M2.5 posts (pilots 2.3 / 2.5 / 2.7, labeled, 0.4 lead-ins) at the mount's post height
   (11.2); and a 1.4 shim with 2.9 holes standing in for the Pi's board. The posts take
   the M2.5 x 8 screws and the brass M-F standoffs' studs alike.
jack_strip(), the XT60 and Ethernet cutouts in the real 3.6 panel, is off this plate:
the Ethernet jack hasn't arrived and the XT60's sizes are estimates. Print it, with its
ribs, once they're measured. usbc_rings(), jack_frame() and seam_template() are earlier
pieces, kept but unused (the USB-C jack takes 21.5 to 27 mm holes; the real seam
bracket tests more than the template).

Print orientation: as modeled, everything flat on the bed; piece 1 outer face down.
Labels are raised 0.6 on top faces that don't bear on anything.

Slice as the hatch says (its docstring): the latch piece's two hooks are the plate's only
unsupported overhang, flat 3 mm ledges over the 2.0 gap; extra_perimeters_on_overhangs=1
prints them as anchored loops. Everything else down-facing is a bridge anchored at both
ends: the grip grooves (0.8).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Box, Compound, Cone, Cylinder, FontStyle, Pos, RectangleRounded,  # noqa: E402
                       SlotCenterToCenter, Text, extrude)
import panochron_port_hatch as HATCH  # noqa: E402
import ticker_common as T  # noqa: E402

A = (Align.MIN, Align.MIN, Align.MIN)
AC = (Align.CENTER, Align.CENTER, Align.MIN)
DERIVED: dict = {}


def label(s: str, x: float, y: float, z: float, size: float = 6.0, h: float = 0.6, rot: float = 0.0):
    return Pos(x, y, z) * extrude(Text(s, font_size=size, font_style=FontStyle.BOLD,
                                       align=(Align.MIN, Align.MIN), rotation=rot), h)


def _flat(part, x0, y0):
    """Move a part so its bounding box starts at (x0, y0, 0)."""
    bb = part.bounding_box()
    return Pos(x0 - bb.min.X, y0 - bb.min.Y, -bb.min.Z) * part


def latch_pieces(cut_X=245.0, frame_t=1.8, frame=(180.0, 255.0, 40.0), opening=(197.0, 246.0, 26.0),
                 notch=((208.0, 216.0),), notch_reach=29.0):
    x = lambda X: HATCH.X0 - X  # noqa: E731
    full = HATCH.build(jacks=True, hook_style=("wedge", "land"))   # one of each, marked W and L
    piece = full & HATCH._box(191.0, cut_X, -32, 32, 0, 20)
    bh = 25.5
    top = 2.0 + 1.6
    piece += HATCH._box(242.2, cut_X, -bh, bh, top, top + 6.0)
    piece += label("1", x(227.0), 11.0, top)
    piece += label("L", x(238.0), 16.0, top, size=5.0)     # the hatch's hook (top edge)
    piece += label("W", x(238.0), -22.0, top, size=5.0)    # the wedge option (bottom edge)
    fX0, fX1, fh = frame
    pan = Pos(x((fX0 + fX1) / 2), 0, 0) * extrude(RectangleRounded(fX1 - fX0, 2 * fh, 3.0), frame_t)
    o0, o1, oh = opening
    pan -= Pos(x((o0 + o1) / 2), 0, 0) * extrude(RectangleRounded(o1 - o0, 2 * oh, 2.0), frame_t)
    for nX0, nX1 in notch:
        for s in (-1, 1):
            y0, y1 = sorted((s * (oh - 0.5), s * notch_reach))
            pan -= HATCH._box(nX0, nX1, y0, y1, 0, frame_t)
    pan += label("2", x(253.0), -3.0, frame_t, size=6.0)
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


def leg_gauge(t0=1.4, t1=3.4, step=0.2, w=5.0, pitch=7.0, finger=14.0, root=(10.0, 3.0)):
    n = int(round((t1 - t0) / step)) + 1
    lead = 8.0                       # a plain end for the piece number
    g = Pos(-lead, 0, 0) * Box(n * pitch + lead, root[0], root[1], align=A)
    for i in range(n):
        th = t0 + i * step
        g += Pos(i * pitch + (pitch - w) / 2, root[0], 0) * Box(w, finger, th, align=A)
        g += label(f"{int(round(th * 10))}", i * pitch + 5.6, 1.0, root[1], size=5.5, rot=90)
    g += label("3", -lead + 1.2, 2.5, root[1], size=6.0)
    return g


def mount_corner(plate_t=3.0, pi_floor=11.2, post_d=6.0, pilots=(2.3, 2.5, 2.7), lead_in=0.4,
                 screw_d=3.6, slot=1.5, fin=(2.25, 12.0)):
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
        c -= Pos(px, py, pi_floor - lead_in) * Cone(d / 2, d / 2 + lead_in, lead_in, align=AC)
    for px, d in zip(posts_x, pilots):
        c += label(f"{int(round(d * 10))}", px - 3.8, 9.2, plate_t, size=5.5)
    c += label("4", 39.0, 2.5, plate_t, size=6.0)
    return c


def jack_strip(X0_=250.0, X1=326.0, Y0=-22.0, Y1=5.0):
    """The hatch's XT60 and Ethernet cutouts in its real 3.6 panel (no ribs), cut from the model."""
    plate = HATCH.build(jacks=True, fastening="none")
    strip = plate & HATCH._box(X0_, X1, Y0, Y1, 0, 2.0 + 1.6)
    strip += label("5", HATCH.X0 - 291.5, Y0 + 1.2, 3.6, size=6.0)
    return strip


def pcb_shim(t=1.4, holes=(5.5, 14.0, 22.5), hole_d=2.9, w=34.0, h=10.0):
    """The Pi's 1.4 board, for the pilots' screw test (holes on the posts' 8.5 pitch)."""
    p = Box(w, h, t, align=A)
    for hx in holes:
        p -= Pos(hx, h / 2, 0) * Cylinder(hole_d / 2, t, align=AC)
    p += label("4", 27.0, 2.2, t, size=6.0)
    return p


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
    gauge = leg_gauge()
    corner = mount_corner()
    shim = pcb_shim()

    items = []
    x = 0.0
    for p in (pan, piece, corner):
        items.append(_flat(p, x, 0))
        x = round(x + p.bounding_box().size.X + gap, 1)
    xc = items[-1].bounding_box().min.X
    items.append(_flat(shim, round(xc, 1), round(items[-1].bounding_box().max.Y + gap, 1)))
    y2 = round(pan.bounding_box().size.Y + gap, 1)
    items.append(_flat(gauge, 0, y2))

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
