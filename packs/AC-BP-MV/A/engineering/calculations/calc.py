#!/usr/bin/env python3
"""AC-BP-MV rev A - Moxon vise (twin-screw, bench-clamped). Calculations stage.
Python 3 stdlib only (no accalc, condition 1). Run from the pack folder:
    python3 engineering/calculations/calc.py
Reads design/parameters.json and design/model.json; prints results JSON.
Units mm, N, kg throughout (condition 8). EN 338 is cited under its own key
[C1], EN 1995-1-1 under [C2] (condition 8). Every formula is inline with its
standard and clause."""
import json, math, hashlib
from pathlib import Path
PACK = Path(__file__).resolve().parents[2]

# Citation keys (condition 8: EN 338 under its own key, not the basis's [S1]).
# [C1] EN 338:2016 strength class C24. [C2] EN 1995-1-1:2004. [C3] beech
# density, wood-database.com. [C4] ISO 898-1 class 8.8. K per condition 4.
CIT = {
    "fc90k_C24": ("[C1] EN 338:2016 C24 fc,90,k", 2.5),
    "fmk_C24":   ("[C1] EN 338:2016 C24 fmk", 24.0),
    "E0mean":    ("[C1] EN 338:2016 C24 E0,mean", 11000.0),
    "rho_k_C24": ("[C1] EN 338:2016 C24 rho_k", 350.0),
    "rho_k_beech": ("[C3] wood-database European beech dried weight", 710.0),
    "kc90": ("[C2] EN 1995-1-1 6.1.5 kc,90 (plate, load perpendicular)", 1.0),
    "kmod": ("[C2] EN 1995-1-1 Table 2.3.1 k_mod, service class 1 medium-term", 0.8),
    "gammaM": ("[C2] EN 1995-1-1 Table 2.2 gamma_M solid timber", 1.3),
    "yield88": ("[C4] ISO 898-1 class 8.8 yield", 640.0),
}
def C(k): return CIT[k][1]

def load(p):
    with (PACK / p).open() as f: return json.load(f)
root = load("design/parameters.json")
P = root["parameters"]; M = load("design/model.json")
def g(n): return P[n]["value"]

checks = []
def add(cid, what, value, limit, unit, ok):
    checks.append({"id": cid, "what": what, "value": round(value, 3),
                   "limit": round(limit, 3), "unit": unit, "pass": bool(ok)})

# Geometry from model.json (condition 2): screws held in rear jaw, do not
# move; screw length worked from the stack, 249 mm (not the basis's 530).
let = M["let"]
screw_len = (g("jaw_thickness_carrier") + g("jaw_opening_max")
             + g("jaw_thickness_carrier") + let["handle_washer_t"]
             + let["handle_nut_t"] + let["screw_protrusion"])   # 249 mm
overhang = 250.0          # restated limit, hardware included (condition 2)
screw_cd = g("screw_centre_distance")     # 360 mm, screws at +/-180
carrier_t = g("jaw_thickness_carrier")    # 50
jaw_h = g("jaw_height")                    # 150
washer_od = g("washer_od_standard_rejected")  # 37 mm comparison, not the selected 50 mm washer
d_mm = g("screw_diameter"); d_m = d_mm / 1000.0
K = g("nut_factor_K")                      # 0.20 (condition 4)

# 1. Clamp force from what the user can apply (condition 4). T = K F d.
# Design handle: 60 N pull on a 150 mm tommy bar = 9 N m (assumption A2).
# Band a short handle lets apply: 10-30 N m -> 2500-7500 N per screw.
T_design = g("hand_torque_design")
F_design = T_design / (K * d_m)            # 2250 N per screw
T_lo, T_hi = 10.0, 30.0
F_lo, F_hi = T_lo / (K * d_m), T_hi / (K * d_m)
add("CLAMP-F", "Clamp force per screw at design torque 9 N m (60 N on 150 mm bar)",
    F_design, 6000.0, "N", F_design <= 6000.0)

# 2. Screw tensile stress, class 8.8 (condition 4). Steel is never the limit.
A_s = math.pi / 4 * d_mm**2
add("SCREW-T", "Screw tensile stress at band top 30 N m vs class 8.8 yield",
    F_hi / A_s, C("yield88"), "N/mm2", F_hi / A_s < C("yield88"))

# 3. Washer bearing on the jaw, per screw (condition 5). Area = pi/4(OD^2-21^2)
# = 729 mm2 (condition 5). fc,90,d = k_mod kc,90 fc,90,k / gamma_M [C2] 6.1.5.
hole = 21.0
A_b = math.pi / 4 * (washer_od**2 - hole**2)          # 729 mm2
fc90d_c24 = C("kmod") * C("kc90") * C("fc90k_C24") / C("gammaM")
sig_b = F_design / A_b                                 # 3.1 N/mm2 at 2250 N
add("WASHER-B", "Washer bearing stress on C24 at 2250 N per screw (37 mm washer)",
    sig_b, fc90d_c24, "N/mm2", sig_b <= fc90d_c24)     # fails -> plate needed
# Plate sized on C24 at the design force: A_req = F / fc,90,d; OD from area.
A_req = F_design / fc90d_c24
od_c24 = math.sqrt(4 * A_req / math.pi + hole**2)
add("PLATE-C24", "Bearing plate OD required on C24 at 2250 N per screw",
    od_c24, 60.0, "mm", od_c24 <= 60.0)
# European hardwood (condition 5). EN 338 does not cover hardwoods; beech
# rho_k = 710 kg/m3 [C3]. fc,90,k scaled with density from C24 (assumption,
# flagged gap): 2.5 x 710/350 = 5.1 N/mm2.
fc90k_beech = C("fc90k_C24") * C("rho_k_beech") / C("rho_k_C24")
fc90d_beech = C("kmod") * C("kc90") * fc90k_beech / C("gammaM")
A_req_hw = F_design / fc90d_beech
od_hw = math.sqrt(4 * A_req_hw / math.pi + hole**2)
add("PLATE-HW", "Bearing plate OD required on European beech at 2250 N per screw",
    od_hw, washer_od, "mm", od_hw <= washer_od)   # standard 37 mm washer suffices

# 4. Holding test (condition 3). 450 N is the weight of about 46 kg, not 10 kg.
F_work = 300.0
F_test = F_work * g("safety_factor_slip")    # 450 N
kg_test = F_test / 9.81                       # 45.9 kg
add("HOLD-KG", "Holding-test hanging load: 450 N as a mass (condition 3)",
    kg_test, 50.0, "kg", kg_test <= 50.0)
mu = g("friction_coefficient_assumed")
F_total = 2 * F_design
add("SLIP-2F", "Slip resistance, two jaw faces vs 450 N holding load",
    2 * mu * F_total, F_test, "N", 2 * mu * F_total >= F_test)
add("SLIP-1F", "Slip resistance, conservative single face vs 450 N",
    mu * F_total, F_test, "N", mu * F_total >= F_test)

# 5. Coach-screw fixing to the bench (condition 7). Two 10 x 100 into the front
# rail (45 mm deep). Withdrawal [C2] 8.7.2: f_ax,k = 0.52 rho_k^0.8 d^-0.5
# l_ef^-0.1; F_ax,Rk = f_ax,k d l_ef; F_ax,Rd = k_mod F_ax,Rk / gamma_M.
dc = let["coach_d"]                           # 10
l_ef = min(let["coach_len"] - carrier_t, let["bench_rail_d"])  # 45 mm in rail
faxk = 0.52 * C("rho_k_C24")**0.8 * dc**-0.5 * l_ef**-0.1
FaxRd = C("kmod") * faxk * dc * l_ef / C("gammaM")
add("COACH-WD", "Coach-screw withdrawal resistance per screw (10x100, C24 rail)",
    FaxRd, F_design, "N", FaxRd >= F_design)
# What limits the force if the timber cannot take it (condition 4): withdrawal.
T_lim = K * FaxRd * d_m
add("CLAMP-LIM", "Handle torque at which coach-screw withdrawal governs",
    T_lim, T_hi, "N m", T_lim < T_hi)
# Lateral [C2] 8.7.1: f_h,k = 0.082(1-0.01d)rho_k; F_v,Rk = f_h,k d t_fix.
fhk = 0.082 * (1 - 0.01 * dc) * C("rho_k_C24")
FvRd = C("kmod") * fhk * dc * l_ef / C("gammaM")
V_demand = F_test + 28.0 * 9.81 / 2          # 450 N + half of vise+work weight
add("COACH-LAT", "Coach-screw lateral resistance per screw vs shear demand",
    FvRd, V_demand, "N", FvRd >= V_demand)
# Edge/end distances the model gives (condition 7): coach screws 25 mm in from
# each carrier end (model.json coach_offset), 450 mm apart.
add("COACH-END", "Coach-screw end distance from carrier end (model.json)",
    let["coach_offset"], 1.5 * dc, "mm", let["coach_offset"] >= 1.5 * dc)

# 6. Jaws in bending, narrow workpiece at mid-span (condition 6). Each carrier
# 50 x 150, C24 [C1]; span = screw centres 360 mm; point load at mid-span =
# total clamp force at the band top of condition 4 (the force the chosen handle
# lets apply), 2 x 7500 N (conservative). fmd = k_mod fmk / gamma_M [C2].
b, h = carrier_t, jaw_h
W = b * h**2 / 6.0; I = b * h**3 / 12.0; L = screw_cd
fmd = C("kmod") * C("fmk_C24") / C("gammaM")
Mmax = 2 * F_hi * L / 4.0
add("JAW-B", "Front/rear carrier bending stress, narrow work at mid-span",
    Mmax / W, fmd, "N/mm2", Mmax / W <= fmd)
defl = 2 * F_hi * L**3 / (48 * C("E0mean") * I)
add("JAW-D", "Front/rear carrier deflection, narrow work at mid-span (L/300)",
    defl, L / 300.0, "mm", defl <= L / 300.0)

# 7. Tipping at the restated overhang limit (condition 2). Pivot: bench front
# edge. Overturning: 450 N holding load at the jaw axis (75 mm below top) plus
# vise+work weight (28 kg) at the 250 mm overhang. Restoring: bench self-weight
# (>= 50 kg, basis) at its centroid 300 mm behind the edge (bench depth 600).
bench_mass = g("bench_mass_min")
M_ot = F_test * 75.0 + 28.0 * 9.81 * overhang
M_res = bench_mass * 9.81 * (let["bench_d"] / 2)
add("TIP-M", "Tipping: overturning vs restoring moment at 250 mm overhang",
    M_ot, M_res, "N mm", M_ot <= M_res)

# 8. Screw-length restatement and overhang check (condition 2).
add("SCREW-L", "Screw length worked from the model stack (condition 2)",
    screw_len, overhang, "mm", screw_len <= overhang)

sha = hashlib.sha256((PACK / "design/parameters.json").read_bytes()).hexdigest()[:12]
out = {"pack": root.get("pack_id", "AC-BP-MV"), "revision": root.get("revision", "A"),
       "parameters_sha256_12": sha, "screw_length_mm": screw_len,
       "clamp_force_band_N": [F_lo, F_hi], "clamp_force_limit_torque_Nm": T_lim,
       "bearing_plate_od_c24_mm": od_c24, "bearing_plate_od_beech_mm": od_hw,
       "holding_test_mass_kg": kg_test, "checks": checks}
print(json.dumps(out, indent=1))
