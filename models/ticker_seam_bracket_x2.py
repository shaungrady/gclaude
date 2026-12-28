"""Two seam brackets on one plate (ticker_seam_bracket), one for each panel seam, printed
together on the MK3 in PETG. Same orientation and settings as ticker_seam_bracket."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import Compound, Pos  # noqa: E402
import ticker_seam_bracket as B  # noqa: E402

DERIVED: dict = {}


def build(gap: float = 8.0, **bracket):
    b = B.build(**bracket)
    bb = b.bounding_box()
    one = Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * b
    two = Pos(0, bb.size.Y + gap, 0) * one
    DERIVED.update(B.DERIVED)
    return Compound(children=[one, two])
