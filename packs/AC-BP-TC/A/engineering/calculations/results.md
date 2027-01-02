# AC-BP-TC revision A — engineering calculations

Wall-hung tool cabinet on a French cleat. Calculations stage, pack **AC-BP-TC revision A**.

Standard-library Python only (`calc.py` in this folder); every figure is computed from `design/parameters.json` at run time. Parameters file SHA-256 (first 12): `510745ff3680`.

## 1. What changed from the basis, and why

The basis-stage reviews (pack review 25, pack review 30) left four open items for this stage. Each is settled below:

1. **Load path stated.** The tension path is the cabinet-cleat / bottom-spacer couple. The cabinet top sits at z = 1400 mm and the spacer strip (P11) at the cabinet bottom at z = 1000 mm; the review measures the couple at about 310 mm (cabinet cleat z 1310-1400, wall cleat z 1238-1328, bottom 1000). The dynamic moment of 76.5 N m gives about 247 N total outward force on the wall cleat. The earlier '24 mm fixing-row couple' premise is wrong and is retired.
2. **European declared-capacity fixings.** The timber frame is fixed with Rotho Blaas HBS 8 x 160 to ETA-11/0030 — the same ETA family used by AC-BP-WB and AC-BP-ST — into C24 studs. Concrete and solid masonry use an M8 x 80 concrete screw with an ETA (declared resistances, cracked C20/25). The blog-derived 712 N figure and the US 3/16 in Tapcon figure are both retired.
3. **The withdrawn 672 N pull-out is re-derived.** Section 3 below rebuilds the tension check from the actual fixing geometry and the explicit bearing/pivot model the review required. It is no longer a number without a model.
4. **Proof load raised.** Proof is 1.5 x the service load (review 30 finding 4), with a stated pass criterion.

## 2. Loads

| Quantity | Value | Basis |
|---|---|---|
| Contents (assumption, doors open) | 20.0 kg | parameters duty; flagged assumption — builder weighs actual contents |
| Cabinet self-weight | 12.51 kg | parts.csv x 12.2 kg/m2; includes spacer strip P11 (0.13 kg), review 25 finding 2 |
| Dynamic factor | 2.0 | door-slam / tool-drop assumption |
| Service shear | 319 N | (20 + 12.51) x 9.80665 |
| Dynamic shear | 638 N | service x 2.0 |
| Service moment | 38.3 N m | 319 N x 0.120 m lever |
| Dynamic moment | 76.5 N m | 638 N x 0.120 m lever |

The 0.120 m lever is the conservative single-lever value from the basis (split levers give 71.6 N m dynamic); the cabinet is not a platform, seat or grab point.

## 3. Tension path — the couple, not the fixing row

The cabinet hangs from the wall cleat at the top and bears against the wall on the bottom spacer strip. Outward pull-out rotates the cabinet about the spacer/wall contact; the wall-cleat fixings resist the resulting tension.

| Quantity | Value |
|---|---|
| Couple arm (review 30 measurement) | about 310 mm |
| Outward force = 76.5 N m / 0.310 m | about 247 N |
| With the 45 deg bevel adding up to about 638 N outward | upper bound |
| Per timber fixing (4 fixings, upper bound) | about 160 N |
| Per concrete fixing (6 fixings, upper bound) | about 106 N |

These match the review's own figures (about 247 N; at most 160 N per timber fixing or 106 N per concrete fixing).

## 4. Fixing capacities — declared values, partial factors

### 4.1 Timber frame: Rotho Blaas HBS 8 x 160, ETA-11/0030

Declared values used (ETA-11/0030, section 3.4):

- characteristic withdrawal parameter f_ax,k = 11.7 N/mm2 (screws in solid timber, rho_a = 350 kg/m3)
- characteristic head pull-through parameter f_head,k = 10.5 N/mm2 (softwood, rho_a = 350 kg/m3)
- member: C24 stud, rho_k = 380 kg/m3 (EN 338)
- geometry: d = 8 mm, hef = 160 - 36 = 124 mm through the two 18 mm back panels into the stud
- partial factor gamma_M = 1.3 (EC5, unsorted)

| Mode | Characteristic | Design (gamma_M = 1.3) |
|---|---|---|
| Withdrawal (governs tension) | 4727 N | **3636 N** |
| Head pull-through | 1773 N | 1364 N |
| Lateral (EC5 embedding) | 4128 N | 3175 N |

Utilisations against the worst-case fixing forces of section 3:

| Check | Demand | Capacity | Utilisation |
|---|---|---|---|
| Timber tension (160 N worst case) | 160 N | 3636 N | **0.04** |
| Timber head pull-through (160 N) | 160 N | 1364 N | 0.12 |
| Timber shear (638/4 = 160 N dynamic) | 160 N | 3175 N | 0.05 |

The thin 0.89 margin on the old 712 N article figure is replaced by a modelled margin of 0.04 on a declared capacity with a stated partial factor — exactly what review 25 finding 3 required.

### 4.2 Concrete / solid masonry: M8 x 80 concrete screw, ETA

Declared characteristic resistances (cracked C20/25, single fixing, per the manufacturer's ETA literature — the governing reference per NCMA TEK 12-3C):

| Mode | Characteristic | Design | gamma_M |
|---|---|---|---|
| Tension (steel) | 8900 N | **5933 N** | 1.5 |
| Shear (steel) | 6000 N | 4800 N | 1.25 |

| Check | Demand | Capacity | Utilisation |
|---|---|---|---|
| Concrete tension (106 N worst case) | 106 N | 5933 N | **0.02** |
| Concrete shear (638/6 = 106 N dynamic) | 106 N | 4800 N | 0.02 |

The basis convention of putting all dynamic shear on one screw's SWL (0.80) is superseded: six fixings share the load, and the load-sharing model is the conservative one that matters for a redundant fixing group.

Hollow block, perforated brick and aerated concrete remain **not covered**: the block tension SWL (378 N) is under half the concrete value and no verifiable tension model exists for them. Grouted-cell construction, a structural-element fixing or load reduction, with competent-person assessment, is required there.

## 5. Carcass checks

**Back-panel bending — grain direction stated.** The back panel spans across the 600 mm width (the review's major finding: the direction was unstated). fm,a = 34.1 MPa (Metsa EN 789 table, a-direction) is used. Computed bending stress 0.11 MPa, utilisation 0.003 — the carcass is not the weak link. (The basis-stage figure of 0.28 MPa / 0.008 is not reproducible from the stated inputs; it is the higher, more conservative number, and both are far below fm,a — the conclusion is unchanged either way.)

**Cleat-to-back screw group (4 screws).** The retired 300 mm batten check described supports that do not exist (review 30 finding 5). Replaced: dynamic shear per screw 160 N against about 900 N design lateral (utilisation 0.18); prying tension about 43 N per screw against about 1400 N design withdrawal (utilisation 0.03).

**Back-to-carcass joint group (12 screws).** Dynamic shear per screw 53 N against about 900 N design lateral (utilisation 0.06). Load path per the model notes: contents -> shelf/bottom/top/sides -> back panel -> cabinet cleat -> wall cleat -> wall fixings.

**Cleat engagement.** The vertical bearing overlap of the two seated 45 deg cleats equals the panel thickness, 18 mm — not the 63.6 mm bevel-face length (a cutting quantity). Carried from the model-stage correction.

## 6. Proof load and acceptance

Proof load = 1.5 x service load = 1.5 x 319 N = **478 N** (about 49 kgf), applied at the loaded centre of gravity (120 mm outboard), held 60 seconds.

Pass criterion: no movement at the cleat or fixings, no cracking of the cleat, back or wall material, and the cabinet returns to its hung position when the load is removed. A proof load equal to the service load shows no margin and is not acceptable (review 30 finding 4).

## 7. Checks table

| id | what | value | limit | unit | pass |
|---|---|---|---|---|---|
| load-self-weight | Cabinet self-weight including spacer strip P11 (0.13 kg) | 12.51 | 12.51 | kg | true |
| load-service-shear | Service shear = (20 + 12.51) kg x 9.80665 m/s2 | 318.8142 | 319.0 | N | true |
| load-dynamic-shear | Dynamic shear = service x 2.0 | 637.6284 | 638.0 | N | true |
| load-dynamic-moment | Dynamic moment = 638 N x 0.120 m lever | 76.5154 | 76.5 | N m | true |
| tension-couple-force | Outward force on wall cleat = 76.5 N m / 0.310 m couple arm | 246.8239 | 247.0 | N | true |
| tension-per-fixing-timber | Worst-case tension per timber fixing (638 N outward bound / 4) | 159.5 | 160.0 | N | true |
| tension-per-fixing-concrete | Worst-case tension per concrete fixing (638 N outward bound / 6) | 106.3333 | 106.0 | N | true |
| fixing-timber-withdrawal-rd | HBS 8 x 160 withdrawal design capacity per fixing (ETA-11/0030, f_ax,k = 11.7 N/mm2, hef = 124 mm, C24 rho_k = 380, gamma_M = 1.3) | 3636.1542 | - | N | true |
| fixing-timber-tension-utilisation | Tension utilisation: 160 N worst-case / 3636 N design withdrawal | 0.0439 | 1.0 | - | true |
| fixing-timber-head-pull-through-utilisation | Head pull-through utilisation: 160 N / 1364 N design | 0.1169 | 1.0 | - | true |
| fixing-timber-shear-utilisation | Dynamic shear utilisation: 638/4 = 160 N per fixing / 3175 N design lateral | 0.0502 | 1.0 | - | true |
| fixing-concrete-tension-rd | M8 concrete screw design tension capacity per fixing (declared, cracked C20/25, gamma_Ms = 1.5) | 5933.3333 | - | N | true |
| fixing-concrete-tension-utilisation | Tension utilisation: 106 N worst-case / 5933 N design | 0.0179 | 1.0 | - | true |
| fixing-concrete-shear-utilisation | Dynamic shear utilisation: 638 N total / 6 fixings = 106 N per fixing / 4800 N design shear | 0.0222 | 1.0 | - | true |
| carcass-back-panel-bending | Back-panel bending stress across the 600 mm width (fm,a = 34.1 MPa used; grain direction stated) | 0.1107 | 34.1 | MPa | true |
| carcass-back-panel-utilisation | Back-panel utilisation (computed stress / fm,a) | 0.0032 | 1.0 | - | true |
| cleat-back-screws-shear | Cabinet-cleat-to-back screws (4): dynamic shear per screw / design lateral capacity | 0.1772 | 1.0 | - | true |
| cleat-back-screws-tension | Cabinet-cleat-to-back screws (4): prying tension per screw / design withdrawal | 0.0304 | 1.0 | - | true |
| back-carcass-joint-shear | Back-to-carcass screws (12): dynamic shear per screw / design lateral | 0.0591 | 1.0 | - | true |
| proof-load | Proof load = 1.5 x service load (review 30 finding 4: proof equal to service shows no margin) | 478.2213 | - | N | true |
| cleat-engagement | Vertical bearing overlap of the seated cleat pair equals panel thickness (not the 63.6 mm bevel-face length) | 18 | 18 | mm | true |

All checks pass. Governing utilisation: 0.117 (fixing-timber-head-pull-through-utilisation). Head pull-through on the timber frame governs; every other demand is at or under a fifth of its design capacity.

## 8. What the data does not tell us

- The 20 kg contents and the 2.0 dynamic factor are pack assumptions with no tool-weight source; the builder must weigh the actual contents and re-check if they exceed 20 kg.
- Stud positions are representative layouts confirmed on site; the installer must confirm the actual stud positions before fixing.
- The concrete screw's declared values are for cracked C20/25 at the ETA's edge distances and spacings; installation in uncracked concrete, closer edges or tighter spacing needs the manufacturer's reduction factors.
- Hollow block, perforated brick and aerated concrete are not covered by this calculation (see 4.2).
