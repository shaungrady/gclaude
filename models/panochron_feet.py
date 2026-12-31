"""Temporary desk feet for the Panochron's three joined panels, used before the enclosure.

One foot at each outer end of the bar, screwed into that panel's free end inserts (the
top and bottom row, 17.5 mm in from the outer end; seen from the back, panel 1's left
pair and panel 3's right pair). Seam 1-2 carries the Pi mount and seam 2-3 the seam
bracket; those use the seam-side inserts, so the outer pairs are free. Both feet are the
same part.

Each foot is an upright plate on the panel's back (tilt= leans it back), on a flat
base that runs under the panels to a short toe in front of the LED face and back to a
tail behind. The plate bears on the rim bands only, on pads around the two holes; the
rest stands 1 mm off the back, clear of anything on the recess or a slightly proud
boss. A wedge joins plate and base below the lower screw, never over it. A zip-tie
hole through the tail lets the power lead be tied down on top of it, so a tug stops
at the foot. On bare PETG the bar slides at a ~2.5 N tug, before it tips; two stick-on
rubber bumpers under each base (toe and tail) stop that.

Fit the feet with the bar face down on a towel: the lower screw's axis runs back over the
tail, so a screwdriver needs a shaft longer than driver_shaft_min (DERIVED) to get its
handle past the tail's end; a bit in a bit holder or a stubby won't fit standing up.

Fasteners per foot: 2 x M3 x 10 pan head on a flat washer (DIN 125, 7 x 0.5; Shaun's
kit), into the brass inserts (7.67 deep): 5.0 mm of thread under a 4.5 mm seat.

Print orientation: on its side (the profile on the bed, z = 0), so every layer holds
the whole L and the bending loads run along the layers. No overhangs; the screw holes
are 3.4 mm horizontal holes. PETG, 4 perimeters.

Model frame (assembled): X along the bar (the foot spans x 0..width), Y up from the
desk, Z toward the back (the panel's back plane passes through the pivot at the
panel's lower back edge). build() returns the part laid out for printing unless
part="assembled".
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build123d import (Align, Axis, Box, Compound, Cylinder, Plane, Polygon, Pos, Rot,  # noqa: E402
                       extrude)
import ticker_common as T  # noqa: E402

DERIVED: dict = {}
A = (Align.MIN, Align.MIN, Align.MIN)


def _prism(pts, width):
    """A profile given as (Y, Z) points, extruded along +X by width."""
    return extrude(Plane.YZ * Polygon(*pts, align=None), amount=width)


def build(
    tilt: float = 0.0,          # degrees back from vertical (Dec 30: Shaun wants it upright)
    width: float = 12.0,        # along the bar; the foot centered on the end holes keeps
                                # 0.6 from the end bosses [P] and 9.9 from the HUB plug
    base_t: float = 4.0,        # base thickness on the desk
    lift: float = 3.0,          # panel's lowest edge above the base
    toe: float = 22.0,          # base in front of the LED face's bottom edge (upright: 22 keeps
                                # the forward tip force of the 5-degree, 18 mm version)
    tail: float = 60.0,         # base behind the plate's back face
    plate_t: float = 6.0,       # upright plate, back face from the panel's back plane
    relief: float = 1.0,        # plate off the panel between the pads
    pad: float = 5.0,           # pad half height around each hole
    seat: float = 4.5,          # plate thickness under each washer (M3 x 10: 5.0 of thread)
    seat_h: float = 4.6,        # washer seat half height (7 mm washer)
    hole_d: float = 3.4,        # M3 clearance
    top_over: float = 6.5,      # plate past the top hole (the pad stops 1.5 short)
    wedge_top: float = 1.5,     # wedge's top, in panel Y (the lower washer starts at 3.46)
    wedge_run: float = 2.0,     # wedge length back per unit of height
    tie: tuple = (4.2, 2.0),    # zip-tie hole through the tail, Z by Y (ties up to 3.6 x 1.5)
    tie_from_end: float = 10.0,  # tie hole center from the tail's end
    edge_r: float = 1.0,
    part: str = "print",        # "print" (on its side), "assembled", "fit" (both feet on the bar)
    count: int = 2,             # feet on the bed (print layout)
):
    th = math.radians(tilt)
    c, s = math.cos(th), math.sin(th)
    py = base_t + lift                     # pivot: panel's lower back edge at the back plane

    def W(y, z):
        """Panel frame (y up from its bottom edge, z back from its back plane) to world (Y, Z)."""
        return (py + y * c - z * s, y * s + z * c)

    y_lo, y_hi = T.ROW_Y, T.PANEL_H - T.ROW_Y
    top = y_hi + top_over
    bot = -(py + 5.0) / c                   # below the desk; trimmed
    plate = [W(bot, relief), W(top, relief), W(top, plate_t), W(bot, plate_t)]
    part_ = _prism(plate, width)
    for yh in (y_lo, y_hi):                 # pads on the rims
        part_ += _prism([W(yh - pad, 0), W(yh + pad, 0), W(yh + pad, relief + 0.01), W(yh - pad, relief + 0.01)], width)

    # Base: from the toe under the LED face to the tail.
    face_y = -0.5                           # the LED face reaches ~0.45 below the back frame [M]
    z_toe = W(face_y, -T.PANEL_T)[1] - toe
    zb0 = W(0, plate_t)                     # plate's back face at the panel's bottom edge
    zb_desk = zb0[1] + (zb0[0] - base_t) * math.tan(th)   # back face where it meets the base top
    z_tail = zb_desk + tail
    part_ += _prism([(0, z_toe), (base_t, z_toe), (base_t, z_tail), (0, z_tail)], width)

    # Wedge behind the plate, below the lower washer.
    w1 = W(wedge_top, plate_t)
    rise = w1[0] - base_t
    part_ += _prism([(base_t - 0.01, zb_desk - 0.5), w1, (base_t - 0.01, zb_desk + rise * wedge_run)], width)

    # Washer seats and holes.
    for yh in (y_lo, y_hi):
        part_ -= Pos(-0.01, 0, 0) * _prism([W(yh - seat_h, seat), W(yh + seat_h, seat), W(yh + seat_h, plate_t + 3),
                                            W(yh - seat_h, plate_t + 3)], width + 0.02)
        hy, hz = W(yh, 0)
        part_ -= Pos(width / 2, hy, hz) * Rot(tilt, 0, 0) * Cylinder(hole_d / 2, 40, align=(Align.CENTER, Align.CENTER, Align.CENTER))

    # Zip-tie hole through the tail (along X), the power lead lies on top.
    tz = z_tail - tie_from_end
    ty0 = (base_t - tie[1]) / 2
    part_ -= Pos(-0.01, ty0, tz - tie[0] / 2) * Box(width + 0.02, tie[1], tie[0], align=A)

    # Nothing below the desk.
    part_ = part_ & Pos(-1, 0, -500) * Box(width + 2, 500, 1000, align=A)
    # Round the outside corners at the toe, the tail and the plate's top.
    plate_top = W(top, relief)[0]
    def outer(e):
        m = e.center()
        return abs(m.Z - z_toe) < 0.05 or abs(m.Z - z_tail) < 0.05 or m.Y > plate_top - 0.6
    edges = [e for e in part_.edges().filter_by(Axis.X) if e.length > width - 0.1 and outer(e)]
    part_ = part_.fillet(edge_r, edges)

    # Checks and numbers worth knowing.
    lo_hole = W(y_lo, 0)
    # The lower screw's axis runs back and down at the tilt, over the tail. With the bar face down
    # (the desk out of the way), a driver fits if its 6 mm shaft clears the base all along the tail
    # and its handle (30 mm) starts past the tail's end.
    ay, az = W(y_lo, seat)
    run = (z_tail - az) / c                  # along the axis to above the tail's end
    shaft_gap = ay - run * s - 3.0 - base_t  # shaft's underside to the base top there
    shaft_min = (z_tail + 1.0 - az + 15.0 * s) / c
    DERIVED.clear()
    DERIVED.update(
        toe_in_front_of_face=round(toe, 1),
        depth_total=round(z_tail - z_toe, 1),
        panel_bottom_above_desk=round(py, 1),
        lower_hole_height=round(lo_hole[0], 2),
        driver_shaft_gap=round(shaft_gap, 2),          # >0: a 6 mm shaft clears the tail, bar face down
        driver_shaft_min=round(shaft_min, 1),          # bit tip to handle, for a 30 mm handle
        thread_mm=round(10 - seat - 0.5, 2),
        top_of_plate_below_panel_top=round(T.PANEL_H - top, 2),
        boss_gap=round((T.END_X - width / 2) - (6.4 + 4.5), 2),
        hub_gap=round((T.HUB_IN[0] - T.HUB_IN[2] / 2) - (T.END_X + width / 2), 2),
        pin_gap=round((T.END_X - width / 2) - (T.PINS[0][0] + T.PIN_D / 2), 2),
    )
    assert DERIVED["thread_mm"] <= 7.67 - 0.6, "screw bottoms out in the insert"
    assert DERIVED["hub_gap"] > 4 and DERIVED["pin_gap"] > 1
    if shaft_gap < 0.5:   # past ~6 degrees: shorten the tail, or use a bit wrench or hex key
        DERIVED["driver_warning"] = "a straight screwdriver's shaft hits the tail; shorten tail"

    if part == "assembled":
        return part_
    if part == "fit":
        L = 3 * T.PANEL_W
        items = [Pos(T.END_X - width / 2, 0, 0) * part_, Pos(L - T.END_X - width / 2, 0, 0) * part_]
        return Compound(children=items)
    # Print: on its side, the profile on the bed.
    laid = Rot(0, -90, 0) * part_           # X up becomes Z up
    bb = laid.bounding_box()
    laid = Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * laid
    if count > 1:
        bb = laid.bounding_box()
        gap = 6.0
        return Compound(children=[Pos(0, i * (bb.size.Y + gap), 0) * laid for i in range(count)])
    return laid


if __name__ == "__main__":
    build()
    print(DERIVED)
