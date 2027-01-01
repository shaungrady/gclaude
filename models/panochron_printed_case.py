"""Printed trial enclosure for the Panochron (three 64x32 P2.5 panels in a row), made to settle
depth and ports before the bent aluminum shell. No bezel.

What goes where
- clip (10): a C clamp around the panel's top or bottom edge. Its lip holds the acrylic's
  overhang, its foot sits on the panel's rim band over a free M3 insert. Slides on from the
  edge; printed `press` too tight, so it springs the acrylic against the LEDs. Print it for the
  measured sheet (acrylic_t); the first print has one each for 2.7, 3.0 and 3.3, and two gauge
  ribs: one in panel 1's top middle hole, one in panel 2's bottom middle hole, so a strip laid
  between them crosses over the Bonnet's plug and its depth can be read at both ends.
- rib (6): sits on the clip's foot at each panel's two middle inserts, same screw, and runs
  back to the back plate. Nuts press into slots for the plates.
- cap (2): the two end walls; each carries two rib-like arms to the bar's outer inserts.
- runner (2): desk feet under the caps, held by the bottom plate's screws.
- plates: top, bottom and back, three pieces each, flat, screwed on one by one.
The seam bracket and the Pi mount stay as printed: nothing here uses their inserts. The
temporary desk feet come off (the caps take their inserts).

Frame: X along the bar from the back left end of panel 1 (seen from behind), y up from the
bar's middle, z 0 at the insert tops, + toward the back. LED face z -14.6.

Acrylic: the aluminum shell's own sheet, 494 x 96.5, so one purchase serves both. It reaches
8.4 past the LEDs top and bottom; the lips cover its outer 3 mm, 5.4 from the LEDs.

Hardware: 10 M3 x 14 pan heads + 7 mm washers into the panels (6.0 of thread in the 7.67
inserts; a 14 through the clip or the rib alone bottoms out on the LED board); M3 x 10 pan heads + washers and M3 nuts for the plates (18) and runners (4, which
replace 2 of the plate screws).

Print orientation: clip, rib on their sides (the profile on the bed), cap outer face down,
runner desk face up, plates outside face down. No supports. PETG, 4 perimeters, 40%.
Ends and plates: elefant_foot_compensation=0 (their bed chamfers and 45 degree edges already step
in; with it, layer 2's outer line hangs in the air). Plates: fill_density=100%,
fill_pattern=rectilinear, brim_width=5; the back plates one to a bed.

Order the sheet 494 +0/-1 (it grows about 0.9 in length when the case is warm) and black its
edges. Lift the bar by its ends, not by the plates.
"""
from __future__ import annotations

import sys
from inspect import signature
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Axis, Box, Compound, Cylinder, Mode, Plane, Polygon, Pos, Rot,  # noqa: E402
                       SlotCenterToCenter, Text, chamfer, extrude, fillet)
import ticker_common as T  # noqa: E402

DERIVED: dict = {}
MIN3 = (Align.MIN, Align.MIN, Align.MIN)
CC = (Align.CENTER, Align.CENTER, Align.CENTER)

# Panels, from the owner's readings [M] (see ticker_common and the shell's spec).
PITCH = 159.04                       # panel to panel; 160 if the faces really are 160 long
BACK_L = 158.2                       # back frame length
ROW = T.ROW_SPAN / 2                 # insert rows at y +-32.43
END_IN = 16.76                       # end insert from the back's end
MID_TOP, MID_BOT = T.MID_TOP_X, T.MID_BOT_X      # 91.49, 66.69
FACE_H2 = 79.66 / 2                  # LED face half height
CENTER_X = (2 * PITCH + BACK_L) / 2
FACE_Z = -T.PANEL_T

# The sheet.
ACR_L, ACR_H, ACR_T = 494.0, 96.5, 3.0

W = 11.0                             # clip and rib width along the bar
PL = 2.4                             # plates and walls
STIFF = 0.8                          # top and bottom plates: this much thicker inside, between the ribs
Y_IN = ACR_H / 2 + 0.5               # inner face of clip walls and plates: 48.75
Y_OUT = Y_IN + PL                    # 51.15
ARM_IN = FACE_H2 + 0.67              # clip arm's inner face: 40.5, room for the arm to bend in
ARM_T = 2.25
FOOT_T = 2.5                         # clip's foot
RIB_FOOT = 5.0
LEG_IN = 37.0                        # rib leg's inner face: room for a washer and a driver
RIB_FWD = ARM_IN + ARM_T + 0.2       # rib's front part, outside the clip's arm
RIB_FRONT = -10.3
PLATE_FRONT = -14.3
HOLE_Y = 42.8                        # back plate screws
NUT_T, NUT_AF, NUT_WALL = 2.7, 5.7, 2.4
NUT_MOUTH = 5.4                      # the slot's mouth: the nut is pushed past it, so it stays put
DEPTH = 43.5                         # inside depth behind the insert tops: the shell's own
TOP_NUT_Z = 15.0                     # plate screw on a rib
REAR_NUT = 17.0                      # a second plate screw on each rib, this far from its end, if deeper than 50
CAP_NUT_Z = 30.0                     # plate and runner screw on a cap
CAP_FRONT_NUT_Z = -4.0               # the runner's second screw (bottom only)
WALL_X = CENTER_X - ACR_L / 2 - 0.5  # inner face of the left end wall
CAP_L = END_IN - WALL_X + W / 2      # arm length from the wall's inner face


def rib_nuts(depth):
    """z of the screws that hold a top or bottom plate to its rib."""
    return (TOP_NUT_Z, depth - REAR_NUT) if depth > 50 else (TOP_NUT_Z,)


def ext(pts, x0, x1):
    """(y, z) polygon extruded from x0 to x1."""
    return Pos(x0, 0, 0) * extrude(Plane.YZ * Polygon(*pts, align=None), amount=x1 - x0)


def rect(y0, y1, z0, z1, x0, x1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN3)


def zhole(x, y, z0, z1, d, dx=0.0, dy=0.0):
    """Hole along z, lengthened by dx or dy."""
    sk = SlotCenterToCenter(max(dx, dy), d, rotation=90 if dy else 0) if (dx or dy) else None
    if sk is None:
        return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0, align=CC)
    return Pos(x, y, z0) * extrude(Plane.XY * sk, amount=z1 - z0)


def yhole(x, z, y0, y1, d, dx=0.0):
    c = Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0, align=CC)
    if dx:
        c += Pos(x - dx / 2, 0, 0) * Pos(-x, 0, 0) * c + Pos(dx / 2, 0, 0) * c
        c += rect(y0, y1, z - d / 2, z + d / 2, x - dx / 2, x + dx / 2)
    return c


def nut_y(x, z, x_open, tip=7.9):
    """Nut slot and bore for a screw from the outside (+y) into the face at Y_IN. The slot opens at x_open."""
    lo, hi = Y_IN - NUT_WALL - NUT_T, Y_IN - NUT_WALL
    s = rect(lo, hi, z - NUT_AF / 2, z + NUT_AF / 2, x - 3.35, x + 3.4)
    s += rect(lo, hi, z - NUT_MOUTH / 2, z + NUT_MOUTH / 2, x + 3.3, x_open + 0.01)
    return s + yhole(x, z, Y_IN - tip, Y_IN + 0.1, 3.4)


def nut_z(x, y, zend, x_open, tip=7.9):
    lo, hi = zend - NUT_WALL - NUT_T, zend - NUT_WALL
    s = rect(y - NUT_AF / 2, y + NUT_AF / 2, lo, hi, x - 3.35, x + 3.4)
    s += rect(y - NUT_MOUTH / 2, y + NUT_MOUTH / 2, lo, hi, x + 3.3, x_open + 0.01)
    return s + zhole(x, y, zend - tip, zend + 0.1, 3.4)


# --- parts, each in place for a top position with its insert at x = 0 -----------------------

def clip(acrylic_t: float = ACR_T, press: float = 0.2, lip: float = 3.5, lip_t: float = 2.0,
         width: float = W, dots: int = 0):
    """lip 3.5 from the wall: 3.0 over the sheet. press: how much the jaw is printed too tight
    (0.2: about 8 N a clip; good for sheets from 0.1 under to 0.2 over acrylic_t). dots: marks on the foot."""
    zl = FACE_Z - acrylic_t + press            # lip's inner face, unsprung
    zb = FACE_Z + 0.8                               # the jaw's back stop, 0.8 behind the sheet
    zs = -11.5
    pts = [(28.5, 0.7), (29.2, 0.0), (ARM_IN, 0.0), (ARM_IN, zb), (Y_IN, zb), (Y_IN, zl),
           (Y_IN - lip + 0.6, zl), (Y_IN - lip, zl - 0.6), (Y_IN - lip, zl - lip_t + 0.5), (Y_IN - lip + 0.5, zl - lip_t),
           (Y_OUT - 0.8, zl - lip_t), (Y_OUT, zl - lip_t + 0.8), (Y_OUT, zs),
           (ARM_IN + ARM_T, zs), (ARM_IN + ARM_T, FOOT_T), (28.5, FOOT_T)]
    p = ext(pts, -width / 2, width / 2)
    def at(y, z):
        return [e for e in p.edges().filter_by(Axis.X) if abs(e.center().Y - y) < 0.01 and abs(e.center().Z - z) < 0.01]
    # Relief radius where the arm turns into the jaw (the most bent corner).
    p = fillet(at(ARM_IN + ARM_T, zs), 1.0) if at(ARM_IN + ARM_T, zs) else p
    p -= zhole(0, ROW, -0.1, FOOT_T + 0.1, 3.4, dy=1.0)
    for i in range(dots):
        p -= Pos(width / 2, 31.0 + 2.6 * i, FOOT_T / 2) * Rot(0, 90, 0) * Cylinder(0.65, 1.6, align=CC)
    return p


def _rib_profile(depth):
    return [(28.5, FOOT_T), (RIB_FWD, FOOT_T), (RIB_FWD, RIB_FRONT), (Y_IN - 0.6, RIB_FRONT), (Y_IN, RIB_FRONT + 0.6),
            (Y_IN, depth), (LEG_IN, depth), (LEG_IN, FOOT_T + RIB_FOOT), (28.5, FOOT_T + RIB_FOOT)]


def rib(depth: float = DEPTH, label: str | None = None, marks=(), width: float = W):
    """marks: depths to engrave as lines with numbers (the gauge rib)."""
    p = ext(_rib_profile(depth), -width / 2, width / 2)
    hi = width / 2
    p -= zhole(0, ROW, FOOT_T - 0.1, FOOT_T + RIB_FOOT + 0.1, 3.4, dy=1.0)
    for z in rib_nuts(depth) if not marks else (TOP_NUT_Z,):
        p -= nut_y(0, z, hi)
    p -= nut_z(0, HOLE_Y, depth, hi)
    if depth >= 40 and not marks:                 # zip-tie window
        p -= rect(40.2, 45.4, 22.5, 29.5, -width, width)
    for m in marks:
        p -= rect(LEG_IN + 0.01 - 0.1, LEG_IN + 4.2, m - 0.3, m + 0.3, hi - 0.6, hi + 0.1)
        p -= Pos(hi - 0.6, LEG_IN + 7.9, m) * extrude(
            Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Text(f"{m:.0f}", 4.8, font_style=_BOLD), amount=0.7)
    if label:
        p -= Pos(hi - 0.5, 42.8, depth - 11.0) * extrude(
            Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Text(label, 3.6, font_style=_BOLD), amount=0.7)
    return p


from build123d import FontStyle as _FS  # noqa: E402
_BOLD = _FS.BOLD


def cap(depth: float = DEPTH, acrylic_t: float = ACR_T):
    """Left end wall, in place (its outer face at WALL_X - PL). Same part turned 180 degrees about z at the other end."""
    x0, x1 = WALL_X, WALL_X + CAP_L
    wall = rect(-Y_OUT, Y_OUT, FACE_Z - acrylic_t, depth + PL, x0 - PL, x0)
    wall = chamfer(wall.edges().group_by(Axis.X)[0], 0.5)
    p = wall
    for s in (1, -1):
        a = rect(RIB_FWD, Y_IN, RIB_FRONT, depth, x0 - 0.01, x1)                     # outer strip
        a -= rect(RIB_FWD - 1, 45.2, FOOT_T + RIB_FOOT, depth + 1, x0, x1 + 1)        # thinner behind the foot
        # Foot and nut columns grow out of the strip at 45 degrees as the print rises: no
        # supports, and no solid columns down to the wall.
        def grow(y_lo, za, zb, full):                 # at full size from x = full on
            pts = [(full - (Y_IN - y_lo), Y_IN), (x1, Y_IN), (x1, y_lo), (full, y_lo)]
            return Pos(0, 0, za) * extrude(Plane.XY * Polygon(*pts, align=None), amount=zb - za, dir=(0, 0, 1))
        a += grow(28.5, FOOT_T, FOOT_T + RIB_FOOT, END_IN - 4.5)                     # foot
        a += grow(40.0, CAP_NUT_Z - 4.6, CAP_NUT_Z + 4.6, END_IN - 5.0)              # nut columns
        a += grow(38.4, min(depth - 8.6, CAP_NUT_Z + 4.5), depth, END_IN - 5.0)
        a -= zhole(END_IN, ROW, FOOT_T - 0.1, FOOT_T + RIB_FOOT + 0.1, 3.4, dx=3.0)
        a -= nut_y(END_IN, CAP_NUT_Z, x1)
        a -= nut_y(END_IN, CAP_FRONT_NUT_Z, x1, tip=5.3)
        a -= nut_z(END_IN, HOLE_Y, depth, x1)
        p += a if s > 0 else a.mirror(Plane.XZ)
    return p


def runner(depth: float = DEPTH, acrylic_t: float = ACR_T, h: float = 6.0, floor: float = 2.0,
           toe: float = 20.0):
    """Desk foot under the left cap, in place (bottom). toe: how far it reaches in front of the sheet,
    so a push on the back doesn't tip the bar."""
    z0, z1 = FACE_Z - acrylic_t - toe, depth + PL
    p = rect(-Y_OUT - h, -Y_OUT, z0, z1, END_IN - W / 2, END_IN + W / 2)
    p = fillet(p.edges().filter_by(Axis.Y), 3.0)
    p = chamfer(p.faces().sort_by(Axis.Y)[0].edges(), 0.6)
    # A shallow channel keeps it clear of the end clip; 9 long, so it prints as a short bridge.
    p -= rect(-Y_OUT - 0.8, -Y_OUT + 0.1, FACE_Z - acrylic_t - 2.4, -11.0, END_IN - W, END_IN + W)
    for z in (CAP_NUT_Z, CAP_FRONT_NUT_Z):
        p -= yhole(END_IN, z, -Y_OUT - h - 0.1, -Y_OUT - floor, 7.8)
        p -= yhole(END_IN, z, -Y_OUT - h - 0.1, -Y_OUT + 0.1, 3.6)
    return p


def _x_ribs(row):
    return [(MID_TOP if row > 0 else MID_BOT) + k * PITCH for k in range(3)]


SEAMS = (PITCH - (PITCH - BACK_L) / 2, 2 * PITCH - (PITCH - BACK_L) / 2)
GAP = 0.3


def side_plate(piece: str, row: int, depth: float = DEPTH, vents: bool = None):
    """Top (row 1) or bottom (row -1) plate in place. piece 'A' panel 1, 'B' panel 2, 'C' panel 3."""
    vents = (row < 0) if vents is None else vents
    k = "ABC".index(piece)
    s1, s2 = SEAMS
    g = GAP * 1.414 / 2
    # Ends (x at the outer face, x at the inner face): B overlaps A and C from outside at 45 degrees.
    left = {"A": (WALL_X + 0.3,) * 2, "B": (s1 - PL / 2 + g, s1 + PL / 2 + g), "C": (s2 + PL / 2 + g, s2 - PL / 2 + g)}[piece]
    right = {"A": (s1 - PL / 2 - g, s1 + PL / 2 - g), "B": (s2 + PL / 2 - g, s2 - PL / 2 - g),
             "C": (2 * CENTER_X - WALL_X - 0.3,) * 2}[piece]
    pts = [(left[1], Y_IN), (right[1], Y_IN), (right[0], Y_OUT), (left[0], Y_OUT)]
    p = Pos(0, 0, PLATE_FRONT) * extrude(Plane.XY * Polygon(*pts, align=None), amount=depth - 0.2 - PLATE_FRONT)
    xr = _x_ribs(row)[k]
    clips = [xr] + ([END_IN] if piece == "A" else [2 * PITCH + BACK_L - END_IN] if piece == "C" else [])
    # Thicker inside, all but where the ribs and caps sit; the seams' 45 degrees run on through it.
    sl, sr = (STIFF if left[0] != left[1] else 0) * (1 if left[1] > left[0] else -1), (STIFF if right[0] != right[1] else 0) * (1 if right[1] > right[0] else -1)
    pad = Pos(0, 0, PLATE_FRONT + 0.5) * extrude(Plane.XY * Polygon(
        (left[1] + sl, Y_IN - STIFF), (right[1] + sr, Y_IN - STIFF), (right[1], Y_IN + 0.01), (left[1], Y_IN + 0.01), align=None),
        amount=depth - 0.7 - PLATE_FRONT)
    for x in clips:
        e = W / 2 + 0.8
        lo, hi = (WALL_X - 1, x + e) if piece == "A" and x == END_IN else (x - e, 2 * CENTER_X - WALL_X + 1) if len(clips) > 1 and x == clips[1] else (x - e, x + e)
        pad -= rect(Y_IN - STIFF - 1, Y_IN, -50, depth + 50, lo, hi)
    p += pad
    for x in clips:
        p -= rect(Y_IN - 1, Y_OUT + 1, PLATE_FRONT - 1, -11.2, x - W / 2 - 0.8, x + W / 2 + 0.8)
    for z in rib_nuts(depth):
        p -= yhole(xr, z, Y_IN - 1, Y_OUT + 1, 3.8)
    if len(clips) > 1:
        p -= yhole(clips[1], CAP_NUT_Z, Y_IN - 1, Y_OUT + 1, 3.8, dx=2.0)
        if row < 0:
            p -= yhole(clips[1], CAP_FRONT_NUT_Z, Y_IN - 1, Y_OUT + 1, 3.8, dx=2.0)
    if vents:
        x = min(left) + 9
        while x < max(right) - 8:
            if all(abs(x - c) > W / 2 + 4.5 for c in clips) and not (piece == "A" and x < END_IN) and not (piece == "C" and x > clips[1]):
                p -= extrude(Plane.XZ * Pos(x, 20.0) * SlotCenterToCenter(24.0, 4.0, rotation=90), amount=200, both=True)
            x += 8.5
    return p if row > 0 else p.mirror(Plane.XZ)


# Jacks on the back's middle piece: starting positions, from the shell's spec less 1.86 (its X
# frame; the USB-C moved off panel 2's power plug), sizes [P]/[E] until the owner measures the jacks.
JACKS = dict(usbc=(217.0, -20.0, 22.2), eth=(257.1, -8.0, 20.5, 25.0, 3.1), xt60=(246.0, 26.0, 16.2, 10.2, 28.0, 2.8))


def back_plate(piece: str, depth: float = DEPTH, ports: bool = True, vents: bool = True):
    k = "ABC".index(piece)
    s1, s2 = SEAMS
    g = GAP * 1.414 / 2
    left = {"A": (WALL_X + 0.3,) * 2, "B": (s1 - PL / 2 + g, s1 + PL / 2 + g), "C": (s2 + PL / 2 + g, s2 - PL / 2 + g)}[piece]
    right = {"A": (s1 - PL / 2 - g, s1 + PL / 2 - g), "B": (s2 + PL / 2 - g, s2 - PL / 2 - g),
             "C": (2 * CENTER_X - WALL_X - 0.3,) * 2}[piece]
    z0, z1 = depth, depth + PL
    pts = [(left[1], z0), (right[1], z0), (right[0], z1), (left[0], z1)]
    p = Pos(0, Y_OUT, 0) * extrude(Plane.XZ * Polygon(*pts, align=None), amount=2 * Y_OUT)
    holes = [(_x_ribs(1)[k], HOLE_Y), (_x_ribs(-1)[k], -HOLE_Y)]
    ends = {"A": END_IN, "C": 2 * PITCH + BACK_L - END_IN}
    if piece == "B" and ports:                       # 4 thick where the jacks pull
        p += rect(-36.7, 36.5, z0 - 1.6, z0 + 0.01, 199.5, 284.0)
    # Ledges by the seams: the free ends of the top and bottom plates rest on them.
    spans = {"A": [(112, 156)], "B": [(s1 + 4, 200), (272, s2 - 4)], "C": [(s2 + 4, s2 + 48)]}[piece]
    for xa, xb in spans:
        for s in (1, -1):
            ya, yb = sorted((s * (Y_IN - STIFF - 0.2 - 2.4), s * (Y_IN - STIFF - 0.2)))
            p += rect(ya, yb, z0 - 6.0, z0 + 0.01, xa, xb)
    for x, y in holes:
        p -= zhole(x, y, z0 - 1, z1 + 1, 3.8)
    if piece in ends:
        for y in (HOLE_Y, -HOLE_Y):
            p -= zhole(ends[piece], y, z0 - 1, z1 + 1, 3.8, dx=2.0)
    if piece == "B" and ports:
        u, e, q = JACKS["usbc"], JACKS["eth"], JACKS["xt60"]
        p -= zhole(u[0], u[1], z0 - 3, z1 + 1, u[2])
        p -= rect(e[1] - e[2] / 2, e[1] + e[2] / 2, z0 - 3, z1 + 1, e[0] - e[2] / 2, e[0] + e[2] / 2)
        p -= rect(q[1] - q[3] / 2, q[1] + q[3] / 2, z0 - 3, z1 + 1, q[0] - q[2] / 2, q[0] + q[2] / 2)
        for dx in (-1, 1):
            p -= zhole(e[0] + dx * e[3] / 2, e[1], z0 - 3, z1 + 1, e[4])
            p -= zhole(q[0] + dx * q[4] / 2, q[1], z0 - 3, z1 + 1, q[5])
    if vents:
        x = min(left) + 10
        while x < max(right) - 8:
            ok = all(abs(x - hx) > 11 or hy < 0 for hx, hy in holes)
            if piece in ends:
                ok = ok and abs(x - ends[piece]) > 12 and (x > ends[piece] if piece == "A" else x < ends[piece])
            if piece == "B" and ports:
                ok = ok and not 199 < x < 289
            if ok:
                p -= Pos(x, 25.0, z0 - 1) * extrude(Plane.XY * SlotCenterToCenter(20.0, 4.0, rotation=90), amount=PL + 2)
            x += 8.5
    return p


def assembled(depth: float = DEPTH, acrylic_t: float = ACR_T, ports: bool = True) -> dict:
    """Everything in place: {name: shape}."""
    flip = lambda s: Rot(0, 0, 180) * s                                                     # noqa: E731
    other = lambda s: Pos(2 * CENTER_X, 0, 0) * Rot(0, 0, 180) * s                          # noqa: E731
    d = {}
    c, r = clip(acrylic_t), rib(depth)
    xs = [(x, 1) for x in _x_ribs(1)] + [(x, -1) for x in _x_ribs(-1)]
    ends = [(x, s) for x in (END_IN, 2 * PITCH + BACK_L - END_IN) for s in (1, -1)]
    for i, (x, s) in enumerate(xs + ends):
        d[f"clip{i}"] = Pos(x, 0, 0) * (c if s > 0 else flip(c))
    for i, (x, s) in enumerate(xs):
        d[f"rib{i}"] = Pos(x, 0, 0) * (r if s > 0 else flip(r))
    k = cap(depth, acrylic_t)
    d["cap0"], d["cap1"] = k, other(k)
    u = runner(depth, acrylic_t)
    d["runner0"] = u
    d["runner1"] = Pos(2 * PITCH + BACK_L - 2 * END_IN, 0, 0) * u
    for p in "ABC":
        d["top" + p] = side_plate(p, 1, depth)
        d["bottom" + p] = side_plate(p, -1, depth)
        d["back" + p] = back_plate(p, depth, ports)
    return d


def acrylic(acrylic_t: float = ACR_T):
    return rect(-ACR_H / 2, ACR_H / 2, FACE_Z - acrylic_t, FACE_Z, CENTER_X - ACR_L / 2, CENTER_X + ACR_L / 2)


# --- print layouts ---------------------------------------------------------------------------

def _bed(s):
    bb = s.bounding_box()
    return Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * s


def _side(s):                 # profile on the bed, +x up
    return _bed(Rot(0, -90, 0) * s)


PARTS = dict(clip=clip, rib=rib, gauge=rib, cap=cap, runner=runner, top=side_plate, bottom=side_plate, back=back_plate)


def printable(name: str, **kw):
    """Options a part doesn't have are left out, so depth and acrylic_t can go to any set."""
    f = next(v for k, v in PARTS.items() if name.startswith(k))
    drop = {"gauge": ("depth", "marks")}.get(name, ()) + (("acrylic_t", "dots") if name in ("clip1", "clip2", "clip3") else ())
    unknown = set(kw) - {"depth", "acrylic_t"} - set(signature(f).parameters)
    if unknown:
        raise TypeError(f"{name} has no option {sorted(unknown)}")
    kw = {k: v for k, v in kw.items() if k in signature(f).parameters and k not in drop}
    if name == "clip":
        return _side(clip(**kw))
    if name in ("clip1", "clip2", "clip3"):                  # one, two, three dots: 2.7, 3.0, 3.3 sheets
        n = int(name[-1])
        return _side(clip(acrylic_t=2.4 + 0.3 * n, dots=n, **kw))
    if name == "rib":
        return _side(rib(**kw))
    if name == "gauge":
        return _side(rib(depth=75.0, marks=(35, 40, 45, 50, 55, 60, 65), **kw))
    if name == "cap":
        return _side(cap(**kw))
    if name == "runner":
        return _bed(Rot(-90, 0, 0) * runner(**kw))           # desk face up
    if name.startswith("top"):
        return _bed(Rot(-90, 0, 0) * side_plate(name[-1], 1, **kw))
    if name.startswith("bottom"):
        return _bed(Rot(90, 0, 0) * side_plate(name[-1], -1, **kw))
    if name.startswith("back"):
        return _bed(Rot(180, 0, 0) * back_plate(name[-1], **kw))
    raise ValueError(name)


SETS = {
    "first": [("clip1", 1), ("clip2", 1), ("clip3", 1), ("gauge", 2)],
    "clips": [("clip", 10)],
    "ribs": [("rib", 6)],
    "ends": [("cap", 2), ("runner", 2)],
}


def build(part: str = "first", gap: float = 6.0, bed: tuple = (240.0, 200.0), **kw):
    """part: one of SETS or a single part's name."""
    items = []
    for name, n in SETS.get(part, [(part, 1)]):
        items += [printable(name, **kw)] * n
    out, x, y, rowh = [], 0.0, 0.0, 0.0
    for s in items:
        b = s.bounding_box().size
        if x > 0 and x + b.X > bed[0]:
            x, y, rowh = 0.0, y + rowh + gap, 0.0
        out.append(Pos(x, y, 0) * s)
        x, rowh = x + b.X + gap, max(rowh, b.Y)
    c = out[0] if len(out) == 1 else Compound(children=out)
    b = c.bounding_box()                     # centered on the MK3's bed, so the 3MF opens ready to slice
    return Pos(125 - b.center().X, 105 - b.center().Y, 0) * c
