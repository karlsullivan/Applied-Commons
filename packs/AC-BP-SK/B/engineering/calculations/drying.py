#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""How fast the kiln AC-BP-SK dries, hour by hour, in five years of Estonian weather.

    python3 engineering/calculations/drying.py [PACK_DIR]

Reads design/parameters.json and weather.csv (one line a day, 24 hours of sun on level ground, its diffuse part,
temperature and humidity); writes drying.json beside this file. Boards: diffusion through half the thickness in
eight layers, with the diffusion values and temperature rule of Simpson and Hart (sources S2). Air: one heat and
one vapour balance for the whole kiln. The method is also run on measured air-drying times from the same paper.
Takes about ten seconds.
"""
import hashlib
import json
import math
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS, STEP = 8, 1800.0
# diffusion at 10 degrees C in 1e-11 m2/s, and how strongly it follows vapour pressure (S2, Table 1)
WOOD = {"red oak": (2.18, 0.780), "beech": (2.52, 1.050), "sugar maple": (4.35, 0.860), "yellow-poplar": (7.61, 1.421), "ponderosa pine": (29.40, 1.509)}
# S2, Tables 1 and 2: wood, green moisture, mean temperature F, humidity %, days measured to 20 % moisture, stacked in
MEASURED = [("red oak", 0.77, 59.3, 67.4, 65, "May"), ("sugar maple", 0.67, 55.0, 72.5, 39, "May"), ("beech", 0.56, 60.3, 62.6, 33, "May"),
            ("red oak", 0.77, 72.1, 70.7, 72, "July"), ("sugar maple", 0.67, 64.3, 73.6, 42, "July"), ("beech", 0.56, 75.8, 67.3, 35, "August"),
            ("red oak", 0.77, 44.4, 70.9, 188, "October"), ("sugar maple", 0.67, 38.0, 78.5, 170, "October"),
            ("red oak", 0.77, 20.4, 73.8, 115, "January"), ("sugar maple", 0.67, 13.4, 82.0, 94, "January"), ("ponderosa pine", 1.35, 63.0, 50.5, 26, "July")]
MONTHS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def saturation(t):
    """Vapour pressure over water or ice, Pa."""
    return 610.94 * math.exp(17.625 * t / (t + 243.04)) if t >= 0 else 611.15 * math.exp(22.46 * t / (272.62 + t))


def equilibrium(t, h):
    """Moisture content of wood at rest in air of humidity h: Wood Handbook, equation 4-5 (S3)."""
    h = min(max(h, 0.01), 0.995)
    w = 349 + 1.29 * t + 0.0135 * t * t
    a = (0.805 + 0.000736 * t - 0.00000273 * t * t) * h
    k1, k2 = 6.27 - 0.00938 * t - 0.000303 * t * t, 1.91 + 0.0407 * t - 0.000293 * t * t
    return 18 / w * (a / (1 - a) + (k1 * a + 2 * k1 * k2 * a * a) / (1 + k1 * a + k1 * k2 * a * a))


def humidity_over(t, m):
    lo, hi = 0.01, 0.995
    if m >= equilibrium(t, hi):
        return hi
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if equilibrium(t, mid) < m else (lo, mid)
    return (lo + hi) / 2


class Board:
    def __init__(self, moisture, thick, wood, density):
        self.m = [moisture] * LAYERS
        self.dx, self.rho = thick / 2 / LAYERS, density
        self.d10, self.power = WOOD[wood][0] * 1e-11, WOOD[wood][1]

    def mean(self):
        return sum(self.m) / LAYERS

    def step(self, t, outside, vent, film, dt):
        """One time step. vent: vapour carried off by fresh air, kg/s Pa for each m2 of board face; film: W/m2K at the
        face. Returns the water given off, kg/m2 s."""
        m, dx = self.m, self.dx
        p = saturation(t)
        off = 1 / (1.2 * 1006 * 461.5 * (t + 273.15) / film + 1 / vent)
        d = self.d10 * (p / saturation(10)) ** self.power
        inner = d * self.rho / (dx / 2)
        lo, hi = 0.0, max(m[0], 0.35) + 0.3
        for _ in range(16):                       # moisture of the face: what comes from inside goes off to the air
            x = (lo + hi) / 2
            lo, hi = (x, hi) if inner * (m[0] - x) > off * (p * humidity_over(t, x) - outside) else (lo, x)
        flow = inner * (m[0] - x)
        r = d * dt / dx ** 2
        diag, rhs = [1 + 2 * r] * LAYERS, m[:]
        diag[0] = diag[-1] = 1 + r
        rhs[0] -= flow * dt / (self.rho * dx)
        for i in range(1, LAYERS):
            f = -r / diag[i - 1]
            diag[i] += f * r
            rhs[i] -= f * rhs[i - 1]
        m[-1] = rhs[-1] / diag[-1]
        for i in range(LAYERS - 2, -1, -1):
            m[i] = (rhs[i] + r * m[i + 1]) / diag[i]
        return flow


def measured(case):
    wood, green, fahrenheit, humid, days, when = case
    t = (fahrenheit - 32) / 1.8
    b, hours = Board(green, 0.029, wood, 480.0), 0
    while b.mean() > 0.20 and hours < 9600:
        b.step(t, saturation(t) * humid / 100, 1.0, 12.0, 3600.0)
        hours += 1
    return {"wood": wood, "stacked": when, "measured_days": days, "calculated_days": round(hours / 24, 1)}


def sun(th, day, hour, level, diffuse, pitch):
    """Sun that enters the glazing, and sun on the panel, W/m2."""
    lat, beta = math.radians(th["latitude"]), math.radians(pitch)
    dec, b = math.radians(23.45 * math.sin(math.radians(360 * (284 + day) / 365))), math.radians(360 * (day - 81) / 364)
    solar = hour + 0.5 + th["longitude"] / 15 + (9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)) / 60
    w = math.radians(15 * (solar - 12))
    high = math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(w)
    face = max(0.0, math.sin(lat - beta) * math.sin(dec) + math.cos(lat - beta) * math.cos(dec) * math.cos(w))
    beam = min(max(level - diffuse, 0) / max(high, 0.06), 1000) if high > 0 else 0
    lost = max(0.0, 1 - 0.1 * (1 / max(face, 0.1) - 1))
    return beam * face * lost + 0.9 * diffuse * (1 + math.cos(beta)) / 2 + 0.9 * level * 0.15 * (1 - math.cos(beta)) / 2, beam * face + diffuse


def weather(year):
    out = {}
    with open(os.path.join(HERE, "weather.csv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith(str(year)):
                key, hours = line.strip().split(",")
                out[int(key.split("-")[1])] = [tuple(map(float, h.split("/"))) for h in hours.split(" ")]
    return out


def charge(job):
    p, k = job
    th, c = p["drying"], p["controlled"]
    k = {"wood": th["design_wood"], "from": th["from"], "to": th["to"], "volume": th["volume"], "thick": c["board_thick"] / 1000, "vent": th["vent"], "leak": th["leak"], "fans": th["fan_from"], **k}
    days = weather(k["year"])
    first = sum(MONTHS[:k["month"] - 1]) + 1
    b = Board(k["from"], k["thick"], k["wood"], th["density"])
    t, face, dry, flow = days[first][0][2], 2 * k["volume"] / k["thick"], k["volume"] * th["density"], 0.0
    top, fastest, before, done = t, 0.0, b.mean(), None
    for day in range(first, max(days) + 1):
        for hour, (level, diffuse, out, humid) in enumerate(days[day]):
            entering, panel = sun(th, day, hour, level, diffuse, c["pitch"])
            fan = panel > k["fans"]
            air = ((k["vent"] if fan else 0) + k["leak"]) / 3600
            outside = saturation(out) * humid / 100
            for _ in range(2):
                heat = dry * (1300 + 4186 * b.mean()) + th["lining_kg"] * 1600.0
                loss = th["heat_loss"] + air * 1.2 * 1006
                t = (heat * t / STEP + th["gain"] * th["glazing"] * entering + loss * out - flow * face * 2.5e6) / (heat / STEP + loss)
                flow = b.step(t, outside, air / (461.5 * (t + 273.15)) / face, 12.0 if fan else 3.0, STEP)
            top = max(top, t)
            if b.mean() <= k["to"]:
                done = day - first + hour / 24
                break
        fastest, before = max(fastest, before - b.mean()), b.mean()
        if done:
            break
    return {"days": None if done is None else round(done, 1), "left": round(b.mean() * 100, 1), "highest": round(top, 1), "fastest": round(fastest * 100, 2)}


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()

    def plain(node):
        return node["value"] if isinstance(node, dict) and "value" in node else {a: plain(x) for a, x in node.items()} if isinstance(node, dict) else node
    p = plain(json.loads(raw.decode("utf-8")))
    years = range(2021, 2026)
    names = "January February March April May June July August September October".split()
    cases = [("start %s" % names[m - 1], {"month": m}) for m in range(3, 11)]
    june = [("birch or pine sapwood from 60 %", {"from": 0.60}), ("slow wood, as oak", {"wood": "red oak"}), ("boards 50 mm thick", {"thick": 0.05}), ("half a load", {"volume": p["drying"]["volume"] / 2}),
            ("vents half shut", {"vent": p["drying"]["vent"] / 2}), ("fans stopped, vents open", {"fans": 1e9}), ("fans stopped, vents shut", {"fans": 1e9, "leak": 2.0})]
    cases += [(n, {"month": 6, **k}) for n, k in june]
    jobs = [(p, {**k, "year": y}) for _, k in cases for y in years]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        res, test = pool.map(charge, jobs, 1), pool.map(measured, MEASURED, 1)
    out = {"parameters_sha256_12": hashlib.sha256(raw).hexdigest()[:12], "years": list(years), "cases": {}, "measured": test}
    for i, (name, _) in enumerate(cases):
        r = res[i * len(years):(i + 1) * len(years)]
        out["cases"][name] = {"days": [x["days"] for x in r], "left": [x["left"] for x in r], "highest": max(x["highest"] for x in r), "fastest": max(x["fastest"] for x in r)}
        print("%-32s days %s, highest %.0f C, fastest %.1f points a day" % (name, [x["days"] or "%.0f%% left" % x["left"] for x in r], out["cases"][name]["highest"], out["cases"][name]["fastest"]))
    for x in test:
        print("test %(wood)s stacked in %(stacked)s: measured %(measured_days)d, calculated %(calculated_days).0f days" % x)
    with open(os.path.join(HERE, "drying.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
