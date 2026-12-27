"""Port hatch for the Panochron's back pan (DRAFT: jack sizes not measured yet).

A black PETG plate that carries the three jacks (USB-C for the Pi, Ethernet, XT60 for
the LED power) and closes an opening in the back pan, so the cables are plugged in
last and the pan comes off without unplugging. Spec: the shell thread's
ticker-enclosure/directions/merged/deeper-back/changes.md, "Slide-lock battery door"
(Dec 24), and 8-hatch-latch.png.

Section: a 2.0 mm lip with one flat outer face lies over the pan's outside face; the
body fills the opening through the pan's 1.6 mm, so each jack takes a 3.6 mm panel; a
2.4 x 6 rib runs round the body's inside edge, with two cross ribs between the jacks,
notched where a nut or washer needs room. Zip-tie windows through the cross ribs.

Fastening (`fastening`): "slide" is a battery door. Six fixed hooks on the long edges
drop in through 8 mm notches in the opening 8 mm left of the closed place, then the hatch
slides right and the hooks run under the pan; they carry the cable pulls. A spring tab
cut from the lip by a U-slit drops its tooth into the opening's left end and only
stops it sliding back; lift the tab's end to open. The tab is thinned to 1.2 on the
pan side (0.8 off the 2.0 lip) and its tooth reaches 1.0 past the pan's outer face, so
riding over the pan bends it about 0.9% at its root (X 213, filled 1.0 at 45 degrees;
the full lip and a 2.0 tooth would be about 6%, past PETG's yield). The 0.8 gap under
the thinned end is where a fingernail goes. "none" is the plate alone.

Frame: x = 263.5 - X (the case's X along the bar seen from the back), y = Y (up from
the window center), z = 66.28 - Z (into the case from the hatch face; the pan 1.0 deeper since Dec 26). The "bottom"
render shows the hatch as seen from behind the case. Print orientation: as modeled,
outer face down on the textured sheet (z = 0), ribs up. The hooks can't have support
(the pan runs in their 2.0 gap), so by default ("land") each underside is flat for 1.2
from the body wall, the face the pan bears on, then slopes up at 45 degrees to the tip
3.0 out: about 1.3 of hanging edge instead of the old 3.0 ledge, which the G-code printed
as loops over air and would droop into the gap. "wedge" has no hanging edge at all and
bears on the pan's cut edge instead. Slice with --set enable_dynamic_fan_speeds=1 --set
overhang_fan_speed_0=100 --set overhang_fan_speed_1=80 --set extra_perimeters_on_overhangs=1
(and printer_model=MK3 for his MK3). The tie windows bridge 3.6 (both ends anchored).

`python models/panochron_port_hatch.py` also runs fit_check(): the hatch and its jack
bodies (estimates) against the Pi, panel 2's power plug, the spring frame and the
pan's opening, at every millimeter of the slide, for a panel and acrylic stack at the
nominal 17.5 and 2.2 deeper (the Pi and the plug ride on the panels).

Jacks (Dec 26 review): USB-C 226.5, XT60 267.25, Ethernet 308, all on Y -8. The
Ethernet sits farthest from the Pi so the cable from the Pi's jack can bend gently; on
Y -8 the USB-C nut's notch leaves at least 2.2 of rib behind the bottom-left hook; the
8 mm slide keeps the USB-C barrel off the Pi's USB jacks during the drop. Readings
still needed: for each jack, the front flange, the body or barrel behind the panel
(size and how far it reaches inward), the screw sizes and spacing, and the thickest
panel it takes; the cable lengths; and how tall panel 2's power plug stands above the
insert tops with its wires bent away (the USB-C barrel sits over it).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Box, Cylinder, Plane, Polygon, Pos, RectangleRounded, Rot,  # noqa: E402
                       extrude)

AC = (Align.CENTER, Align.CENTER, Align.MIN)
X0 = 263.5          # case X of the outline's center
FACE_Z = 66.28      # case Z of the hatch's outer face (back pan outside 64.28 + the 2.0 lip)
DERIVED: dict = {}


def _box(X0_, X1, Y0, Y1, z0, z1):
    """A box from case X/Y limits and local z limits."""
    x0, x1 = sorted((X0 - X0_, X0 - X1))
    return Pos((x0 + x1) / 2, (Y0 + Y1) / 2, z0) * Box(x1 - x0, Y1 - Y0, z1 - z0, align=AC)


def _rib_behind(part, xc, bh, rib_w, hook_w, top, rib_h, n=13):
    """Thinnest rib (mm, in Y) behind a hook pair, sampled along the hook, both edges."""
    from build123d import Box as _B
    worst = 9.9
    for sgn in (-1, 1):
        for i in range(n):
            xs = xc - hook_w / 2 + hook_w * i / (n - 1)
            probe = Pos(xs, sgn * (bh - rib_w / 2), top + rib_h / 2) * _B(0.2, rib_w, 1.0)
            v = (part & probe).volume
            worst = min(worst, v / (0.2 * 1.0))
    return worst


def _xz_prism(pts, y0, y1):
    """A prism from (x, z) points, spanning y0..y1."""
    sk = Plane.XZ * Polygon(*pts, align=None)
    return Pos(0, y1, 0) * extrude(sk, amount=y1 - y0)


def build(
    outline: tuple = (193.0, 334.0, 31.0),   # case X0, X1, half height (141 x 62; covers the hook notches)
    outline_r: float = 4.0,
    body: tuple = (208.5, 329.0, 25.5),      # closed: case X0, X1, half height
    body_r: float = 1.5,
    lip_t: float = 2.0,
    pan_t: float = 1.6,
    rib_w: float = 2.4,
    rib_h: float = 6.0,
    cross_rib_X: tuple = (243.5, 288.6),  # between the jacks' nuts and washers
    jack_Y: float = -8.0,             # 2 above the old line, so the USB-C nut leaves the rib behind the hooks whole
    # Jacks, case X. ESTIMATES until measured on the parts.
    usbc_X: float = 226.5, usbc_hole_d: float = 22.2, usbc_nut_d: float = 29.5,
    # Ethernet: Adafruit #909, two supplied 4-40 x 10 screws 25 apart into the jack's own
    # ears (no nuts), boot 20 x 20 behind the 33-wide flange, 28 deep [Pub]. Placed farthest
    # from the Pi so its cable can bend gently. XT60EW-M: M2.5 holes [Pub, retailer],
    # spacing and cutout [E].
    eth_X: float = 308.0, eth_cut: tuple = (20.5, 20.5), eth_pitch: float = 25.0, eth_hole_d: float = 3.2,
    xt60_X: float = 267.25, xt60_cut: tuple = (16.0, 10.0), xt60_pitch: float = 28.0, xt60_hole_d: float = 2.9,
    washer_d: float = 7.0,
    tool_clear: float = 1.0,          # extra rib notch radius round a washer
    usbc_clear: float = 0.5,          # extra rib notch radius round the USB-C nut (keeps 2.2 of rib behind the hook)
    vents_X: tuple = tuple(232.0 + 16 * i for i in range(6)),   # 216 dropped: it would leave the tab's root a 0.5 wall
    vent: tuple = (5.0, 16.0), vent_Y0: float = 6.6,   # ends 0.5 short of the edge rib
    tie_w: float = 4.0, tie_h: float = 2.6, tie_ys: tuple = (-17.0, 2.0),
    fastening: str = "slide",         # "slide" (battery door) or "none"
    hook_X: tuple = (220.0, 268.0, 316.0), hook_w: float = 6.0, hook_out: float = 3.0,   # closed; 8 mm notches, 8 mm slide
    hook_t: float = 2.0,
    hook_gap: float = 2.0,            # lip to hook: the pan (1.6) plus powder coat and play; on a layer line
    hook_lead: float = 0.6,           # 45-degree lead-in under each hook's leading (right) end
    hook_style="land",                # "land": flat 1.2 bearing face, then a 45-degree slope up to the
                                      # tip (prints without a hanging ledge); "wedge": no flat, a 45-degree
                                      # underside that bears on the pan's edge; "flat": the old 3 mm ledge.
                                      # Or a pair (bottom, top) for the test plate.
    hook_land: float = 1.2, hook_top: float = 3.4, wedge_drop: float = 0.5,
    root_chamfer: float = 1.0,        # 45-degree fill in the inside corner at the tab's root
    tab: tuple = (195.0, 213.0, 8.0, 20.0),  # case X free end, X root, Y0, Y1 (body and rib cut away to the root)
    slit: float = 0.8,
    tooth: tuple = (197.2, 199.6), tooth_reach: float = 1.0, tooth_flat: float = 1.2,
    tab_thin: float = 0.8,            # taken off the tab's pan side, from its free end to the body
    scoop: float = 0.0,               # optional 45-degree undercut on the free end (the thinning does it)
    grip: tuple = (196.0, 197.6, 199.2), grip_w: float = 0.8, grip_d: float = 0.4,  # grooves across the tab's outer face, to find it by feel
    jacks: bool = True,               # False: no jack cutouts (the latch test print)
):
    oX0, oX1, oh = outline
    bX0, bX1, bh = body
    x = lambda X: X0 - X  # noqa: E731
    top = lip_t + pan_t

    part = Pos(x((oX0 + oX1) / 2), 0, 0) * extrude(RectangleRounded(oX1 - oX0, 2 * oh, outline_r), lip_t)
    body_sk = RectangleRounded(bX1 - bX0, 2 * bh, body_r)
    part += Pos(x((bX0 + bX1) / 2), 0, lip_t) * extrude(body_sk, pan_t)

    ribs = Pos(x((bX0 + bX1) / 2), 0, top) * (
        extrude(body_sk, rib_h) - extrude(RectangleRounded(bX1 - bX0 - 2 * rib_w, 2 * (bh - rib_w), 0.5), rib_h))
    for cX in cross_rib_X:
        ribs += Pos(x(cX), 0, top) * Box(rib_w, 2 * bh - rib_w, rib_h, align=AC)
    keep = [(usbc_X, usbc_nut_d / 2 + usbc_clear - tool_clear)]
    keep += [(eth_X + s * eth_pitch / 2, washer_d / 2) for s in (-1, 1)]
    keep += [(xt60_X + s * xt60_pitch / 2, washer_d / 2) for s in (-1, 1)]
    for kX, r in (keep if jacks else []):
        ribs -= Pos(x(kX), jack_Y, top) * Cylinder(r + tool_clear, rib_h, align=AC)
    for cX in cross_rib_X:
        for ty in tie_ys:
            ribs -= Pos(x(cX), ty, top + 1.0) * Box(rib_w + 0.2, tie_w, tie_h, align=AC)
    part += ribs

    H = top + rib_h + 1
    if jacks:
        part -= Pos(x(usbc_X), jack_Y, 0) * Cylinder(usbc_hole_d / 2, H, align=AC)
        part -= Pos(x(eth_X), jack_Y, 0) * Box(*eth_cut, H, align=AC)
        part -= Pos(x(xt60_X), jack_Y, 0) * Box(*xt60_cut, H, align=AC)
        for X, p, d in ((eth_X, eth_pitch, eth_hole_d), (xt60_X, xt60_pitch, xt60_hole_d)):
            for s in (-1, 1):
                part -= Pos(x(X + s * p / 2), jack_Y, 0) * Cylinder(d / 2, H, align=AC)
    for vX in vents_X:
        part -= Pos(x(vX), vent_Y0 + vent[1] / 2, 0) * Box(*vent, H, align=AC)

    if fastening == "slide":
        z0 = lip_t + hook_gap
        styles = (hook_style, hook_style) if isinstance(hook_style, str) else tuple(hook_style)
        for hX in hook_X:
            for s in (-1, 1):
                y0, y1 = sorted((s * bh, s * (bh + hook_out)))
                style = styles[0 if s < 0 else 1]
                if style == "flat":
                    hook = _box(hX - hook_w / 2, hX + hook_w / 2, y0, y1, z0, z0 + hook_t)
                else:
                    # (|y|, z) section from inside the body wall out to the tip
                    if style == "land":
                        prof = [(bh - 0.6, z0), (bh + hook_land, z0), (bh + hook_out, z0 + hook_out - hook_land),
                                (bh + hook_out, z0 + hook_top), (bh - 0.6, z0 + hook_top)]
                    elif style == "wedge":   # 2.0 gap at the pan's edge (|Y| 26), rising 45 degrees outward
                        zr = z0 - wedge_drop
                        prof = [(bh - 0.6, zr - 0.6), (bh + hook_out, zr + hook_out),
                                (bh + hook_out, z0 + hook_top), (bh - 0.6, z0 + hook_top)]
                    else:
                        raise ValueError(style)
                    xa, xb = sorted((x(hX - hook_w / 2), x(hX + hook_w / 2)))
                    hook = extrude(Plane.YZ * Polygon(*[(s * yy, zz) for yy, zz in prof], align=None),
                                   amount=xb - xa)
                    hook = Pos(xa - hook.bounding_box().min.X, 0, 0) * hook   # the winding sets its side
                xl = x(hX + hook_w / 2)    # leading (right) end
                hook -= _xz_prism([(xl, z0), (xl + hook_lead, z0), (xl, z0 + hook_lead)], y0 - 0.1, y1 + 0.1)
                part += hook
        tX0, tX1, tY0, tY1 = tab
        # U-slit, open at the outline: the tab's free end meets the lip's edge.
        part -= _box(oX0 - 1, tX1, tY0 - slit, tY0, 0, lip_t)
        part -= _box(oX0 - 1, tX1, tY1, tY1 + slit, 0, lip_t)
        part -= _box(oX0 - 1, tX0, tY0 - slit, tY1 + slit, 0, lip_t)
        # Thin the tab on the pan side, from its free end to the body (its root).
        zt = lip_t - tab_thin
        if tab_thin > 0:
            part -= _box(oX0 - 1, tX1, tY0, tY1, zt, lip_t)
        # Free the tab to its root: no body or rib over it (the rib ring opens to a C).
        part -= _box(bX0 - 0.1, tX1, tY0 - slit, tY1 + slit, zt, lip_t + pan_t + rib_h + 1)
        for gX in grip:
            part -= _box(gX - grip_w / 2, gX + grip_w / 2, tY0, tY1, 0, grip_d)
        if root_chamfer > 0:   # the bending tab's tension side meets the body here: no sharp corner
            xr = x(tX1)
            part += _xz_prism([(xr, zt), (xr + root_chamfer, zt), (xr, zt + root_chamfer)], tY0, tY1)
        xe = x(tX0)
        if scoop > 0:
            part -= _xz_prism([(xe, zt), (xe - scoop, zt), (xe, zt - scoop)], tY0 - 0.1, tY1 + 0.1)
        # Tooth: square face toward the opening's left edge, ramp on the right.
        a, b = x(tooth[0]), x(tooth[1])
        zt_top = lip_t + tooth_reach
        part += _xz_prism([(a, zt), (a, zt_top), (a - tooth_flat, zt_top), (b, zt)], tY0, tY1)
    elif fastening != "none":
        raise ValueError(f"unknown fastening {fastening!r}")

    inner = bh - rib_w
    vent_to_cross_rib = min(abs(vX - cX) - vent[0] / 2 - rib_w / 2 for vX in vents_X for cX in cross_rib_X)
    assert vent_to_cross_rib > 0.5, "a cross rib runs over a vent slot"
    if fastening == "slide":
        assert min(vX - vent[0] / 2 for vX in vents_X) - tab[1] >= 3.0, "a vent slot weakens the tab's root"
    feats = [(usbc_X, usbc_nut_d / 2)] + keep[1:]
    rib_to_nut = min(abs(cX - kX) - r - rib_w / 2 for cX in cross_rib_X for kX, r in feats)
    DERIVED.clear()
    DERIVED.update(
        draft="jack sizes and screw spacing are estimates",
        outline=[oX1 - oX0, 2 * oh],
        panel_at_jacks=top,
        usbc_nut_past_body_edge=round(bX0 - (usbc_X - usbc_nut_d / 2), 2),
        washer_to_body_end_min=round(min(min(kX - r - bX0, bX1 - kX - r) for kX, r in feats[1:]), 2),
        usbc_nut_to_edge_rib_y=round(inner - (abs(jack_Y) + usbc_nut_d / 2), 2),
        vent_to_cross_rib=round(vent_to_cross_rib, 2),
        cross_rib_to_nut_or_washer=round(rib_to_nut, 2),
        vent_to_edge_rib=round(inner - (vent_Y0 + vent[1]), 2),
        hook_gap_vs_pan=round(hook_gap - pan_t, 2),
        tab_root_strain_pct=round(100 * 3 * (lip_t - tab_thin) * tooth_reach
                                  / (2 * (tab[1] - (tooth[0] + tooth[1]) / 2) ** 2), 2) if fastening == "slide" else None,
        rib_behind_hooks_min=round(min(_rib_behind(part, X0 - hX, bh, rib_w, hook_w, top, rib_h) for hX in hook_X), 2)
        if fastening == "slide" else None,
    )
    return part


# --- Fit check in the case (case frame X, Y, Z; ghosts are estimates) -------------
PI_END_X = 202.5            # Pi PCB end at the USB/Ethernet end; jacks overhang ~2
INSERT_TOP_Z = 19.2         # 1.6 face + 3.0 acrylic + 14.6 panel [M]; + d for a deeper stack
STACK_D = (0.0, 2.1)        # the shell's 2.2 deeper, less the panel's measured 0.1 (the acrylic is still open)
FRAME_Z = (59.5, 62.68)     # spring frame in use (the hatch goes on after the press is released)
PI_FLOOR = 10.6             # ticker_pi_seam_mount with the measured solder legs (1.79)


def _case(part, dX=0.0):
    return Pos(X0 + dX, 0, FACE_Z) * Rot(0, 180, 0) * part


def _cbox(X0_, X1, Y0, Y1, Z0, Z1):
    return Pos(X0_, Y0, Z0) * Box(X1 - X0_, Y1 - Y0, Z1 - Z0, align=(Align.MIN,) * 3)


def ghosts(d=0.0):
    pcb_top = INSERT_TOP_Z + d + PI_FLOOR + 1.4
    return {
        "Pi USB jacks": _cbox(181.0, PI_END_X + 2.8, -25.5, 5.5, pcb_top, pcb_top + 16.0),
        "Pi Ethernet jack": _cbox(181.0, PI_END_X + 2.8, 9.75, 25.75, pcb_top, pcb_top + 13.5),
        "plug in the Pi's Ethernet": _cbox(PI_END_X + 2.8, 242.0, 11.9, 23.6, pcb_top + 1.0, pcb_top + 14.5),
        "panel 2 power plug": _cbox(228.5, 242.5, -10.8, 11.2, INSERT_TOP_Z + d - 3, INSERT_TOP_Z + d + 8.0),
        "spring frame (shifted 1.2)": (
            _cbox(-7.5, 487.5, 30.6 - 1.2, 47.1, *FRAME_Z) + _cbox(-7.5, 487.5, -47.1, -30.6 - 1.2, *FRAME_Z)),
    }


def jack_bodies(dX=0.0, usbc_X=226.5, eth_X=308.0, xt60_X=267.25, Y=-8.0,
                usbc_nut=(29.5, 3.0), usbc_body=(22.0, 30.0), eth_body=(20.0, 20.0, 25.0),
                xt60_body=(16.0, 10.0, 20.0)):
    """Behind the plate (inside the case), estimates: nut and barrel, Ethernet body, XT60 with cups."""
    zi = FACE_Z - 3.6
    u = usbc_X + dX
    return {
        "USB-C nut": Pos(u, Y, zi - usbc_nut[1]) * Cylinder(usbc_nut[0] / 2, usbc_nut[1], align=AC),
        "USB-C barrel": Pos(u, Y, zi - usbc_body[1]) * Cylinder(usbc_body[0] / 2, usbc_body[1], align=AC),
        "Ethernet body": _cbox(eth_X + dX - eth_body[0] / 2, eth_X + dX + eth_body[0] / 2,
                               Y - eth_body[1] / 2, Y + eth_body[1] / 2, zi - eth_body[2], zi),
        "XT60 body": _cbox(xt60_X + dX - xt60_body[0] / 2, xt60_X + dX + xt60_body[0] / 2,
                           Y - xt60_body[1] / 2, Y + xt60_body[1] / 2, zi - xt60_body[2], zi),
    }


def fit_check(slide: float = 8.0, **jack_kw):
    """Interference volumes (mm3) at every mm of the slide, and what passes the opening."""
    part = build()
    hits = {}
    for d in STACK_D:
        g = ghosts(d)
        for i in range(int(slide) + 1):
            dX = -slide + i
            items = {"hatch": _case(part, dX), **jack_bodies(dX, **jack_kw)}
            for a, sa in items.items():
                for b, sb in g.items():
                    v = (sa & sb).volume
                    if v > 1e-3:
                        hits.setdefault((a, b), []).append((d, dX, round(v, 1)))
    passes = {}
    for k, s in jack_bodies(-slide, **jack_kw).items():
        bb = s.bounding_box()
        passes[k] = dict(left=round(bb.min.X - 197.0, 2), right=round(330.0 - bb.max.X, 2),
                         y=round(26.0 - max(abs(bb.min.Y), abs(bb.max.Y)), 2))
    near = {}
    for d in STACK_D:
        g = ghosts(d)
        for k, s in {"hatch": _case(part), **jack_bodies(0.0, **jack_kw)}.items():
            for b, sb in g.items():
                gap = s.distance_to(sb)
                if gap < 5:
                    near[(d, k, b)] = round(gap, 2)
    # drop-in: the closest each jack body comes to the Pi's jacks while hanging 8 mm left
    drop = {}
    for d in STACK_D:
        g = ghosts(d)
        for k, s in jack_bodies(-slide, **jack_kw).items():
            for b in ("Pi USB jacks", "Pi Ethernet jack", "panel 2 power plug"):
                drop[(d, k, b)] = round(s.distance_to(g[b]), 2)
    near["drop-in, under 5"] = {k: v for k, v in drop.items() if v < 5}
    return hits, passes, near


if __name__ == "__main__":
    build()
    print(DERIVED)
    hits, passes, near = fit_check()
    print("hits:", hits or "none")
    print("drop-in margins to the opening:", passes)
    print("closed, under 5 mm:", near)
