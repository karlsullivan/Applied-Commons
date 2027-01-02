# SPDX-License-Identifier: GPL-3.0-or-later
"""Wind actions on small buildings and racks (EN 1991-1-4)."""
import math

from .method import method, scope

RHO_AIR = 1.25   # kg/m3, EN 1991-1-4 4.5(1) recommended
# EN 1991-1-4 Table 4.1: terrain category -> (z0 m, zmin m)
TERRAIN = {"0": (0.003, 1.0), "I": (0.01, 1.0), "II": (0.05, 2.0), "III": (0.3, 5.0), "IV": (1.0, 10.0)}

# EN 1991-1-4 Table 7.3a/7.3b, monopitch roofs, c_pe,10 (suction values) at 5 and 15 degrees.
MONOPITCH_CPE10 = {
    5: {"0": {"F": -1.7, "G": -1.2, "H": -0.6}, "180": {"F": -2.3, "G": -1.3, "H": -0.8},
        "90": {"Fup": -2.1, "Flow": -2.1, "G": -1.8, "H": -0.6, "I": -0.5}},
    15: {"0": {"F": -0.9, "G": -0.8, "H": -0.3}, "180": {"F": -2.5, "G": -1.3, "H": -0.9},
         "90": {"Fup": -2.4, "Flow": -1.6, "G": -1.9, "H": -0.8, "I": -0.7}},
}
# EN 1991-1-4 Table 7.1, vertical walls, c_pe,10 for zones D and E against h/d.
WALL_CPE10 = ((0.25, 0.7, -0.3), (1.0, 0.8, -0.5), (5.0, 0.8, -0.7))
CPI = (0.2, -0.3)   # EN 1991-1-4 7.2.9(6) Note 2: when the opening ratio is not known, the more onerous


@method(basis="EN 1991-1-4:2005 4.3.2, 4.4, 4.5 eqs. (4.4), (4.5), (4.7), (4.8); Table 4.1",
        inputs={"vb": "m/s, basic wind velocity", "cat": "terrain category 0, I, II, III or IV", "z": "m",
                "c0": "-, orography factor", "rho": "kg/m3", "kI": "-", "allow_extrapolation": "bool"},
        output="(Pa, m: the height used, at least z_min)",
        assumptions=["recommended values: k_I = 1, c_0 = 1 for flat terrain, rho = 1.25 kg/m3"],
        limits=["z <= 200 m", "c_0 = 1 unless the orography rules of 4.3.3 / Annex A are applied"],
        limitations=["national annexes may change k_r, c_0 and the turbulence model"])
def peak_pressure(vb, cat, z, c0=1.0, rho=RHO_AIR, kI=1.0, allow_extrapolation=False):
    """Peak velocity pressure q_p(z)."""
    scope(z <= 200.0, "EN 1991-1-4 4.3.2 stops at 200 m, not %s m" % z, allow_extrapolation)
    z0, zmin = TERRAIN[cat]
    z = max(z, zmin)
    kr = 0.19 * (z0 / 0.05) ** 0.07
    vm = kr * math.log(z / z0) * c0 * vb
    iv = kI / (c0 * math.log(z / z0))
    return (1 + 7 * iv) * 0.5 * rho * vm * vm, z


@method(basis="EN 1991-1-4:2005 7.2.4 Table 7.3a and 7.3b (c_pe,10), linear in pitch",
        inputs={"pitch": "degrees", "theta": "wind direction: '0', '90' or '180'", "zone": "F, G, H (Fup, Flow, I for 90)",
                "allow_extrapolation": "bool"},
        output="-",
        assumptions=["suction values of the table; loaded areas of 10 m2 or more (c_pe,10)"],
        limits=["5 to 15 degrees (only those rows are carried)"],
        limitations=["for areas under 10 m2 use c_pe,1 (7.2.1)", "the pressure values at theta = 0 are not carried"])
def monopitch_cpe(pitch, theta, zone, allow_extrapolation=False):
    """External pressure coefficient on a monopitch roof."""
    scope(5.0 <= pitch <= 15.0, "monopitch table carried for 5-15 degrees, not %s" % pitch, allow_extrapolation)
    lo, hi = MONOPITCH_CPE10[5][theta][zone], MONOPITCH_CPE10[15][theta][zone]
    k = min(max((pitch - 5) / 10.0, 0.0), 1.0)
    return lo + k * (hi - lo)


@method(basis="EN 1991-1-4:2005 7.2.2 Table 7.1 (c_pe,10), linear in h/d",
        inputs={"h": "m, wall height", "d": "m, depth along the wind", "allow_extrapolation": "bool"},
        output="(c_pe zone D, c_pe zone E)",
        assumptions=["loaded areas of 10 m2 or more (c_pe,10)"],
        limits=["h/d <= 5 (beyond that EN 1991-1-4 uses force coefficients)"])
def wall_cpe(h, d, allow_extrapolation=False):
    """External pressure coefficients on the windward (D) and leeward (E) walls."""
    r = h / d
    scope(r <= 5.0, "Table 7.1 stops at h/d = 5, not %.2f" % r, allow_extrapolation)
    pts = WALL_CPE10
    if r <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for (r0, d0, e0), (r1, d1, e1) in zip(pts, pts[1:]):
        if r <= r1:
            k = (r - r0) / (r1 - r0)
            return d0 + k * (d1 - d0), e0 + k * (e1 - e0)
    return pts[-1][1], pts[-1][2]
