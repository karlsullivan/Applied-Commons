# SPDX-License-Identifier: GPL-3.0-or-later
"""Saw-side workshop equipment: the interface the family shares and the checks it needs.

The family (outfeed and assembly bench AC-BP-OF, roller stand AC-BP-RS, crosscut sled AC-BP-CS)
is sized from one measured saw: its table height and its mitre slots. FAMILY holds the common
materials and hardware, so parts and stock are interchangeable between the packs and with the
workbench (AC-BP-WB) and propagation bench (AC-BP-PB)."""
import math

from .method import method, scope

HISTORY_3 = ("1 (2026-12-28): added for the saw-side equipment family (AC-BP-OF, RS, CS)",)
STATUS_3 = "implemented; checked against its worked example; not independently reviewed"

#: The family's common materials and hardware (the same stock as AC-BP-WB and AC-BP-PB).
FAMILY = {
    "timber": "C24 construction timber 45 x 95, planed, in 3600 mm lengths",
    "sheet": "birch plywood 18 mm, EN 636-2, 1525 x 1525 mm",
    "frame_screw": "structural screw 5 x 90 with an ETA (Rotho Blaas HBS or equal)",
    "lamination_screw": "structural screw 5 x 70",
    "panel_screw": "wood screw 5 x 45",
    "adjuster": "M10 threaded rod, nuts and washers; levelling feet with an M10 stem",
    "clamp_bolt": "M8 carriage bolt with a wing nut or star knob",
}
#: Steel for tube rollers: S235, EN 1993-1-1 Table 3.1 (N/mm2).
STEEL_S235 = {"name": "S235", "fy": 235.0, "E": 210000.0}


@method(basis="practice: a support beyond a saw is set just below its table, so work leaving the table "
              "cannot catch the support's edge and is not lifted off the table at the blade",
        inputs={"table": "mm, measured height of the saw table above the floor",
                "drop": "mm, how far the support stands below the table (0 to 5)"},
        output="mm, height of the support surface above the floor",
        limits=("0 <= drop <= 5 mm: more lets long work sag and tip off the table's edge",),
        status=STATUS_3, history=HISTORY_3)
def support_height(table, drop=2.0):
    """Height of a surface that supports work beyond a saw table."""
    scope(0 <= drop <= 5, "drop %.1f mm is outside 0 to 5 mm" % drop, False)
    return table - drop


@method(basis="sliding fit of a runner in a mitre slot: the runner is narrower than the slot by the "
              "running clearance and shallower by the bottom clearance, so it slides without play and "
              "never bears on the slot's floor",
        inputs={"slot_width": "mm, measured width of the saw's mitre slot",
                "slot_depth": "mm, measured depth of the mitre slot",
                "clearance": "mm, total side clearance (0.05 to 0.5)",
                "bottom": "mm, clearance below the runner (0.5 to 3)"},
        output="{'width': runner width mm, 'thickness': runner thickness mm}",
        limits=("0.05 <= clearance <= 0.5 mm", "0.5 <= bottom <= 3 mm"),
        limitations=("a timber runner moves with humidity: hardwood runners are fitted in the season of use, "
                     "or made of a plastic (PE-UHMW) bar",),
        status=STATUS_3, history=HISTORY_3)
def runner(slot_width, slot_depth, clearance=0.15, bottom=1.0):
    """Size of a runner that slides in a table saw's mitre slot."""
    scope(0.05 <= clearance <= 0.5, "clearance %.2f mm is outside 0.05 to 0.5 mm" % clearance, False)
    scope(0.5 <= bottom <= 3, "bottom clearance %.1f mm is outside 0.5 to 3 mm" % bottom, False)
    return {"width": slot_width - clearance, "thickness": slot_depth - bottom}


@method(basis="the five-cut method for squaring a sled fence: each of four cuts round a square board adds "
              "the fence's angular error once, so the fifth cut's offcut tapers by four times the error "
              "over its length",
        inputs={"start": "mm, width of the fifth cut's offcut at the end the cut began",
                "end": "mm, width of the offcut at the end the cut finished",
                "length": "mm, distance between the two measurements",
                "arm": "mm, distance from the fence's pivot screw to its adjusting screw"},
        output="{'mm_per_m': fence error in mm per metre, 'deg': the same as an angle, "
               "'move_mm': how far to move the fence at the adjusting screw}",
        assumptions=("the board is turned the same way between cuts and the same edge is kept to the fence",),
        limits=("length >= 200 mm: shorter boards give errors smaller than a caliper reads",),
        limitations=("the sign says the direction: move the fence end at the adjusting screw towards the blade "
                     "when the offcut is wider where the cut ended (end > start), away from it otherwise",),
        status=STATUS_3, history=HISTORY_3)
def five_cut(start, end, length, arm):
    """Fence error and correction from the five-cut squaring test."""
    scope(length >= 200, "measured over %.0f mm: use a board of at least 200 mm" % length, False)
    per_mm = (end - start) / (4.0 * length)
    return {"mm_per_m": per_mm * 1000.0, "deg": math.degrees(math.atan(per_mm)), "move_mm": per_mm * arm}


@method(basis="elastic section of a circular hollow section; simply supported beam with a central point "
              "load; EN 1993-1-1 6.2.5 elastic bending resistance with gamma_M0 = 1.0",
        inputs={"D": "mm, outside diameter", "t": "mm, wall thickness", "span": "mm, between the bearings",
                "load": "N, the work's weight on the roller, design value", "steel": "dict with fy and E (N/mm2)"},
        output="{'I': mm4, 'W': mm3, 'M': Nmm, 'stress': N/mm2, 'utilisation': -, "
               "'deflection': mm under the load as given}",
        assumptions=("the load acts at midspan, the worst place for a single board",),
        limits=("D / t <= 50 (EN 1993-1-1 Table 5.2 class 1 to 3 limits for S235 are 50 to 90)",),
        status=STATUS_3, history=HISTORY_3)
def roller_tube(D, t, span, load, steel=STEEL_S235):
    """Bending and deflection of a steel tube roller under a board's weight."""
    scope(D / t <= 50, "D / t = %.0f: thin-walled, outside the method" % (D / t), False)
    d = D - 2 * t
    I = math.pi * (D ** 4 - d ** 4) / 64.0
    W = I / (D / 2.0)
    M = load * span / 4.0
    stress = M / W
    return {"I": I, "W": W, "M": M, "stress": stress, "utilisation": stress / steel["fy"],
            "deflection": load * span ** 3 / (48.0 * steel["E"] * I)}


@method(basis="torque-preload relation T = K F d, with K about 0.2 for plain, dry steel threads; Coulomb "
              "friction on each clamped face",
        inputs={"torque": "N m, tightening torque", "d": "mm, nominal bolt diameter",
                "mu": "-, friction coefficient between the clamped faces", "faces": "-, number of friction faces",
                "k": "-, nut factor (0.15 to 0.3)"},
        output="{'preload': N, 'resistance': N, the force the clamp holds before it slips}",
        assumptions=("the preload is what the torque gives; it is not measured",),
        limits=("0.15 <= k <= 0.3",),
        limitations=("hand-tightened knobs scatter widely: use a low torque and a low friction coefficient; a "
                     "height-setting pin or stop is the second line of defence",),
        status=STATUS_3, history=HISTORY_3)
def clamp_friction(torque, d, mu, faces=2, k=0.2):
    """Slip resistance of a friction clamp tightened by one bolt."""
    scope(0.15 <= k <= 0.3, "nut factor %.2f is outside 0.15 to 0.3" % k, False)
    preload = torque * 1000.0 / (k * d)
    return {"preload": preload, "resistance": mu * faces * preload}


@method(basis="moment equilibrium about the tipping edge; a vertical load outside the edge overturns, "
              "inside it restores",
        inputs={"weight": "N, self-weight", "weight_arm": "mm, centre of mass inside the tipping edge",
                "vertical": "N, a vertical load", "vertical_arm": "mm, its distance inside the edge (negative outside)",
                "horizontal": "N, a horizontal force", "height": "mm, the height it acts at"},
        output="-, restoring moment / overturning moment (stable when above 1, or above a safety factor)",
        status=STATUS_3, history=HISTORY_3)
def tip_ratio(weight, weight_arm, vertical, vertical_arm, horizontal, height):
    """Margin against tipping with a vertical and a horizontal load together."""
    restore = weight * weight_arm + max(vertical * vertical_arm, 0.0)
    overturn = horizontal * height + max(-vertical * vertical_arm, 0.0)
    return float("inf") if overturn <= 0 else restore / overturn
