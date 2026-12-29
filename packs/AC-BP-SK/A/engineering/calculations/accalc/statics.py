# SPDX-License-Identifier: GPL-3.0-or-later
"""Rigid-body statics used by the packs: overturning and load sharing between supports."""
from .method import method


@method(basis="moment equilibrium about the tipping edge",
        inputs={"weight": "N", "lever": "mm, horizontal distance from the centre of mass to the tipping edge",
                "height": "mm, height of the horizontal force above the floor"},
        output="N, horizontal force that starts tipping",
        assumptions=["rigid body on a level floor; no anchorage, no friction limit (sliding checked separately)"])
def tipping_force(weight, lever, height):
    """Horizontal force at a height that tips a free-standing object."""
    return weight * lever / height


@method(basis="lever rule",
        inputs={"xa": "mm, start of the uniform load", "xb": "mm, end of the uniform load", "x1": "mm, support 1",
                "x2": "mm, support 2 (x2 > x1)"},
        output="(share at support 1, share at support 2, loaded length mm)",
        assumptions=["a rigid member on two supports; loaded segment may overhang either support"])
def two_support_shares(xa, xb, x1, x2):
    """Shares of a uniform load on [xa, xb] carried by two supports."""
    ln = xb - xa
    r2 = ((xa + xb) / 2 - x1) / (x2 - x1)
    return 1 - r2, r2, ln
