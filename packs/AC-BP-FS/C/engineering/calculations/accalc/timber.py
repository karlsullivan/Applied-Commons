# SPDX-License-Identifier: GPL-3.0-or-later
"""Solid timber and plywood: material values and member resistance (EN 338, EN 1995-1-1)."""
import math

from .method import method

# EN 338:2016 Table 1, softwood strength classes (N/mm2, kg/m3).
C24 = {"name": "C24", "fmk": 24.0, "ft0k": 14.5, "fc0k": 21.0, "fc90k": 2.5, "fvk": 4.0,
       "E0mean": 11000.0, "E005": 7400.0, "rho_k": 350.0, "rho_mean": 420.0}
C18 = {"name": "C18", "fmk": 18.0, "ft0k": 10.0, "fc0k": 18.0, "fc90k": 2.2, "fvk": 3.4,
       "E0mean": 9000.0, "E005": 6000.0, "rho_k": 320.0, "rho_mean": 380.0}
GRADES = {"C24": C24, "C18": C18}

# Metsä Wood Form and FormPLUS, standard lay-up, 18 mm (min 17.1 mm), technical data p.3:
# EN 789 values at 12 % moisture content, weaker (crosswise) direction. Mass per m2 from the same sheet.
PLY_FORM_18 = {"name": "Metsä Wood Form 18 mm, crosswise", "fm": 34.1, "E": 7452.0, "fr": 2.34,
               "t_min": 17.1, "mass_m2": 12.2}

# EN 1995-1-1 Table 3.1, k_mod for solid timber, glulam, LVL and plywood (EN 636), by service class.
KMOD = {1: {"permanent": 0.6, "long": 0.7, "medium": 0.8, "short": 0.9, "instantaneous": 1.1},
        2: {"permanent": 0.6, "long": 0.7, "medium": 0.8, "short": 0.9, "instantaneous": 1.1},
        3: {"permanent": 0.5, "long": 0.55, "medium": 0.65, "short": 0.7, "instantaneous": 0.9}}
# EN 1995-1-1 Table 3.2, k_def for solid timber.
KDEF = {1: 0.6, 2: 0.8, 3: 2.0}
# EN 1995-1-1 Table 2.3, recommended partial factors (a national annex may set others).
GAMMA_M = {"timber": 1.3, "plywood": 1.2, "connection": 1.3}
GAMMA_G, GAMMA_Q = 1.35, 1.5        # EN 1990 Table A1.2(B), recommended
KCR = 0.67                          # EN 1995-1-1 6.1.7(2), solid timber


@method(basis="EN 1995-1-1:2004+A1:2008 Table 3.1",
        inputs={"service_class": "1, 2 or 3", "duration": "permanent, long, medium, short or instantaneous"},
        output="-",
        assumptions=["solid timber, glulam, LVL or plywood to EN 636 of the matching part"],
        limits=["not for OSB, particleboard or fibreboard (other rows of Table 3.1)"])
def kmod(service_class, duration):
    """Modification factor for load duration and moisture."""
    return KMOD[service_class][duration]


@method(basis="EN 1995-1-1:2004+A1:2008 3.2(3)",
        inputs={"h": "mm, depth in bending or width in tension"},
        output="-",
        assumptions=["rectangular solid timber, rho_k <= 700 kg/m3"],
        limits=["solid timber only: glulam (3.3) and LVL (3.4) use other reference depths"],
        limitations=["the pack versions before this library also reduced strength for h > 150 mm; the standard does not, so this returns 1"])
def kh(h):
    """Depth factor on f_m,k and f_t,0,k."""
    return min((150.0 / h) ** 0.2, 1.3) if h < 150.0 else 1.0


@method(basis="EN 1995-1-1:2004+A1:2008 2.4.1 eq. (2.14), 3.2(3)",
        inputs={"grade": "material dict (fmk N/mm2)", "k_mod": "-", "h": "mm", "gamma_m": "-"},
        output="N/mm2")
def fm_d(grade, k_mod, h, gamma_m=GAMMA_M["timber"]):
    """Design bending strength of a rectangular solid timber section."""
    return k_mod * grade["fmk"] * kh(h) / gamma_m


@method(basis="rectangular section properties",
        inputs={"b": "mm", "h": "mm"},
        output="dict: A mm2, W mm3, I mm4, i mm (about the axis parallel to b)")
def rect(b, h):
    """Area, section modulus, second moment and radius of gyration of a b x h rectangle bent about its b axis."""
    return {"A": b * h, "W": b * h * h / 6.0, "I": b * h ** 3 / 12.0, "i": h / math.sqrt(12.0)}


@method(basis="EN 1995-1-1:2004+A1:2008 6.1.7 eq. (6.13), 6.1.7(2)",
        inputs={"V": "N, design shear force", "b": "mm", "h": "mm", "kcr": "-"},
        output="N/mm2",
        assumptions=["rectangular section: tau = 1.5 V / (k_cr b h)"])
def shear_stress(V, b, h, kcr=KCR):
    """Design shear stress in a rectangular section, with the cracking factor."""
    return 1.5 * V / (kcr * b * h)


@method(basis="EN 1995-1-1:2004+A1:2008 6.3.2 eqs. (6.21), (6.22), (6.25)-(6.29)",
        inputs={"length": "mm, buckling length", "i": "mm, radius of gyration", "grade": "material dict (fc0k, E005 N/mm2)",
                "beta_c": "-"},
        output="-",
        assumptions=["beta_c = 0.2 for solid timber (0.1 for glulam and LVL)", "k_c = 1 when lambda_rel <= 0.3"],
        limits=["members within the straightness limits of EN 1995-1-1 10.2"])
def kc(length, i, grade, beta_c=0.2):
    """Instability factor for a column buckling about one axis."""
    lam_rel = length / i / math.pi * math.sqrt(grade["fc0k"] / grade["E005"])
    k = 0.5 * (1 + beta_c * (lam_rel - 0.3) + lam_rel ** 2)
    return min(1.0, 1 / (k + math.sqrt(k * k - lam_rel ** 2)))


@method(basis="EN 1995-1-1:2004+A1:2008 6.3.2 eqs. (6.23), (6.24)",
        inputs={"sig_c": "N/mm2", "k_c": "-", "fc0d": "N/mm2", "sig_m": "N/mm2", "fmd": "N/mm2"},
        output="- (utilisation)",
        assumptions=["bending about one axis only (k_m term not needed)"],
        limitations=["with bending about both axes, add k_m sigma_m,z / f_m,z,d (EN 1995-1-1 6.1.6)"])
def compression_bending(sig_c, k_c, fc0d, sig_m, fmd):
    """Interaction of axial compression with bending about one axis."""
    return sig_c / (k_c * fc0d) + sig_m / fmd


@method(basis="simply supported beam, linear elastic",
        inputs={"Q": "N, total uniform load", "P": "N, point load at midspan", "L": "mm", "E": "N/mm2", "I": "mm4"},
        output="dict: M_udl, M_point Nmm; w_udl, w_point mm",
        assumptions=["bending deflection only (shear deflection ignored)"])
def simple_beam(L, E, I, Q=0.0, P=0.0):
    """Midspan moment and deflection of a simply supported beam under a uniform load and a midspan point load."""
    return {"M_udl": Q * L / 8.0, "M_point": P * L / 4.0,
            "w_udl": 5 * Q * L ** 3 / (384.0 * E * I), "w_point": P * L ** 3 / (48.0 * E * I)}


@method(basis="EN 1995-1-1:2004+A1:2008 2.2.3 eqs. (2.3)-(2.5)",
        inputs={"w_inst": "mm", "kdef": "-", "psi2": "-"},
        output="mm",
        assumptions=["one material in the member (no 2 k_def for connections)"])
def final_deflection(w_inst, kdef, psi2=1.0):
    """Final deflection including creep: w_inst (1 + psi_2 k_def); psi_2 = 1 for permanent actions."""
    return w_inst * (1 + psi2 * kdef)
