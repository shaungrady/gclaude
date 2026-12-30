"""Port frame and lip door for the Panochron's back pan (Dec 27; replaces panochron_port_hatch).

Three PETG parts close the pan's plain 84 x 52 opening (r 2 corners, no notches, case X 197..281)
and carry the USB-C and Ethernet jacks, so the pan comes off without unplugging, as the hatch did.
Dec 30: the XT60 bolts to the aluminum pan instead (its unplugging force is too much for a printed
door), so the opening shrank from 133 wide; the snap, hooks, tongues and tab are unchanged, and
every X size below follows from OPEN (sizes in brackets are for the 84 opening):

Outer frame (part="outer"): a 2.4 border on the pan's outside (X +-SX+6.5 [48], Y +-31) with a sleeve
through the opening, 0.5 clear of the cut edge each side (coat and laser tolerance), r 2.3
corners: long walls 2.0 and end walls 3.0 thick, 8 deep. The border's opening is X +-SX-3.2 [38.3],
Y +-23.5. Each long wall has a groove, only where a door hook travels, whose top is a 45 degree
slope 0.3 above the hook's (it takes the hook's pull), and a notch the hook drops through. The
border's face has a slot over each long wall (|Y| 25.6 to 27.5, walls 1.0 deep under a 45 degree
gable to 1.95, so the slicer never bridges it lengthwise) for the door's tongue,
7 longer than it for the slide and hidden under the lip. Each end wall has two
pockets on its outer face with a 45 degree V floor (a pointed roof in print) for the inner
frame's teeth, relieved at the V's point.

Inner frame (part="inner"): a ring 4.6 deep, X +-SX+7.5 [49], Y +-28.6 (inside the spring frame's
window), snapped onto the sleeve from inside. At each end two fingers, 0.8 wide (X) and 4.6
deep, 12 long from a shared root at Y 0, bend in their own plane to snap; each tooth's V keel
sits face to face on its pocket's V, so no load pushes it out. Four leaf springs (3 x 1.4 x 12)
carry bumps that press the metal 0.42 (sheet plus coat T 1.62) to 0.75 (T 1.95) once the teeth
seat (the frame is drawn V_DROP above that). PETG relaxes, so measure the coated pan when it
comes and print this part with --set pan_t=<T> for 0.6 of press. The ring's face is 0.45 off the metal at T 1.95:
the springs' stop, and the hard stop for a pull.

Lip door (part="door"): a 2.0 lip (X +-SX [41.5], Y +-28) lying on the border (its face 4.4 out from the pan) over a
1.6 body in the border's opening, so each jack takes a 3.6 panel as on the hatch. Six hooks
(three pairs, 5 wide, 45 degree wedge noses on 2.4 legs) drop through the notches with the door 7 left of
closed, then it slides right 7 and the hooks run in the grooves; they take every pull, and the
lip on the border takes every push. A tongue under the lip on each side (1.6 x 1.2, |Y| 25.7 to
27.3) runs in the border's slot and ties the two long walls to the door, so a hook's 45 degree
pull can't spread the walls apart (a hard pull on the middle pair could, without them); it also
holds the door's Y play to 0.1 outward per side. A spring tab cut from the lip at the left end (21 long,
1.2 thick) drops a 1.0 tooth into the gap the slide leaves at the border's left edge and only
stops it sliding back. Open: lift the tab with a fingernail, slide left 7, lift off.
Jacks (provisional until measured): USB-C X 226.5 and Ethernet 259 (case X), on Y -8; the
Ethernet's ears (estimated 16 out) 1 mm from the USB-C nut; four vents 5 x 13.7 at case X
243..267. The left hook pair sits at case X 215.5, 0.6 clear of the USB-C nut (29.5 estimated);
the bottom rib is cut away round the USB-C nut.

Build: the outer frame goes face down on the bench, the pan inside up over its sleeve, and the
inner frame presses on from inside until all four fingers click (check each tooth sits in its
V); then the pan goes inside up on the blocks as before. The jacks go on the door at the bench,
their cables are plugged in, and the door passes on end through the frame's opening (76.6 x
47; the door is 55 wide across its lip and about 37 deep with the jacks) to hang below while
the module goes in. Last, face down: drop the door's hooks through the notches, slide right 7
until the tab clicks.

Frame: local x = case X - 263.5, y = case Y, z = case Z - 64.28 (0 at the pan's outer face, out
of the case positive). Print orientation (part="print"): outer frame and door face down, inner
frame back face down; no supports (the border slots' gable roofs need no bridge). Slice with --set perimeters=4 --set fill_density=40% --set
enable_dynamic_fan_speeds=1 --set overhang_fan_speed_0=100 --set overhang_fan_speed_1=80 --set
overhang_fan_speed_2=50 --set extra_perimeters_on_overhangs=1 --set printer_model=MK3.
`python models/panochron_port_frame.py` runs fit_check().
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Box, Compound, Cylinder, Plane, Polygon, Pos, RectangleRounded,  # noqa: E402
                       Rot, extrude)

A = (Align.MIN,) * 3
X0 = 239.0                 # case X of the opening's center (Dec 30: X 197..281; it was 263.5, 133 wide)
Z0 = 64.28                 # case Z of the pan's outer face
DERIVED: dict = {}

# metal
OPEN = (84.0, 52.0, 2.0)   # opening, corner radius (Dec 30: two jacks, the XT60 on the pan; was 133)
PAN_T = 1.79               # sheet plus coat, nominal (1.62 to 1.95 checked)
T_MAX = 1.95
# outer frame
SX, SY = OPEN[0] / 2 - 0.5, 25.5   # sleeve outside: 0.5 clear of the opening
BX, BY, BT = SX + 6.5, 31.0, 2.4
WALL, EW, DEPTH, CORNER = 2.0, 3.0, 8.0, 2.3
EB = SX - 3.2              # border opening, X half (end walls' inner face SX - 3.0)
YW = SY - WALL             # long walls' inner face, 23.5
# inner frame
RX, RY = SX + 7.5, 28.6
FRONT = -(T_MAX + 0.3)
RT = 4.6
BACK = FRONT - RT
FW, FS, F_OUT, F_LEN = 0.8, 2.4, 0.8, 12.0
TW, TOP_FLAT, REACH = 4.0, 0.8, 1.5
TOOTH_YC = F_LEN - TW / 2 + 1.0
V_DROP = 0.15
SPR = dict(x0=SX + 0.8, w=3.0, t=1.4, free=14.4, root=27.0, slot=0.6)
BUMP_TOP = BACK + 5.8      # on a 0.2 layer line
# door
S = 7.0                    # slide
LIP = (SX, 28.0)           # lip half sizes
BODY_T = 1.6
BODY_Y = YW - 0.3
BODY_X = (-EB + S + 0.3, EB - 0.3)
RIB = (2.4, 4.0)           # edge rib width, depth below the body
HOOK_C = (-SX + 18.0, (-SX + 18.0 + SX - 13.5) / 2, SX - 13.5)  # hook centers, closed (left pair 0.6 clear of the USB-C nut)
HOOK_W = 5.0
NOTCH = 6.0
ZT = -1.9                  # hook nose top at its leg
TAB = (-LIP[0], -LIP[0] + 21.0, 7.0, 19.0)    # x free end, x root, y0, y1
TONGUE = (-SX + 10.0, SX - 6.0, 25.7, 27.3, 1.2)  # under the lip, closed: x0, x1, |y| 0, |y| 1, depth
SLOT = (25.6, 27.5, 1.0, 0.2)            # border slot: |y| 0, |y| 1 (0.1 gap inside, 0.2 out), wall depth, x clearance;
                                         # a 45 degree gable above the walls (peak 1.95 deep), so no flat roof
TONGUE_CH = 0.2                          # 45 degree chamfer on the tongue's tip corners, under the gable
JACK_Y = -8.0
USBC = (226.5 - X0, 22.2, 29.5)       # x, hole, nut
ETH = (259.0 - X0, (20.5, 20.5), 25.0, 3.2)   # its ears (est. 16 out) 1 mm from the USB-C nut
VENTS = tuple(243.0 + 8 * i - X0 for i in range(4))   # clear of the USB-C nut and the end rib
VENT = (5.0, 6.6, BODY_Y - RIB[0] - 0.5)
WASHER = 7.0


def box(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=A)


def cyl(x, y, z0, z1, r):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def prism_x(pts_yz, x0, x1):
    p = extrude(Plane.YZ * Polygon(*pts_yz, align=None), amount=x1 - x0)
    return Pos(x0 - p.bounding_box().min.X, 0, 0) * p


def prism_y(pts_xz, y0, y1):
    p = extrude(Plane.XZ * Polygon(*pts_xz, align=None), amount=y1 - y0)
    return Pos(0, y0 - p.bounding_box().min.Y, 0) * p


def pan(t=PAN_T):
    p = box(-SX - 29, SX + 29, -45, 45, -t, 0)
    return p - Pos(0, 0, -3) * extrude(RectangleRounded(*OPEN), 6)


def tooth_profile(yc):
    h = TW / 2
    z1 = FRONT; z2 = FRONT - TOP_FLAT; z3 = z2 - h + 0.4
    return [(yc - h, z1), (yc + h, z1), (yc + h, z2), (yc + 0.4, z3), (yc - 0.4, z3), (yc - h, z2)]


def pocket_profile(yc):
    h = TW / 2 + 0.25
    apex = FRONT - TOP_FLAT - TW / 2 - V_DROP
    r = 0.75
    return [(yc - h, FRONT + 0.7), (yc + h, FRONT + 0.7), (yc + h, apex + h), (yc + r, apex + r),
            (yc + r, apex + r - 0.4), (yc, apex - 0.4), (yc - r, apex + r - 0.4), (yc - r, apex + r), (yc - h, apex + h)]


def groove_profile(s):
    """45 degree top 0.3 above the hook's slope, 45 degree floor (y sign s)."""
    return [(s * (YW - 0.01), ZT + 0.01), (s * (YW + 1.2), ZT - 1.2), (s * (YW + 1.2), ZT - 1.9), (s * (YW - 0.01), ZT - 3.1 - 0.01)]


# ---------------- outer frame ----------------
def outer_frame():
    f = box(-BX, BX, -BY, BY, 0, BT)
    f -= box(-EB, EB, -YW, YW, -1, BT + 1)
    for s in (-1, 1):
        f += box(-SX, SX, s * YW, s * SY, -DEPTH, 0)
        f += box(s * (SX - EW), s * SX, -YW, YW, -DEPTH, 0)
    f -= box(-SX - 1, SX + 1, -SY - 1, SY + 1, -DEPTH - 1, 0) - Pos(0, 0, -DEPTH - 1) * extrude(RectangleRounded(2 * SX, 2 * SY, CORNER), DEPTH + 1)
    for s in (-1, 1):
        for c in HOOK_C:
            hx = c - HOOK_W / 2
            f -= prism_x(groove_profile(s), hx - S - 1.0, hx + HOOK_W + 1.0)
            n0 = hx - S - 0.5
            f -= box(n0, n0 + NOTCH, s * (YW - 0.01), s * (YW + 1.2), ZT - 1.3, BT + 1)
        t0, t1 = TONGUE[:2]
        sy0, sy1, sd, sc = SLOT
        f -= box(t0 - S - sc, t1 + sc, s * sy0, s * sy1, BT - sd, BT + 1)
        h = (sy1 - sy0) / 2
        f -= prism_x([(s * sy0, BT - sd + 0.01), (s * sy1, BT - sd + 0.01), (s * (sy0 + h), BT - sd - h)],
                     t0 - S - sc, t1 + sc)
    for s in (-1, 1):
        for yc in (TOOTH_YC, -TOOTH_YC):
            x0, x1 = (SX - REACH, SX + 0.2) if s > 0 else (-SX - 0.2, -(SX - REACH))
            f -= prism_x(pocket_profile(yc), x0, x1)
        lead = prism_y([(SX - 1.6, -DEPTH - 0.01), (SX + 0.01, -DEPTH - 0.01), (SX + 0.01, -DEPTH + 1.6)], -SY, SY)
        f -= lead if s > 0 else Rot(0, 0, 180) * lead
    return f


# ---------------- inner frame ----------------
def _end(bump_top=BUMP_TOP):
    fx0 = SX + 0.3 + F_OUT
    fx1 = fx0 + FW
    sx1 = fx1 + FS
    cuts = box(fx1, sx1, -(F_LEN + 1.0) - 0.8, -1.0, BACK - 1, FRONT + 1)
    cuts += box(fx1, sx1, 1.0, F_LEN + 1.0 + 0.8, BACK - 1, FRONT + 1)
    fingers = []
    for sy in (1, -1):
        y_end = sy * (F_LEN + 1.0)
        cuts += box(SX, sx1, y_end, y_end + sy * 0.8, BACK - 1, FRONT + 1)
        cuts += box(SX, fx1, sy * 1.0, y_end, BACK - 1, FRONT + 1)
        fin = box(fx0, fx1, sy * 1.0 - sy * 0.01, y_end, BACK, FRONT)
        fin += prism_x(tooth_profile(sy * TOOTH_YC), fx0 - REACH - F_OUT, fx0 + 0.01)
        fingers.append(fin)
    springs = []
    for sy in (-1, 1):
        x0, x1 = SPR["x0"], SPR["x0"] + SPR["w"]
        sl = SPR["slot"]
        yf, yr = sy * SPR["free"], sy * SPR["root"]
        cuts += box(x0 - sl, x1 + sl, yf - sy * sl, yr, BACK - 1, FRONT + 1)
        tongue = box(x0, x1, yf, yr, BACK, BACK + SPR["t"])
        by = yf + sy * 1.2
        tongue += box(x0 + 0.5, x1 - 0.5, by - 1.0, by + 1.0, BACK, bump_top)
        springs.append(tongue)
    return cuts, fingers, springs


def bump_top(pan_t=None):
    """The springs' bump top as drawn: nominal (0.42 to 0.75 press over T 1.62 to 1.95), or for a
    measured pan (sheet plus coat), 0.6 of press, on a 0.2 layer line."""
    if pan_t is None:
        return BUMP_TOP
    z = -pan_t + 0.6 + V_DROP
    return round(BACK + round((z - BACK) / 0.2) * 0.2, 3)


def inner_frame(snap_open=0.0, split=False, spring_dz=0.0, dz=0.0, pan_t=None):
    """Drawn V_DROP above where it seats: pass dz=-V_DROP for the seated position."""
    r = box(-RX, RX, -RY, RY, BACK, FRONT)
    r -= box(-SX - 0.3, SX + 0.3, -SY - 0.6, SY + 0.6, BACK - 1, FRONT + 1)
    moving = []
    for rot in (0, 180):
        cuts, fingers, springs = _end(bump_top(pan_t))
        R = Rot(0, 0, rot)
        r -= R * cuts
        for fn in fingers:
            moving.append(R * (Pos(snap_open, 0, 0) * fn))
        for sp in springs:
            r += R * (Pos(0, 0, spring_dz) * sp)
    if split:
        return Pos(0, 0, dz) * r, [Pos(0, 0, dz) * m for m in moving]
    for m in moving:
        r += m
    return Pos(0, 0, dz) * r


# ---------------- lip door ----------------
def door(slide=0.0, tab_lift=0.0, split=False, jacks=True):
    bx0, bx1 = BODY_X
    zb = BT - BODY_T
    d = box(-LIP[0], LIP[0], -LIP[1], LIP[1], BT, BT + 2.0)
    d += box(bx0, bx1, -BODY_Y, BODY_Y, zb, BT)
    rib = None
    for s in (-1, 1):
        r = box(bx0 + 4, bx1, s * (BODY_Y - RIB[0]), s * BODY_Y, zb - RIB[1], zb)
        rib = r if rib is None else rib + r
    rib += box(bx1 - RIB[0], bx1, -BODY_Y, BODY_Y, zb - RIB[1], zb)
    if jacks:
        rib -= cyl(USBC[0], JACK_Y, zb - 10, zb + 0.01, USBC[2] / 2 + 0.5)
        rib -= box(USBC[0] - 8.5, USBC[0] + 8.5, -BODY_Y - 1, -BODY_Y + RIB[0] + 1, zb - 10, zb + 0.01)
        rib -= cyl(ETH[0] + ETH[2] / 2, JACK_Y, zb - 10, zb + 0.01, WASHER / 2 + 0.4)
    d += rib
    t0, t1, ty0, ty1, td = TONGUE
    c = TONGUE_CH
    for s in (-1, 1):
        d += prism_x([(s * ty0, BT + 0.01), (s * ty1, BT + 0.01), (s * ty1, BT - td + c), (s * (ty1 - c), BT - td),
                      (s * (ty0 + c), BT - td), (s * ty0, BT - td + c)], t0, t1)
    for c in HOOK_C:
        hx = c - HOOK_W / 2
        for s in (-1, 1):
            d += box(hx, hx + HOOK_W, s * (BODY_Y - 2.4), s * BODY_Y, ZT - 1.2, zb)
            d += prism_x([(s * (BODY_Y - 0.01), ZT), (s * (BODY_Y + 1.2), ZT - 1.2), (s * (BODY_Y - 0.01), ZT - 1.2)], hx, hx + HOOK_W)
    H = (-20, 20)
    if jacks:
        d -= cyl(USBC[0], JACK_Y, *H, USBC[1] / 2)
        x, cut, pitch, hd = ETH
        d -= box(x - cut[0] / 2, x + cut[0] / 2, JACK_Y - cut[1] / 2, JACK_Y + cut[1] / 2, *H)
        for sx in (-1, 1):
            d -= cyl(x + sx * pitch / 2, JACK_Y, *H, hd / 2)
    for vx in VENTS:
        d -= box(vx - VENT[0] / 2, vx + VENT[0] / 2, VENT[1], VENT[2], *H)
    # tab: cut free on three sides through the lip and the body below
    tx0, tx1, ty0, ty1 = TAB
    d -= box(tx0 - 1, tx1, ty0 - 0.8, ty1 + 0.8, zb - RIB[1] - 1, BT + 2.1)
    tab = box(tx0, tx1 + 0.01, ty0, ty1, BT + 0.8, BT + 2.0)
    tab += box(-EB + 0.3, -EB + 0.3 + S - 0.6, ty0 + 1, ty1 - 1, BT - 1.0, BT + 0.81)
    tab += prism_y([(tx1 - 0.8, BT + 0.81), (tx1 + 0.01, BT + 0.81), (tx1 + 0.01, BT + 0.01)], ty0, ty1)   # 45 degree root fill
    for gx in (tx0 + 1.5, tx0 + 3.3):
        tab -= prism_y([(gx, BT + 2.01), (gx + 1.2, BT + 2.01), (gx + 0.6, BT + 1.4)], ty0 + 1, ty1 - 1)
    if tab_lift:
        tab = Pos(tx1, 0, BT + 0.8) * (Rot(0, tab_lift, 0) * (Pos(-tx1, 0, -(BT + 0.8)) * tab))
    if split:
        return Pos(slide, 0, 0) * d, Pos(slide, 0, 0) * tab
    return Pos(slide, 0, 0) * (d + tab)


def _bed(part, x, y):
    bb = part.bounding_box()
    return Pos(x - bb.min.X, y - bb.min.Y, -bb.min.Z) * part


def build(part: str = "print", pan_t: float | None = None):
    """part: "outer", "inner", "door" (in place), "assembled", "print" (all three on the bed), or
    "frames_test" (both frames and a second pair of test-plate end plates, for a snap test), or
    "door_print" (the door alone, face down), or "frames" (both frames, no door).
    pan_t: the coated pan's measured thickness, to set the springs' press to 0.6 (inner frame)."""
    if part == "outer":
        return outer_frame()
    if part == "inner":
        return inner_frame(dz=-V_DROP, pan_t=pan_t)
    if part == "door":
        return door()
    if part == "frames":
        # the two frames alone, as in "print" (they don't depend on the jacks)
        return Compound(children=[_bed(Rot(180, 0, 0) * outer_frame(), 0, 0),
                                  _bed(inner_frame(pan_t=pan_t), 0, 2 * BY + 4)])
    if part == "door_print":
        # the door alone, face down, for trying on the frames and fitting the jacks
        return _bed(Rot(180, 0, 0) * door(), 0, 0)
    if part == "frames_test":
        # both frames plus a second 1.6 and 2.0 end plate: with the test plate's two, a matching
        # pair to clamp at the frames' two ends (turn one end's plate end for end)
        import panochron_test_plate as TP
        kids = [_bed(Rot(180, 0, 0) * outer_frame(), 0, 0), _bed(inner_frame(pan_t=pan_t), 0, 2 * BY + 4)]
        x = 2 * BX + 6
        for k, t in enumerate((1.6, 2.0)):
            kids.append(_bed(Rot(0, 0, 90) * TP.pan_coupon(t), x, k * 86.0))
        return Compound(children=kids)
    if part == "assembled":
        return Compound(children=[pan(), outer_frame(), inner_frame(dz=-V_DROP, pan_t=pan_t), door()])
    return Compound(children=[_bed(Rot(180, 0, 0) * outer_frame(), 0, 0),
                              _bed(inner_frame(pan_t=pan_t), 0, 2 * BY + 4),
                              _bed(Rot(180, 0, 0) * door(), 0, 2 * BY + 2 * RY + 8)])


# ---------------- fit check ----------------
def to_case(part, dz=0.0):
    return Pos(X0, 0, Z0 + dz) * part


def fit_check():
    """Interference (mm3) and gaps against the electronics, from panochron_port_hatch's ghosts plus
    panel 2's HUB75 plugs, the Bonnet and its ribbon plug (ticker_common's Pi ghost on the seam mount,
    in use and at the press stop) and the Wago zone; jack bodies are estimates (XT60 with 15 of heat shrink,
    Ethernet 28 deep)."""
    import panochron_port_hatch as H
    zi = Z0 + BT + 2.0 - 3.6                      # jacks' panel back, case Z
    def jb(slide=0.0):
        u, e = USBC[0] + X0 + slide, ETH[0] + X0 + slide
        Y = JACK_Y
        return {"USB-C nut": Pos(u, Y, zi - 3.0) * Cylinder(USBC[2] / 2, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN)),
                "USB-C barrel": Pos(u, Y, zi - 30.0) * Cylinder(11.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN)),
                "Ethernet body": H._cbox(e - 10, e + 10, Y - 10, Y + 10, zi - 28.0, zi)}
    out = {}
    for d in H.STACK_D:
        g = H.ghosts(d)
        pt = H.INSERT_TOP_Z + d
        g["HUB_OUT panel 2 plug"] = H._cbox(279.4 - 6, 279.4 + 6, -17.7, 16.3, pt - 3, pt + 7.61)
        g["HUB_IN panel 2 plug"] = H._cbox(198.4 - 6, 198.4 + 6, -17.7, 16.3, pt - 3, pt + 7.61)
        g["Wago zone"] = H._cbox(330, 476, -24, 24, 20, 55 + d)
        import ticker_common as T
        pi = T.pi_ghost(H.PI_END_X - T.PI_L, -T.PI_W / 2, pt + H.PI_FLOOR).children
        bonnet = {"Bonnet": pi[4], "Bonnet ribbon plug": pi[5]}
        items = {"outer frame": to_case(outer_frame()), "inner frame": to_case(inner_frame(dz=-V_DROP)),
                 "door": to_case(door()), **jb()}
        for a, sa in items.items():
            for b, sb in g.items():
                v = (sa & sb).volume
                gap = 0.0 if v > 1e-3 else sa.distance_to(sb)
                if gap < 6:
                    out[(d, a, b)] = ("HIT %.1f mm3" % v) if v > 1e-3 else round(gap, 2)
        for dz, when in ((0.0, "in use"), (-1.0, "press stop")):    # the press stop brings the pan 1.0 nearer
            for a in ("outer frame", "inner frame"):
                sa = Pos(0, 0, dz) * items[a]
                for b, sb in bonnet.items():
                    v = (sa & sb).volume
                    out[(d, a, b + ", " + when)] = ("HIT %.1f mm3" % v) if v > 1e-3 else round(sa.distance_to(sb), 2)
    return out


if __name__ == "__main__":
    for k, v in sorted(fit_check().items(), key=lambda kv: str(kv[0])):
        print(k, v)
