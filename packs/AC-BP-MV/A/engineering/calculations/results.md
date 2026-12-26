# AC-BP-MV revision A — Moxon vise: calculations results

Python 3 stdlib only; no accalc (condition 1). Run: `python3 engineering/calculations/calc.py`.
Reads `design/parameters.json` + `design/model.json`. Units mm, N, kg throughout (condition 8).
EN 338 cited under its own key [C1] (condition 8). EN 1995-1-1 under [C2].

## Geometry (from model.json, condition 2)

Screw length worked from the stack, not the basis's 530 mm:
rear jaw 50 + opening 100 + front jaw 50 + washer 3 + handle nut 16 + protrusion 30 = 249 mm.
Cut from 250 mm stock. Overhang limit restated: nothing projects > 250 mm past the bench
front edge, hardware included; screw tips stand 249 mm out at every opening. ✓

## 1. Clamp force the user can apply (condition 4)

T = K F d, K = 0.20 (dry plain steel). Design handle: 60 N on a 150 mm tommy bar = 9 N m.
F = 9 / (0.20 × 0.020) = 2250 N per screw. A short hand bar lets a user apply 10–30 N m
(2500–7500 N per screw); published handwheel limits are 26–58 N m. The timber, not the
steel, limits the force: coach-screw withdrawal governs at 13.5 N m (check COACH-WD).

## 2. Screw tensile stress (condition 4)

A_s = π/4 × 20² = 314 mm². At band top 30 N m (7500 N): σ = 7500/314 = 23.9 N/mm²
≪ class 8.8 yield 640 N/mm² [C4]. The screws are never the limit.

## 3. Washer bearing on the jaw (condition 5)

Bearing area = π/4 × (37² − 21²) = 729 mm² (condition 5; the basis's 763 is wrong).
fc,90,d = k_mod × kc,90 × fc,90,k / γ_M = 0.8 × 1.0 × 2.5 / 1.3 = 1.54 N/mm² (C24, [C1][C2]).
At 2250 N per screw: σ = 2250/729 = 3.09 N/mm² > 1.54 N/mm². **The 37 mm washer fails
on C24.** A bearing plate is needed:
- C24: OD ≥ 48 mm (A_req = 2250/1.54 = 1464 mm² → OD = √(4×1464/π + 21²) = 48 mm).
- European beech: fc,90,k scaled with density from C24 (assumption, flagged gap):
  2.5 × 710/350 = 5.1 N/mm²; fc,90,d = 3.1 N/mm²; A_req = 726 mm² → OD ≥ 37 mm.
  The standard 37 mm washer suffices on beech.

## 4. Holding test (condition 3)

The basis's "49 N per kilogram" is wrong: 10 kg = 98 N. The 450 N the vise must resist
is the weight of about 46 kg (450/9.81 = 45.9 kg). State the test as a 46 kg hanging
load, or a lever with the mass and arm that give 450 N.

## 5. Coach-screw fixing (condition 7)

Two 10 × 100 coach screws into the bench's front rail (45 mm deep), 25 mm in from each
carrier end (model.json coach_offset), 450 mm apart.

Withdrawal [C2] 8.7.2: f_ax,k = 0.52 ρ_k^0.8 d^−0.5 l_ef^−0.1
= 0.52 × 350^0.8 × 10^−0.5 × 45^−0.1 = 12.2 N/mm².
F_ax,Rk = f_ax,k × d × l_ef = 12.2 × 10 × 45 = 5484 N.
F_ax,Rd = k_mod × F_ax,Rk / γ_M = 0.8 × 5484 / 1.3 = 3375 N ≥ 2250 N. ✓

Lateral [C2] 8.7.1: f_h,k = 0.082(1 − 0.01d)ρ_k = 0.082 × 0.9 × 350 = 25.8 N/mm².
F_v,Rd = k_mod × f_h,k × d × t_fix / γ_M = 0.8 × 25.8 × 10 × 45 / 1.3 = 7153 N ≥ 587 N. ✓

Edge/end distances the model gives: 25 mm end distance, 450 mm apart. ✓

## 6. Jaws in bending (condition 6)

Each carrier 50 × 150 mm, C24 [C1]; span = screw centres 360 mm; point load at mid-span
= the force the chosen handle lets apply, total 2 × 7500 N (conservative, band top).
f_md = k_mod × f_mk / γ_M = 0.8 × 24 / 1.3 = 14.8 N/mm².
W = 50 × 150²/6 = 187500 mm³; I = 50 × 150³/12 = 1.406 × 10⁷ mm⁴.
σ = M/W = (2 × 7500 × 360/4) / 187500 = 7.2 N/mm² ≤ 14.8. ✓
δ = FL³/(48EI) = 15000 × 360³/(48 × 11000 × 1.406 × 10⁷) = 0.094 mm ≤ 1.2 mm. ✓

## 7. Tipping (condition 2)

Pivot: bench front edge. Overturning: 450 N holding load at jaw axis (75 mm below top)
+ vise+work weight 28 kg at 250 mm overhang = 450×75 + 28×9.81×250 = 102420 N mm.
Restoring: bench self-weight ≥ 50 kg at centroid 300 mm behind edge = 50×9.81×300
= 147150 N mm. 102420 ≤ 147150. ✓

## Check summary

| ID | What | Value | Limit | Unit | Pass |
|---|---|---|---|---|---|
| CLAMP-F | Clamp force per screw at design torque | 2250 | 6000 | N | ✓ |
| SCREW-T | Screw tensile stress at band top 30 N m | 23.9 | 640 | N/mm² | ✓ |
| WASHER-B | Washer bearing stress on C24 at 2250 N | 3.09 | 1.54 | N/mm² | ✗ |
| PLATE-C24 | Bearing plate OD required on C24 | 48 | 60 | mm | ✓ |
| PLATE-HW | Bearing plate OD required on beech | 36.9 | 37 | mm | ✓ |
| HOLD-KG | Holding-test hanging load as mass | 45.9 | 50 | kg | ✓ |
| SLIP-2F | Slip resistance, two faces vs 450 N | 2700 | 450 | N | ✓ |
| SLIP-1F | Slip resistance, single face vs 450 N | 1350 | 450 | N | ✓ |
| COACH-WD | Coach-screw withdrawal resistance | 3375 | 2250 | N | ✓ |
| CLAMP-LIM | Torque at which withdrawal governs | 13.5 | 30 | N m | ✓ |
| COACH-LAT | Coach-screw lateral resistance | 7153 | 587 | N | ✓ |
| COACH-END | Coach-screw end distance | 25 | 15 | mm | ✓ |
| JAW-B | Carrier bending stress, narrow work | 7.2 | 14.8 | N/mm² | ✓ |
| JAW-D | Carrier deflection, narrow work | 0.094 | 1.2 | mm | ✓ |
| TIP-M | Tipping: overturning vs restoring | 102420 | 147150 | N mm | ✓ |
| SCREW-L | Screw length from model stack | 249 | 250 | mm | ✓ |

**One failure: WASHER-B.** The 37 mm ISO 7089 washer is undersized on C24; a bearing
plate of ≥ 48 mm OD is required. On European beech the standard washer suffices.
The coach-screw withdrawal limits the handle torque to 13.5 N m — the timber, not the
steel, governs the clamp force.
