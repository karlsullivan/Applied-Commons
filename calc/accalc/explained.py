# SPDX-License-Identifier: GPL-3.0-or-later
"""Each method in engineering terms: a readable title, its equations and a worked example.

The example is executable: tests/test_methods.py calls the method with ``call`` and checks it
returns ``result`` (``key`` picks a dict entry or tuple item). The function name stays the
method's identifier; the title is how a page names it.
"""
from .method import METHODS

C24_FM = {"fmk": 24.0}
C24_FC = {"fc0k": 21.0, "E005": 7400.0}
SQUARE = [[0, 0], [0, 100], [100, 0], [100, 100]]

EXPLAINED = {
    # ---- timber
    "timber.kmod": dict(
        title="Modification factor for load duration and moisture, k_mod",
        equations=["k_mod from EN 1995-1-1 Table 3.1, by service class and load-duration class"],
        call=dict(service_class=2, duration="short"), result=0.9,
        working="Service class 2, short-term action: Table 3.1 gives k_mod = 0.9."),
    "timber.kh": dict(
        title="Depth factor for bending and tension, k_h",
        equations=["k_h = min((150 / h)^0.2, 1.3) for h < 150 mm", "k_h = 1 for h >= 150 mm"],
        call=dict(h=95), result=1.0957,
        working="h = 95 mm: k_h = (150 / 95)^0.2 = 1.0957."),
    "timber.fm_d": dict(
        title="Design bending strength, f_m,d",
        equations=["f_m,d = k_mod k_h f_m,k / gamma_M"],
        call=dict(grade=C24_FM, k_mod=0.9, h=95), result=18.205,
        working="C24 (f_m,k = 24 N/mm2), 45 x 95 mm on edge, k_mod = 0.9, gamma_M = 1.3: "
                "k_h = 1.0957, so f_m,d = 0.9 x 1.0957 x 24 / 1.3 = 18.20 N/mm2."),
    "timber.rect": dict(
        title="Section properties of a rectangle",
        equations=["A = b h", "W = b h^2 / 6", "I = b h^3 / 12", "i = h / sqrt(12)"],
        call=dict(b=45, h=95), key="W", result=67687.5,
        working="45 x 95 mm bent about its 45 mm axis: A = 4275 mm2, W = 45 x 95^2 / 6 = 67 688 mm3, "
                "I = 45 x 95^3 / 12 = 3 215 156 mm4, i = 95 / sqrt(12) = 27.42 mm."),
    "timber.shear_stress": dict(
        title="Design shear stress in a rectangular section",
        equations=["tau_d = 1.5 V_d / (k_cr b h)"],
        call=dict(V=1000, b=45, h=95), result=0.52370,
        working="V_d = 1000 N on 45 x 95 mm, k_cr = 0.67: tau_d = 1.5 x 1000 / (0.67 x 45 x 95) = 0.524 N/mm2."),
    "timber.kc": dict(
        title="Column buckling factor, k_c",
        equations=["lambda_rel = (L / i) / pi x sqrt(f_c,0,k / E_0,05)",
                   "k = 0.5 (1 + beta_c (lambda_rel - 0.3) + lambda_rel^2)",
                   "k_c = min(1, 1 / (k + sqrt(k^2 - lambda_rel^2)))"],
        call=dict(length=2000, i=12.9904, grade=C24_FC), result=0.13605,
        working="C24 45 x 95 mm, 2000 mm buckling length about the thin axis: i = 45 / sqrt(12) = 12.99 mm, "
                "lambda = 153.96, lambda_rel = 2.611, k = 4.139, k_c = 1 / (4.139 + sqrt(4.139^2 - 2.611^2)) = 0.136."),
    "timber.compression_bending": dict(
        title="Combined axial compression and bending",
        equations=["sigma_c,0,d / (k_c f_c,0,d) + sigma_m,d / f_m,d <= 1"],
        call=dict(sig_c=2, k_c=0.5, fc0d=10, sig_m=5, fmd=15), result=0.73333,
        working="sigma_c = 2 N/mm2, k_c = 0.5, f_c,0,d = 10 N/mm2, sigma_m = 5 N/mm2, f_m,d = 15 N/mm2: "
                "2 / (0.5 x 10) + 5 / 15 = 0.400 + 0.333 = 0.733, so the member passes."),
    "timber.simple_beam": dict(
        title="Simply supported beam: midspan moment and deflection",
        equations=["M = Q L / 8 (uniform load Q); M = P L / 4 (midspan point load P)",
                   "w = 5 Q L^3 / (384 E I); w = P L^3 / (48 E I)"],
        call=dict(L=2000, E=11000, I=3215156.25, Q=1000, P=500), key="w_udl", result=2.94533,
        working="2000 mm span, 45 x 95 mm C24 on edge (E = 11 000 N/mm2, I = 3 215 156 mm4), Q = 1000 N: "
                "M = 1000 x 2000 / 8 = 250 000 Nmm; w = 5 x 1000 x 2000^3 / (384 x 11 000 x 3 215 156) = 2.95 mm."),
    "timber.final_deflection": dict(
        title="Final deflection including creep",
        equations=["w_fin = w_inst (1 + psi_2 k_def)"],
        call=dict(w_inst=4.0, kdef=0.8, psi2=0.8), result=6.56,
        working="w_inst = 4.0 mm, service class 2 (k_def = 0.8), psi_2 = 0.8: w_fin = 4.0 x (1 + 0.8 x 0.8) = 6.56 mm."),
    # ---- fasteners
    "fasteners.embedding_nail": dict(
        title="Embedment strength for nails and small screws",
        equations=["f_h,k = 0.082 (1 - 0.01 d) rho_k (predrilled)",
                   "f_h,k = 0.082 rho_k d^-0.3 (not predrilled)"],
        call=dict(d=4.0, rho_k=350), result=27.552,
        working="4.0 mm effective diameter in C24 (rho_k = 350 kg/m3), predrilled: "
                "f_h,k = 0.082 x 0.96 x 350 = 27.55 N/mm2."),
    "fasteners.embedding_bolt": dict(
        title="Embedment strength for bolts at an angle to the grain",
        equations=["f_h,0,k = 0.082 (1 - 0.01 d) rho_k", "k_90 = 1.35 + 0.015 d (softwood)",
                   "f_h,alpha,k = f_h,0,k / (k_90 sin^2 alpha + cos^2 alpha)"],
        call=dict(d=12, rho_k=350, alpha=90), result=16.5072,
        working="12 mm bolt across the grain in C24: f_h,0,k = 0.082 x 0.88 x 350 = 25.26 N/mm2, "
                "k_90 = 1.35 + 0.18 = 1.53, f_h,90,k = 25.26 / 1.53 = 16.51 N/mm2."),
    "fasteners.yield_moment": dict(
        title="Fastener yield moment",
        equations=["M_y,Rk = 0.3 f_u d^2.6"],
        call=dict(d=4.0, fu=500), result=5513.7,
        working="4.0 mm effective diameter, f_u = 500 N/mm2: M_y,Rk = 0.3 x 500 x 4.0^2.6 = 5514 Nmm."),
    "fasteners.johansen_timber": dict(
        title="Lateral capacity of a fastener in timber (Johansen equations)",
        equations=["(a) f_h,1,k t1 d",
                   "(b) f_h,2,k t2 d",
                   "(c) f_h,1,k t1 d / (1 + beta) x [sqrt(beta + 2 beta^2 (1 + t2/t1 + (t2/t1)^2) "
                   "+ beta^3 (t2/t1)^2) - beta (1 + t2/t1)] + F_ax,Rk / 4",
                   "(d) 1.05 f_h,1,k t1 d / (2 + beta) x [sqrt(2 beta (1 + beta) + 4 beta (2 + beta) M_y,Rk "
                   "/ (f_h,1,k d t1^2)) - beta] + F_ax,Rk / 4",
                   "(e) 1.05 f_h,1,k t2 d / (1 + 2 beta) x [sqrt(2 beta^2 (1 + beta) + 4 beta (1 + 2 beta) "
                   "M_y,Rk / (f_h,1,k d t2^2)) - beta] + F_ax,Rk / 4",
                   "(f) 1.15 sqrt(2 beta / (1 + beta)) x sqrt(2 M_y,Rk f_h,1,k d) + F_ax,Rk / 4",
                   "F_v,Rk = the least of (a) to (f); beta = f_h,2,k / f_h,1,k; the rope-effect term "
                   "F_ax,Rk / 4 is limited to a share of the Johansen part (8.2.2(2))"],
        call=dict(t1=45, t2=45, d=4.0, fh1=27.552, my=5513.7), key=0, result=1267.78,
        working="6 mm screw (effective diameter 4.0 mm) through 45 mm into 45 mm C24, predrilled, no rope "
                "effect: f_h = 27.55 N/mm2, M_y = 5514 Nmm, beta = 1. (a) = (b) = 4959 N, (c) = 2054 N, "
                "(d) = (e) = 1862 N, (f) = 1.15 x sqrt(2 x 5514 x 27.55 x 4.0) = 1268 N, so mode (f) "
                "governs: F_v,Rk = 1268 N."),
    "fasteners.design": dict(
        title="Design resistance from a characteristic value",
        equations=["R_d = k_mod R_k / gamma_M"],
        call=dict(rk=1267.78, k_mod=0.9), result=877.69,
        working="R_k = 1268 N, k_mod = 0.9, gamma_M = 1.3 for connections: R_d = 0.9 x 1268 / 1.3 = 877.7 N."),
    "fasteners.steel_plate": dict(
        title="Lateral capacity of a steel-plate-to-timber fastener",
        equations=["thin plate (t <= 0.5 d): min(0.4 f_h,k t1 d; 1.15 sqrt(2 M_y,Rk f_h,k d) + F_ax,Rk / 4)",
                   "thick plate (t >= d): min(f_h,k t1 d; f_h,k t1 d [sqrt(2 + 4 M_y,Rk / (f_h,k d t1^2)) - 1] "
                   "+ F_ax,Rk / 4; 2.3 sqrt(M_y,Rk f_h,k d) + F_ax,Rk / 4)",
                   "linear between the thin and thick values for 0.5 d < t < d"],
        call=dict(t_steel=2, t1=45, d=5, fh1=27.265, my=5400), key=0, result=1395.40,
        working="5 mm screw through a 2 mm plate (thin: t <= 0.5 d) into 45 mm C24: f_h = 27.27 N/mm2, "
                "M_y = 5400 Nmm. (a) = 0.4 x 27.27 x 45 x 5 = 2454 N, (b) = 1.15 x sqrt(2 x 5400 x 27.27 x 5) "
                "= 1395 N, so (b) governs."),
    "fasteners.screw_withdrawal": dict(
        title="Withdrawal capacity of a screw (EN 1995-1-1 formula)",
        equations=["f_ax,k = 0.52 d^-0.5 l_ef^-0.1 rho_k^0.8",
                   "F_ax,alpha,Rk = n_ef k_d f_ax,k d l_ef / (1.2 cos^2 alpha + sin^2 alpha), k_d = min(d / 8, 1)"],
        call=dict(d=6, lef=40, rho_k=350), key="FaxRk", result=2865.82,
        working="6 mm screw, 40 mm of thread in C24, axis across the grain: "
                "f_ax,k = 0.52 x 6^-0.5 x 40^-0.1 x 350^0.8 = 15.92 N/mm2, k_d = 0.75, "
                "F_ax,Rk = 0.75 x 15.92 x 6 x 40 = 2866 N."),
    "fasteners.screw_axial_eta": dict(
        title="Axial capacity of a screw from its ETA",
        equations=["F_ax,Rk = f_ax,k d l_ef (rho_k / rho_a)^0.8, l_ef no more than the thread length",
                   "F_head,Rk = f_head,k d_h^2 (rho_k / rho_a)^0.8",
                   "F_ax,Rd = min(k_mod F_ax,Rk / gamma_M; k_mod F_head,Rk / gamma_M; f_tens,k / gamma_M2)"],
        call=dict(d=5, lef=40, b=35, rho_k=350, fax_k=11.7, rho_a=350, ftens=7900, k_mod=0.9,
                  dk=10, fhead_k=10.5, head_rho_k=350), key="FaxRd", result=726.923,
        working="5 x 70 mm screw with 35 mm of thread, illustrative ETA values f_ax,k = 11.7 N/mm2, "
                "f_head,k = 10.5 N/mm2, d_h = 10 mm, f_tens,k = 7900 N, in C24 (rho_k = rho_a = 350 kg/m3), "
                "k_mod = 0.9: F_ax,Rk = 11.7 x 5 x 35 = 2048 N; F_head,Rk = 10.5 x 10^2 = 1050 N; "
                "tension 7900 / 1.25 = 6320 N. Head pull-through governs: 0.9 x 1050 / 1.3 = 727 N."),
    "fasteners.washer_bearing": dict(
        title="Bearing capacity of a washer",
        equations=["F_ax,Rk = 3 f_c,90,k pi (d_w^2 - d_hole^2) / 4"],
        call=dict(fc90k=2.2, washer_d=40, hole_d=13), result=7417.8,
        working="40 mm washer over a 13 mm hole on C18 (f_c,90,k = 2.2 N/mm2): "
                "3 x 2.2 x pi / 4 x (40^2 - 13^2) = 7418 N."),
    "fasteners.splitting": dict(
        title="Splitting capacity under a force across the grain",
        equations=["F_90,Rk = 14 b w sqrt(h_e / (1 - h_e / h)), w = 1"],
        call=dict(b=45, h=45, he=22.5), result=4226.2,
        working="45 x 45 mm member loaded at mid-depth (h_e = 22.5 mm): "
                "14 x 45 x sqrt(22.5 / (1 - 0.5)) = 14 x 45 x sqrt(45) = 4226 N."),
    "fasteners.k_ser": dict(
        title="Slip modulus of a fastener",
        equations=["K_ser = rho_m^1.5 d / 23 (dowels, bolts, screws, predrilled nails)",
                   "K_ser = rho_m^1.5 d^0.8 / 30 (nails not predrilled)",
                   "doubled for steel to timber"],
        call=dict(rho_m=420, d=5), result=1871.2,
        working="5 mm screw in C24 (rho_m = 420 kg/m3): K_ser = 420^1.5 x 5 / 23 = 1871 N/mm per shear plane."),
    "fasteners.group_force": dict(
        title="Largest fastener force in a group under moment and shear",
        equations=["F_max = M r_max / sum(r^2) + V / n"],
        call=dict(points=SQUARE, moment=1e5, shear=1000), result=603.553,
        working="Four screws on a 100 mm square, M = 100 000 Nmm about the centroid, V = 1000 N: "
                "r_max = 70.7 mm, sum(r^2) = 20 000 mm2, F_max = 100 000 x 70.7 / 20 000 + 1000 / 4 = 603.6 N."),
    "fasteners.centroid": dict(
        title="Centroid of a fastener group",
        equations=["y_c = sum(y) / n", "z_c = sum(z) / n"],
        call=dict(points=SQUARE), key=0, result=50.0,
        working="Four screws on a 100 mm square from (0, 0) to (100, 100): centroid (50, 50) mm."),
    # ---- wind
    "wind.peak_pressure": dict(
        title="Peak velocity pressure, q_p(z)",
        equations=["k_r = 0.19 (z_0 / 0.05)^0.07", "v_m(z) = k_r ln(z / z_0) c_0 v_b",
                   "I_v(z) = k_I / (c_0 ln(z / z_0))", "q_p(z) = (1 + 7 I_v(z)) x 0.5 rho v_m(z)^2",
                   "z is taken as at least z_min of the terrain category"],
        call=dict(vb=25, cat="II", z=10), key=0, result=918.95,
        working="v_b = 25 m/s, terrain II (z_0 = 0.05 m), z = 10 m: k_r = 0.19, "
                "v_m = 0.19 x ln(200) x 25 = 25.17 m/s, I_v = 1 / ln(200) = 0.189, "
                "q_p = (1 + 7 x 0.189) x 0.5 x 1.25 x 25.17^2 = 919 Pa. EN 1991-1-4 Figure 4.2 gives "
                "c_e(10 m) of about 2.35 for terrain II: 2.35 x 0.5 x 1.25 x 25^2 = 918 Pa."),
    "wind.monopitch_cpe": dict(
        title="External pressure coefficient on a monopitch roof",
        equations=["c_pe,10 = c_5 + (alpha - 5) / 10 x (c_15 - c_5), from the 5 and 15 degree rows "
                   "of EN 1991-1-4 Tables 7.3a and 7.3b"],
        call=dict(pitch=10, theta="180", zone="F"), result=-2.4,
        working="10 degree pitch, wind onto the low eave (theta = 180 degrees), zone F: "
                "halfway between -2.3 (5 degrees) and -2.5 (15 degrees), c_pe,10 = -2.4."),
    "wind.wall_cpe": dict(
        title="External pressure coefficients on walls",
        equations=["c_pe,10 for zones D (windward) and E (leeward) from EN 1991-1-4 Table 7.1, "
                   "linear in h/d between 0.25, 1 and 5"],
        call=dict(h=2, d=1), key=1, result=-0.55,
        working="h = 2 m, d = 1 m (h/d = 2): between h/d = 1 (D +0.8, E -0.5) and h/d = 5 (D +0.8, E -0.7), "
                "D = +0.8 and E = -0.5 - 0.25 x 0.2 = -0.55."),
    # ---- statics and report
    "statics.tipping_force": dict(
        title="Horizontal force that tips a free-standing object",
        equations=["H = W a / h"],
        call=dict(weight=500, lever=300, height=1500), result=100.0,
        working="W = 500 N, centre of mass 300 mm in from the tipping edge, force applied 1500 mm up: "
                "H = 500 x 300 / 1500 = 100 N."),
    "statics.two_support_shares": dict(
        title="Shares of a uniform load on two supports (lever rule)",
        equations=["R_2 / Q = ((x_a + x_b) / 2 - x_1) / (x_2 - x_1)", "R_1 / Q = 1 - R_2 / Q"],
        call=dict(xa=0, xb=1000, x1=0, x2=2000), key=0, result=0.75,
        working="A uniform load over 0 to 1000 mm on supports at 0 and 2000 mm acts at 500 mm: "
                "R_2 / Q = 500 / 2000 = 0.25, R_1 / Q = 0.75."),
    "report.check": dict(
        title="Design check record: effect against resistance",
        equations=["utilisation = E_d / R_d; the check passes when it is at most 1"],
        call=dict(cid="B1", title="bending", action=9.0, resistance=18.0, unit="N/mm2"),
        key="utilisation", result=0.5,
        working="Bending stress 9.0 N/mm2 against a design strength of 18.0 N/mm2: utilisation 0.50, passes."),
    # ---- aquaculture and aquaponics (reference unit: FAO TP589's 1,000 L media-bed unit, about 150 g of feed a day)
    "aquaculture.circulation_flow": dict(
        title="Recirculation flow from the daily feed",
        equations=["Q = 42 F to 84 F", "Q in L/min, F in kg of feed a day"],
        call=dict(feed=0.15), key=1, result=12.6,
        working="150 g of feed a day: 42 x 0.15 = 6.3 to 84 x 0.15 = 12.6 L/min, 380 to 760 L/h."),
    "aquaculture.blown_air": dict(
        title="Air supply for blown-air aeration",
        equations=["Q_air = 187 F (blown air)", "Q_air = 249 F (airlift systems)", "Q_air in L/min, F in kg of feed a day"],
        call=dict(feed=0.15), result=28.05,
        working="150 g of feed a day: 187 x 0.15 = 28 L/min of air. FAO TP589 asks 5 to 8 L/min per m3 of water "
                "for its 1,000 L unit (AC finding 1047): the commercial rule is three to five times that."),
    "aquaculture.biofilter_media": dict(
        title="Biofilter media volume from the daily feed",
        equations=["V = s F / L", "L = 8 to 16 kg/m3/day (moving bed); 16 to 32 (fluidised sand, floating bead)"],
        call=dict(feed=0.15, kind="moving bed", safety=1.5), key=1, result=0.028125,
        working="150 g a day in a moving bed reactor with a safety factor of 1.5: 1.5 x 0.15 / 16 = 0.014 m3 "
                "to 1.5 x 0.15 / 8 = 0.028 m3, so 14 to 28 L of media."),
    "aquaculture.plant_area": dict(
        title="Plant growing area from the daily feed (feeding-rate ratio)",
        equations=["A = 1000 F / R", "R = 60 to 100 g/m2/day (raft); 15 to 25 (gravel or NFT)"],
        call=dict(feed=0.15, kind="gravel or nft"), key=0, result=6.0,
        working="150 g a day on gravel or NFT: 150 / 25 = 6 m2 to 150 / 15 = 10 m2; as raft, 1.5 to 2.5 m2. "
                "FAO TP589's unit puts the same feed on 3 m2 of media bed (50 g/m2/day, AC finding 939)."),
    "aquaculture.settling_volume": dict(
        title="Settling-basin volume from the flow",
        equations=["V = Q t_r", "t_r = 15 to 30 min"],
        call=dict(flow=12.6), key=1, result=378.0,
        working="12.6 L/min held 15 to 30 minutes: 189 to 378 L, at least 1.2 m deep."),
    "aquaculture.do_saturation": dict(
        title="Dissolved-oxygen saturation in fresh water",
        equations=["C_s = C_1 + (C_2 - C_1) (T - T_1) / (T_2 - T_1)",
                   "T_1, C_1 and T_2, C_2 the rows of SRAC 452 Table 1 either side of T"],
        call=dict(t=25), result=8.12,
        working="25 C lies between 24 C (8.25 mg/L) and 26 C (7.99 mg/L): 8.12 mg/L."),
    "aquaculture.oxygen_reserve": dict(
        title="Time to oxygen stress after aeration stops",
        equations=["t = 60 V (C_0 - C_min) / (1000 B r)",
                   "t in minutes, V in L, C in mg/L, B in kg of fish, r in g O2 per kg per hour"],
        call=dict(volume=1000, biomass=20, uptake=0.582, do_start=7.99, do_limit=3.0), result=25.7216,
        working="1,000 L at 26 C, saturated (7.99 mg/L), 20 kg of fish at SRAC 452's implied 0.582 g/kg/h: "
                "60 x 1000 x (7.99 - 3) / (1000 x 20 x 0.582) = 26 minutes to 3 mg/L. With 5 kg of fish, 103 minutes."),
    "aquaculture.backup_battery": dict(
        title="Battery for backup aeration",
        equations=["E = P t / (DoD eta)", "C = E / U"],
        call=dict(load=5, hours=72, dod=0.5, efficiency=0.9), key="Wh", result=800.0,
        working="A 5 W air pump for 72 hours from a lead-acid battery used to half its capacity, 90 percent "
                "battery-to-pump efficiency: 5 x 72 / (0.5 x 0.9) = 800 Wh, 67 Ah at 12 V."),
    "aquaculture.heat_loss": dict(
        title="Heat loss from a fish tank",
        equations=["Q = UA (T_w - T_a) + m_e h_fg / 86400", "h_fg = 2.45 MJ/kg"],
        call=dict(ua=5, t_water=24, t_air=4, evaporation=10), result=383.565,
        working="A 1,000 L tank with 7.5 m2 of surface under 50 mm of insulation (lambda 0.035 W/mK, U about "
                "0.63 W/m2K): UA about 5 W/K. Water at 24 C in air at 4 C: 5 x 20 = 100 W through the walls; "
                "10 kg a day evaporated (1 percent of the volume) takes 10 x 2.45 MJ / 86 400 s = 284 W. "
                "384 W in all, 9.2 kWh a day."),
    "aquaculture.bicarbonate_dose": dict(
        title="Sodium bicarbonate dose from the daily feed",
        equations=["m = 0.17 F to 0.20 F"],
        call=dict(feed=0.15), key=1, result=0.03,
        working="150 g of feed a day: 0.17 x 150 = 26 g to 0.20 x 150 = 30 g of sodium bicarbonate a day."),
}

for _name, _x in EXPLAINED.items():
    METHODS[_name].method.update(
        title=_x["title"], equations=list(_x["equations"]),
        example={"call": _x["call"], "key": _x.get("key"), "result": _x["result"], "working": _x["working"]})
