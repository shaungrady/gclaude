"""Latch test print for the Panochron's port hatch: the hatch's tab end with one hook
pair, and a trial frame standing in for the back pan around the opening's left end.

The test piece is panochron_port_hatch.build(jacks=False) cut at case X 233 (40 mm:
tab, tooth, the hook pair at X 220, the body's left end), with a rib closing the cut.
The frame has the opening's left end (X 197, Y +-26, r 2), the hook notches
(X 203.5..214.5, to |Y| 28) and room to slide, at frame_t: 1.8 is about the powder-
coated 1.6 sheet; a 1.6 mm aluminum offcut cut the same way tests the bare sheet.

Try: drop the piece in with the hooks through the notches (the tab rides up on the
frame), slide it right 11 mm until the tooth clicks into the opening, pull on it, then
lift the tab's end with a fingernail and slide it back out.

Print orientation: as modeled, both flat on the bed, the piece outer face down.
PETG, 4 perimeters (no jack measurements needed).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Box, Compound, Pos, RectangleRounded, extrude  # noqa: E402
import panochron_port_hatch as H  # noqa: E402

DERIVED: dict = {}


def build(
    cut_X: float = 233.0,       # case X where the test piece ends
    frame_t: float = 1.8,
    frame: tuple = (180.0, 252.0, 38.0),       # case X0, X1, half height
    opening: tuple = (197.0, 240.0, 26.0),     # case X0, X1 (past the piece's end), half height
    opening_r: float = 2.0,
    notch: tuple = (203.5, 214.5, 28.0),       # case X0, X1, |Y| reach
    gap: float = 8.0,           # between the two parts on the bed
    **hatch_kw,
):
    x = lambda X: H.X0 - X  # noqa: E731
    full = H.build(jacks=False, **hatch_kw)
    oX0, oh = 193.0, 30.0
    keep = H._box(oX0 - 2, cut_X, -oh - 1, oh + 1, 0, 20)
    piece = full & keep
    bh = 25.5
    piece += H._box(cut_X - 2.4, cut_X, -bh, bh, 2.0 + 1.6, 2.0 + 1.6 + 6.0)

    fX0, fX1, fh = frame
    pan = Pos(x((fX0 + fX1) / 2), 0, 0) * extrude(RectangleRounded(fX1 - fX0, 2 * fh, 3.0), frame_t)
    o0, o1, ooh = opening
    pan -= Pos(x((o0 + o1) / 2), 0, 0) * extrude(RectangleRounded(o1 - o0, 2 * ooh, opening_r), frame_t)
    for s in (-1, 1):
        y0, y1 = sorted((s * (ooh - 0.5), s * notch[2]))
        pan -= H._box(notch[0], notch[1], y0, y1, 0, frame_t)
    pan = Pos(0, -(2 * fh) / 2 - gap - 30.0, 0) * pan
    DERIVED.clear()
    DERIVED.update(dict(H.DERIVED), piece_len=round(cut_X - oX0, 1), frame_t=frame_t)
    return Compound(children=[piece, pan])


if __name__ == "__main__":
    build()
    print(DERIVED)
