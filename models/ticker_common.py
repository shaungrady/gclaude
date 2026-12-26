"""Shared data for the 192x32 LED ticker parts (ticker_pi_seam_mount.py, ticker_seam_bracket.py).

Not a part script on its own: `python models/ticker_common.py` renders the assembly
(three panels, the Pi seam mount at seam 1-2, the seam bracket at seam 2-3, ghost Pi and Bonnet) to
out/ticker_assembly/ticker_assembly.png.

Panel frame (mm), used by every ticker model: looking at a panel's BACK,
  X along the panel's length from its left edge (as seen from the back),
  Y up from its bottom edge,
  Z out of the back, 0 at the tops of the brass inserts (the back frame plane);
  the LED face is at Z = -PANEL_T and faces -Z.
Seen from the front, +X runs right to left.

Sources (see refs/waveshare_p25_64x32.md):
  [W] Waveshare RGB-Matrix-P2.5-64x32 product page, size drawing: 160 x 80 x 14.5.
  [P] Estimated from Waveshare's back-view photo ("headers definition"), about
      +-1 mm. MEASURE these on the real panel before printing.
  [B] Adafruit RGB Matrix Bonnet EAGLE board file (adafruit/Adafruit-RGB-Matrix-Bonnet-PCB).
  [R] Raspberry Pi 4 mechanical drawing (85 x 56, M2.5 holes 58 x 49, 3.5 from edges).
  [E] Estimate (generic part heights), not from a drawing.
  [M] Measured by the owner on a real panel (2026-12-21, calipers).
"""
from __future__ import annotations

import sys
from pathlib import Path

from build123d import Box, Compound, Cylinder, Pos, Align

A = (Align.MIN, Align.MIN, Align.MIN)
AC = (Align.CENTER, Align.CENTER, Align.MIN)

# --- Panel (Waveshare P2.5 64x32, standard) ---------------------------------
PANEL_W = 160.0            # [W] (not measured)
PANEL_H = 78.77            # [M] back frame height, calipers 2026-12-21; the back tapers in from
                           # the LED face, which is presumably Waveshare's 80
ROW_SPAN = (62.32 + 67.39) / 2  # [M] rows center to center, from inside 62.32 and outside 67.39
                           # edge spans of one hole pair: 64.86, holes 2.54 (M3 thread minor)
ROW_Y = (PANEL_H - ROW_SPAN) / 2   # rows assumed centered: 6.96 from each edge
END_X = 17.5               # seam holes 35.0 apart, centered in the possible range: the owner read
                           # 34.39 across two butted panels (facing edges 31.85 + 2.54), but the
                           # backs taper in from the LED face, so panels butted flat at their faces
                           # may put them up to ~35.6 apart (inferred). The +-1.5 slots at each
                           # hole cover 32.0 to 38.0. Re-measure with both panels face down, flat.
MID_TOP_X = 90.22 + 1.27   # [M] middle insert, top row, from the left end (seen from back): 91.49
MID_BOT_X = 65.42 + 1.27   # [M] middle insert, bottom row: 66.69 (owner: mirrored; frame ~158 long)
PANEL_T = 14.6             # [M] Dec 26: LED face to back frame plane (Waveshare drawing 14.5)
M3_HEAD_D = 6.9           # ISO 7380-2 M3 flanged button head (a plain button head on a slot
                           # bears on only ~6 mm2 of PETG and crushes it); a 7 mm washer is the same
SHELF_ABOVE = 15.0        # the shell's rail shelves above the insert tops (M3 x 15 standoffs, Dec 24)
RIM = 13.0                 # [P] full-height rim band along top and bottom edges


def inserts() -> list[tuple[float, float]]:
    """All six M3 brass inserts, panel frame."""
    lo, hi = ROW_Y, PANEL_H - ROW_Y
    return [(END_X, lo), (MID_BOT_X, lo), (PANEL_W - END_X, lo),
            (END_X, hi), (MID_TOP_X, hi), (PANEL_W - END_X, hi)]


# Connectors on the PCB in the recess: (x center, y center, w, h) [P], and how far a
# mated plug stands above the insert tops [M] (G). The ribbon leaves the plug's side,
# below its flat top, so nothing folds over it.
HUB_IN = (39.4, 38.7, 12.0, 34.0)
HUB_OUT = (120.4, 38.7, 12.0, 34.0)
POWER = (75.5, 39.6, 14.0, 22.0)
PLUG_ABOVE = 7.61          # [M] Dec 24: 6.75 over a 0.86 card laid across the insert tops (G)
PLUG_CLEAR = 1.2          # Pi solder legs to the plug tops: 1.0 plus 0.2 because the legs read "about" 1.79
# Small round features near the ends of the back frame, maybe alignment pins [P].
PINS = [(6.5, 24.5), (153.5, 55.5)]
PIN_D, PIN_H = 2.8, 3.0   # [P] from the size drawing's side view: MEASURE
# Large hollow bosses in the back frame, ~9 mm OD [P]; assumed flush with the insert tops: MEASURE.
BOSSES = [(x, y) for x in (6.4, 44.3, 79.5, 115.7, 153.4) for y in (6.5, 73.5)] + [(7.0, 40.5), (153.0, 40.5)]

# --- Raspberry Pi 4 + Adafruit RGB Matrix Bonnet #3211 --------------------------
PI_L, PI_W, PI_PCB = 85.0, 56.0, 1.4          # [R]
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]  # [R] from SD end / USB-C edge
PI_UNDER = 1.79            # [M] Dec 26: soldered pins below the Pi's PCB, "about 1.79"
HEATSINK_TOP = 1.5 + 3.3     # [E] SoC + Adafruit #3084 (13 x 13 x 3.3) above the Pi PCB; under the Bonnet
GPIO_STACK = 11.0          # [E] Pi PCB top to Bonnet PCB bottom (2.5 header base + 8.5 socket)
BONNET_L, BONNET_W, BONNET_PCB = 65.0, 30.66, 1.6   # [B]
BONNET_Y0 = 26.0                              # [B] Bonnet's edge in Pi Y (its holes at 26.5 match the Pi's at 52.5); overhangs the GPIO edge 0.66
IDC_AT = (44.07, 5.08)     # [B] 2x8 shrouded header center, Bonnet frame
IDC_SHROUD = (28.0, 9.0, 9.1)                 # [B] 2x8 box header footprint, long axis along X; height [E]
IDC_MATED_TOP = 14.0       # [E] mated ribbon plug plus ribbon fold above the Bonnet PCB
RIBBON_LEN = 300.0         # [W] the 16-pin cable shipped with the standard panel ("~30cm")


def stack_depth(pi_floor: float) -> float:
    """LED face to the top of the Bonnet's ribbon plug, for a Pi whose PCB bottom is
    pi_floor above the insert tops."""
    return PANEL_T + pi_floor + PI_PCB + GPIO_STACK + BONNET_PCB + IDC_MATED_TOP


def panel_ghost(x0: float = 0.0) -> Compound:
    """A panel as a slab with its inserts and connector keep-outs, for scenes."""
    body = Pos(x0, 0, -PANEL_T) * Box(PANEL_W, PANEL_H, PANEL_T, align=A)
    recess = Pos(x0 + 8, RIM, -PANEL_T + 3) * Box(PANEL_W - 16, PANEL_H - 2 * RIM, PANEL_T - 3, align=A)
    return body - recess


def panel_details(x0: float = 0.0) -> Compound:
    parts = [Pos(x0 + x, y, -1) * Cylinder(2.6, 1.0, align=AC) for x, y in inserts()]
    for cx, cy, w, h in (HUB_IN, HUB_OUT, POWER):
        parts.append(Pos(x0 + cx, cy, -PANEL_T + 3) * Box(w, h, PANEL_T - 3 + PLUG_ABOVE, align=AC))
    return Compound(children=parts)


def pi_ghost(x0: float, y0: float, z0: float) -> Compound:
    """Pi 4 + Bonnet, GPIO edge toward +Y, SD end at x0. z0 = Pi PCB bottom."""
    pi = Pos(x0, y0, z0) * Box(PI_L, PI_W, PI_PCB, align=A)
    top = z0 + PI_PCB
    eth = Pos(x0 + PI_L - 21 + 2, y0 + 45.75 - 8, top) * Box(21, 16, 13.5, align=A)   # [R]
    usb = Pos(x0 + PI_L - 17 + 2, y0 + 1.5, top) * Box(17, 33, 16, align=A)          # [R] USB 2 and 3 stacks
    hdr = Pos(x0 + 7, y0 + PI_W - 5.5, top) * Box(51, 5, GPIO_STACK, align=A)
    bz = top + GPIO_STACK
    bon = Pos(x0, y0 + BONNET_Y0, bz) * Box(BONNET_L, BONNET_W, BONNET_PCB, align=A)
    ix, iy = IDC_AT
    sl, sw, sh = IDC_SHROUD
    idc = Pos(x0 + ix, y0 + BONNET_Y0 + iy, bz + BONNET_PCB) * Box(sl, sw, IDC_MATED_TOP, align=AC)
    return Compound(children=[pi, eth, usb, hdr, bon, idc])


def render_assembly(out: Path | None = None) -> Path:
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    sys.path.insert(0, str(here.parent / "tools"))
    from render_scene import render_scenes, ORANGE, BLUE, GRAY, GREEN
    import numpy as np
    import ticker_pi_seam_mount as pm
    import ticker_seam_bracket as sb

    dark = np.array([0.25, 0.25, 0.28])
    red = np.array([0.85, 0.3, 0.3])
    mount = pm.build()
    d = dict(pm.DERIVED)
    br = sb.build(count=1)
    items = []
    for i in range(3):
        items.append((panel_ghost(i * PANEL_W), dark))
        items.append((panel_details(i * PANEL_W), red))
    items.append((Pos(2 * PANEL_W, 0, 0) * br, ORANGE))
    items.append((Pos(PANEL_W, 0, 0) * mount, BLUE))
    items.append((pi_ghost(PANEL_W + d["pi_x0"], d["pi_y0"], d["pi_floor"]), GREEN))
    out = out or here.parent / "out" / "ticker_assembly" / "ticker_assembly.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    mid = (1.5 * PANEL_W, PANEL_H / 2, 10.0)
    seam1 = (PANEL_W, PANEL_H / 2, 10.0)
    return render_scenes(
        {"Whole bar": items, "Seam 1-2": items},
        str(out), title="Ticker back: panels (dark), plugs (red), seam bracket (orange), Pi seam mount (blue), Pi + Bonnet (green)",
        views=["from back left, above", "from back right, above"],
        zoom={"Whole bar": (mid, 250.0), "Seam 1-2": (seam1, 95.0)})


if __name__ == "__main__":
    print(render_assembly())
