#!/usr/bin/env python3
"""Draw the article figures as SVG, deterministically: the same script
gives the same files. Run from the repository root:

    python3 articles/figures/draw.py

Shapes and labels follow the text they illustrate; colours come from the
site's theme through classes, so a figure reads in light and dark."""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def f(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


class Fig:
    def __init__(self, w: int, h: int, title: str, top: int = 0):
        self.w, self.h, self.title, self.top, self.parts = w, h, title, top, []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def path(self, d: str, cls: str) -> None:
        self.add(f'<path class="{cls}" d="{d}"/>')

    def line(self, x1, y1, x2, y2, cls="ln") -> None:
        self.add(f'<line class="{cls}" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}"/>')

    def rect(self, x, y, w, h, cls="metal", rx=0) -> None:
        r = f' rx="{f(rx)}"' if rx else ""
        self.add(f'<rect class="{cls}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"{r}/>')

    def circle(self, cx, cy, r, cls="metal") -> None:
        self.add(f'<circle class="{cls}" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/>')

    def poly(self, pts, cls="metal") -> None:
        self.add(f'<polygon class="{cls}" points="{" ".join(f(x) + "," + f(y) for x, y in pts)}"/>')

    def text(self, x, y, s, anchor="start", cls="") -> None:
        c = f' class="{cls}"' if cls else ""
        self.add(f'<text{c} x="{f(x)}" y="{f(y)}" text-anchor="{anchor}">{s}</text>')

    def head(self, x, y, angle, size=8, cls="flowhead") -> None:
        """An arrowhead with its tip at (x, y), pointing along ``angle`` (radians)."""
        a1, a2 = angle + math.pi - 0.42, angle + math.pi + 0.42
        self.poly([(x, y), (x + size * math.cos(a1), y + size * math.sin(a1)),
                   (x + size * math.cos(a2), y + size * math.sin(a2))], cls)

    def arrow(self, x1, y1, x2, y2, cls="flow", head="flowhead", size=8) -> None:
        self.line(x1, y1, x2, y2, cls)
        self.head(x2, y2, math.atan2(y2 - y1, x2 - x1), size, head)

    def label(self, px, py, tx, ty, s, anchor: str | None = None) -> None:
        """A label at (tx, ty) with a leader to the point (px, py). The text
        sits on the far side of its end of the leader, so the two never cross."""
        if anchor is None:
            anchor = "middle" if abs(tx - px) < 30 else "end" if tx < px else "start"
        if anchor == "middle":
            ey = ty - 15 if py < ty else ty + 5
            self.line(px, py, tx, ey, "lead")
            self.text(tx, ty, s, "middle")
        else:
            self.line(px, py, tx, ty - 4, "lead")
            self.text(tx + (-4 if anchor == "end" else 4), ty, s, anchor)
        self.circle(px, py, 2.2, "dot")

    def balloon(self, px, py, bx, by, n) -> None:
        """A numbered callout at (bx, by) with a leader to (px, py)."""
        d = math.hypot(px - bx, py - by) or 1
        self.line(bx + 10 * (px - bx) / d, by + 10 * (py - by) / d, px, py, "lead")
        self.circle(px, py, 2.2, "dot")
        self.circle(bx, by, 10, "balloon")
        self.text(bx, by + 4.5, str(n), "middle", "bn")

    def dim(self, x1, y1, x2, y2, s, dx=0, dy=-6, anchor="middle") -> None:
        ang = math.atan2(y2 - y1, x2 - x1)
        self.line(x1, y1, x2, y2, "dimln")
        self.head(x2, y2, ang, 7, "dimhead")
        self.head(x1, y1, ang + math.pi, 7, "dimhead")
        self.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, s, anchor, "dimtx")

    def svg(self) -> str:
        return (f'<svg class="techfig" xmlns="http://www.w3.org/2000/svg" viewBox="0 {self.top} {self.w} {self.h - self.top}" '
                f'role="img"><title>{self.title}</title>' + "".join(self.parts) + "</svg>\n")


def spiral(cx, cy, r0, r1, a0, a1, n=72):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, r = a0 + (a1 - a0) * t, r0 + (r1 - r0) * t
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def d_of(pts, close=False):
    s = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    return s + (" Z" if close else "")


# ---- 1. volute section ---------------------------------------------------------------

def volute() -> str:
    g = Fig(660, 430, "Section through the volute of a centrifugal pump")
    cx, cy = 300, 245
    ri, r0, r1, wall = 82, 96, 150, 12
    a0, a1 = math.pi, 3 * math.pi          # from the cutwater, clockwise once round
    outer = spiral(cx, cy, r0, r1, a0, a1)
    top = cy - 205
    # water: the volute passage and the discharge nozzle
    water = outer + [(cx - r1, top), (cx - r0, top), (cx - r0, cy)]
    g.path(d_of(water, close=True) + f" M{f(cx + ri)},{f(cy)} A{ri},{ri} 0 1,0 {f(cx - ri)},{f(cy)}"
           f" A{ri},{ri} 0 1,0 {f(cx + ri)},{f(cy)} Z", "water")
    # casing walls
    g.path(d_of(spiral(cx, cy, r0 + wall / 2, r1 + wall / 2, a0, a1)
                + [(cx - r1 - wall / 2, top)]), "wall")
    g.path(d_of([(cx - r0 + wall / 2, top), (cx - r0 + wall / 2, cy - 4)]), "wall")
    g.path(d_of(spiral(cx, cy, r0, r0 + 2, a0, a0 + 0.9, 12)), "ln")
    # impeller: back shroud, vanes, hub and eye
    g.circle(cx, cy, ri, "impeller")
    for k in range(6):
        a = k * math.pi / 3
        p0 = (cx + 30 * math.cos(a), cy + 30 * math.sin(a))
        pm = (cx + 58 * math.cos(a - 0.2), cy + 58 * math.sin(a - 0.2))
        p1 = (cx + (ri - 2) * math.cos(a - 0.7), cy + (ri - 2) * math.sin(a - 0.7))
        g.path(f"M{f(p0[0])},{f(p0[1])} Q{f(pm[0])},{f(pm[1])} {f(p1[0])},{f(p1[1])}", "vane")
    g.circle(cx, cy, 28, "eye")
    g.circle(cx, cy, 11, "metal")
    # flow: into the eye (towards the reader), off the tips, round the volute, up the nozzle
    for k in range(3):
        a = math.pi / 6 + k * 2 * math.pi / 3
        x1, y1 = cx + 72 * math.cos(a), cy + 72 * math.sin(a)
        x2, y2 = cx + 104 * math.cos(a + 0.35), cy + 104 * math.sin(a + 0.35)
        g.arrow(x1, y1, x2, y2)
    for a in (1.15 * math.pi + 0.5, 1.75 * math.pi, 0.25 * math.pi + 2 * math.pi, 0.75 * math.pi + 2 * math.pi):
        t = (a - a0) / (a1 - a0)
        r = (ri + r0 + (r1 - r0) * t) / 2 + 4
        pts = [(cx + r * math.cos(a + d), cy + r * math.sin(a + d)) for d in (-0.22, 0, 0.22)]
        g.path(d_of(pts), "flow")
        x, y = pts[-1]
        g.head(x, y, a + 0.22 + math.pi / 2)
    g.arrow(cx - (r0 + r1) / 2, cy - 120, cx - (r0 + r1) / 2, top + 30)
    # rotation
    rr = ri + 30
    g.path(f"M{f(cx + rr * math.cos(-0.25 * math.pi))},{f(cy + rr * math.sin(-0.25 * math.pi))} "
           f"A{rr},{rr} 0 0,1 {f(cx + rr * math.cos(0.05 * math.pi))},{f(cy + rr * math.sin(0.05 * math.pi))}",
           "rot")
    g.head(cx + rr * math.cos(0.05 * math.pi), cy + rr * math.sin(0.05 * math.pi), 0.05 * math.pi + math.pi / 2,
           9, "rothead")
    g.label(cx + rr * math.cos(-0.1 * math.pi), cy + rr * math.sin(-0.1 * math.pi), 480, 150, "Rotation")
    g.label(cx + 18, cy + 8, 480, 330, "Eye: water enters here")
    g.label(cx + 40, cy - 52, 480, 100, "Impeller vane")
    g.label(cx + (r1 + 6) * 0.7, cy + (r1 + 6) * 0.71, 480, 400, "Volute casing")
    g.label(cx - r0 - 3, cy + 2, 110, 300, "Cutwater (tongue)")
    g.label(cx - r1 - 6, top + 40, 110, 60, "Discharge")
    return g.svg()


# ---- 2. side section, shaft seal ---------------------------------------------------------

def section(magnetic: bool = False) -> str:
    title = ("Side section through a magnetic-drive centrifugal pump" if magnetic
             else "Side section through an end-suction centrifugal pump with a shaft seal")
    g = Fig(720, 360, title)
    y = 185
    # suction pipe
    g.rect(30, y - 40, 90, 80, "metal")
    g.rect(30, y - 30, 90, 60, "water")
    # casing and discharge
    g.path(f"M120,{y - 40} L120,{y - 112} Q120,{y - 128} 136,{y - 128} L150,{y - 128} L150,{y - 165} "
           f"L196,{y - 165} L196,{y - 128} L206,{y - 128} Q222,{y - 128} 222,{y - 112} L222,{y + 112} "
           f"Q222,{y + 128} 206,{y + 128} L136,{y + 128} Q120,{y + 128} 120,{y + 112} L120,{y + 40} Z", "metal")
    g.path(f"M132,{y - 30} L132,{y - 104} Q132,{y - 116} 144,{y - 116} L160,{y - 116} L160,{y - 165} "
           f"L186,{y - 165} L186,{y - 116} L198,{y - 116} Q210,{y - 116} 210,{y - 104} L210,{y + 104} "
           f"Q210,{y + 116} 198,{y + 116} L144,{y + 116} Q132,{y + 116} 132,{y + 104} L132,{y + 30} Z", "water")
    # impeller: front shroud with eye, back shroud, vanes
    g.path(f"M146,{y - 28} L150,{y - 92} L158,{y - 92} L156,{y - 28} Z "
           f"M146,{y + 28} L150,{y + 92} L158,{y + 92} L156,{y + 28} Z", "impeller")
    g.rect(184, y - 96, 9, 192, "impeller")
    for s in (-1, 1):
        g.path(f"M158,{y + s * 40} L184,{y + s * 40} M158,{y + s * 66} L184,{y + s * 66} "
               f"M158,{y + s * 88} L184,{y + s * 88}", "vane")
    g.rect(136, y - 34, 10, 8, "dark")   # wear rings
    g.rect(136, y + 26, 10, 8, "dark")
    if not magnetic:
        g.rect(193, y - 9, 222, 18, "shaft")                     # shaft to the coupling
        g.rect(222, y - 30, 42, 60, "metal")                     # stuffing box / seal housing
        for k in range(4):
            g.rect(228 + 9 * k, y - 22, 7, 13, "seal")
            g.rect(228 + 9 * k, y + 9, 7, 13, "seal")
        g.rect(276, y - 44, 130, 88, "metal", 6)                 # bearing housing
        for bx in (292, 372):
            g.rect(bx, y - 26, 22, 17, "bearing")
            g.rect(bx, y + 9, 22, 17, "bearing")
        g.rect(415, y - 30, 26, 60, "dark", 4)                   # coupling
        g.rect(441, y - 9, 30, 18, "shaft")
        g.rect(471, y - 72, 210, 144, "metal", 10)               # motor
        for k in range(6):
            g.line(491 + 30 * k, y - 72, 491 + 30 * k, y + 72, "hair")
        g.label(186, y - 168, 260, 26, "Discharge")
        g.label(152, y - 60, 100, 26, "Impeller")
        g.label(141, y + 30, 100, 345, "Wear ring")
        g.label(60, y + 20, 30, 300, "Suction", "start")
        g.label(216, y + 100, 250, 345, "Casing (volute)")
        g.label(243, y - 22, 300, 56, "Shaft seal: packing or mechanical seal")
        g.label(303, y + 26, 330, 318, "Bearings")
        g.label(270, y, 300, 270, "Shaft")
        g.label(428, y + 30, 450, 300, "Coupling")
        g.label(600, y - 72, 600, 90, "Motor")
        g.arrow(40, y, 128, y)
        g.arrow(173, y - 100, 173, y - 160)
        return g.svg()
    # magnetic drive: shaft and bearings stay inside the shell
    g.rect(193, y - 8, 150, 16, "shaft")
    g.path(f"M222,{y - 58} L262,{y - 58} L262,{y - 94} L382,{y - 94} Q402,{y - 94} 402,{y - 74} "
           f"L402,{y + 74} Q402,{y + 94} 382,{y + 94} L262,{y + 94} L262,{y + 58} L222,{y + 58} Z", "water")
    g.path(f"M262,{y - 94} L382,{y - 94} Q402,{y - 94} 402,{y - 74} L402,{y + 74} Q402,{y + 94} 382,{y + 94} "
           f"L262,{y + 94}", "shell")
    g.rect(222, y - 58, 40, 116, "metal")                        # bearing carrier
    g.rect(230, y - 22, 26, 12, "bearing")
    g.rect(230, y + 10, 26, 12, "bearing")
    g.rect(300, y - 70, 70, 140, "metal")                        # inner rotor hub
    for k in range(5):
        g.rect(300 + 14 * k, y - 82, 14, 12, "mag-n" if k % 2 else "mag-s")
        g.rect(300 + 14 * k, y + 70, 14, 12, "mag-s" if k % 2 else "mag-n")
    g.path(f"M412,{y - 126} L290,{y - 126} L290,{y - 104} L412,{y - 104} Z "
           f"M412,{y + 126} L290,{y + 126} L290,{y + 104} L412,{y + 104} Z", "metal")   # outer rotor cup
    for k in range(5):
        g.rect(300 + 14 * k, y - 104, 14, 8, "mag-s" if k % 2 else "mag-n")
        g.rect(300 + 14 * k, y + 96, 14, 8, "mag-n" if k % 2 else "mag-s")
    g.rect(412, y - 126, 16, 252, "metal")
    g.rect(428, y - 9, 40, 18, "shaft")
    g.rect(468, y - 72, 210, 144, "metal", 10)
    for k in range(6):
        g.line(488 + 30 * k, y - 72, 488 + 30 * k, y + 72, "hair")
    # cooling and lubricating flow
    g.path(f"M205,{y - 60} L276,{y - 60} L276,{y - 86} L392,{y - 86}", "flow")
    g.head(392, y - 86, 0)
    g.path(f"M392,{y + 86} L276,{y + 86} L276,{y + 2} L258,{y + 2}", "flow")
    g.head(258, y + 2, math.pi)
    g.arrow(40, y, 128, y)
    g.arrow(173, y - 100, 173, y - 160)
    g.label(186, y - 168, 250, 26, "Discharge")
    g.label(152, y - 60, 100, 26, "Impeller")
    g.label(60, y + 20, 30, 300, "Suction", "start")
    g.label(243, y + 16, 20, 348, "Bearings in the pumped liquid", "start")
    g.label(320, y - 86, 420, 26, "Inner magnet rotor")
    g.label(401, y - 40, 470, 60, "Containment shell (static)")
    g.label(276, y + 50, 276, 348, "Cooling and lubricating flow", "start")
    g.label(380, y + 120, 420, 322, "Outer magnet rotor, on the motor shaft")
    g.label(600, y - 72, 600, 90, "Motor")
    return g.svg()


# ---- 3. curves ----------------------------------------------------------------------

def curves() -> str:
    g = Fig(640, 380, "Centrifugal pump performance curves and the system curve")
    x0, y0, W, H = 70, 320, 470, 270

    def P(q, h):
        return x0 + W * q / 1.2, y0 - H * h / 1.1

    def poly(fn, q0=0.0, q1=1.15, n=60):
        return [P(q0 + (q1 - q0) * i / n, fn(q0 + (q1 - q0) * i / n)) for i in range(n + 1)]

    g.line(x0, y0, x0 + W + 10, y0, "axis")
    g.line(x0, y0, x0, y0 - H - 10, "axis")
    g.head(x0 + W + 14, y0, 0, 8, "axhead")
    g.head(x0, y0 - H - 14, -math.pi / 2, 8, "axhead")
    g.text(x0 + W + 14, y0 + 22, "Flow, Q", "end")
    g.text(x0 - 10, y0 - H - 18, "Head, H", "start")
    head = lambda q: 1.0 - 0.55 * q * q
    system = lambda q: 0.35 + 0.5 * q * q
    eff = lambda q: max(0.0, 0.55 * (1 - ((q - 0.85) / 0.85) ** 2))
    npsh = lambda q: 0.06 + 0.16 * q ** 2.4
    g.path(d_of(poly(head)), "c-head")
    g.path(d_of(poly(system, 0, 1.1)), "c-sys")
    g.path(d_of(poly(eff, 0.0, 1.15)), "c-eff")
    g.path(d_of(poly(npsh)), "c-npsh")
    g.line(x0, P(0, 0.35)[1], P(0.18, 0.35)[0], P(0, 0.35)[1], "hair")
    qo = math.sqrt(0.65 / 1.05)
    xo, yo = P(qo, head(qo))
    g.line(xo, yo, xo, y0, "hair")
    g.circle(xo, yo, 5, "op")
    xb, yb = P(0.85, head(0.85))
    g.circle(xb, yb, 4, "bep")
    xe, ye = P(0.85, eff(0.85))
    g.line(xb, yb, xe, ye, "hair")
    g.circle(xe, ye, 3, "dot")
    g.text(*P(0.02, head(0.02) + 0.04), "Pump head curve")
    xs, ys = P(1.1, system(1.1))
    g.text(xs - 6, ys - 6, "System curve", "end")
    xq, yq = P(1.15, eff(1.15))
    g.text(xq + 6, yq + 4, "Efficiency")
    g.text(P(0.6, 0)[0], y0 - 8, "NPSH required", "middle")
    g.text(x0 + 6, P(0, 0.35)[1] - 6, "Static head", "start", "note")
    g.text(xo, y0 + 18, "Operating point", "middle")
    g.text(xb + 10, yb - 10, "BEP")
    g.text(xe, ye + 28, "Best efficiency", "middle", "note")
    g.text(x0 + W, 26, "Shapes only, not a particular pump", "end", "note")
    return g.svg()


# ---- 4. lathe -----------------------------------------------------------------------

def lathe() -> str:
    g = Fig(920, 560, "Front view of a manual engine lathe with its parts numbered", top=52)
    cy = 190                                     # spindle centre line
    g.rect(120, 240, 700, 40, "metal")          # bed
    g.line(120, 244, 820, 244, "hair")
    g.rect(140, 280, 100, 130, "metal")         # pedestals
    g.rect(700, 280, 100, 130, "metal")
    g.rect(130, 410, 680, 12, "dark")           # chip tray and base
    g.rect(160, 330, 60, 50, "metal", 4)        # motor
    g.line(175, 330, 120, 150, "belt")
    g.line(205, 330, 150, 150, "belt")
    g.rect(60, 110, 180, 130, "metal", 6)       # headstock
    for k in range(3):
        g.circle(100 + 45 * k, 205, 9, "dark")
        g.line(100 + 45 * k, 205, 100 + 45 * k + 8, 190, "ln")
    g.rect(60, 250, 150, 60, "metal", 4)        # quick-change gearbox
    for k in range(4):
        g.line(80 + 34 * k, 266, 80 + 34 * k, 298, "ln")
        g.circle(80 + 34 * k, 266, 4, "dark")
    g.rect(240, cy - 16, 14, 32, "dark")        # spindle nose
    g.rect(254, cy - 46, 40, 92, "metal", 4)    # chuck
    for dy in (-30, 6):
        g.rect(294, cy + dy, 12, 24, "dark")
    g.rect(306, cy - 15, 300, 30, "work")       # workpiece
    g.poly([(606, cy - 15), (622, cy), (606, cy + 15)], "work")
    g.poly([(622, cy), (640, cy - 9), (640, cy + 9)], "dark")   # tailstock centre
    g.rect(640, cy - 11, 40, 22, "metal")       # quill
    g.rect(680, cy - 40, 90, 90, "metal", 6)    # tailstock body
    g.poly([(670, 240), (780, 240), (770, cy + 50), (680, cy + 50)], "metal")
    g.circle(800, cy, 16, "ln")
    g.line(770, cy, 800, cy, "ln")
    g.rect(430, 226, 130, 14, "metal")          # saddle
    g.rect(450, 214, 90, 12, "metal")           # cross-slide
    g.poly([(468, 214), (522, 214), (516, 204), (474, 204)], "metal")   # compound rest
    g.rect(484, cy + 2, 22, 12, "dark")          # tool post
    g.poly([(492, cy + 2), (500, cy + 2), (500, cy + 15)], "tool")
    g.rect(430, 280, 130, 64, "metal", 4)       # apron
    g.circle(458, 312, 17, "ln")
    g.line(458, 312, 470, 300, "ln")
    g.line(530, 296, 540, 328, "ln")
    g.add('<path class="screw" d="M210,300 L820,300"/>')   # lead screw
    g.line(210, 318, 820, 318, "rod")                      # feed rod
    g.dim(240, 80, 622, 80, "Length between centres")
    g.line(240, 86, 240, cy - 50, "hair")
    g.line(622, 86, 622, cy - 4, "hair")
    g.line(816, cy, 900, cy, "centre")
    g.line(820, 240, 900, 240, "hair")
    g.dim(890, 240, 890, cy, "½ swing", dx=-8, dy=4, anchor="end")
    parts = [
        ((150, 140), (100, 92), "Headstock: spindle and speed gearing"),
        ((274, 144), (290, 118), "Chuck on the spindle nose"),
        ((420, 178), (420, 140), "Workpiece"),
        ((497, 196), (500, 140), "Tool post and tool"),
        ((518, 208), (560, 160), "Compound rest"),
        ((538, 219), (595, 196), "Cross-slide"),
        ((556, 233), (622, 226), "Saddle"),
        ((450, 330), (400, 366), "Apron: handwheel, feed clutches, half nut"),
        ((650, 300), (650, 366), "Lead screw, for thread cutting"),
        ((760, 318), (760, 366), "Feed rod, for power feed"),
        ((330, 244), (340, 222), "Bed and ways"),
        ((725, 150), (725, 118), "Tailstock: quill and centre"),
        ((800, 174), (830, 140), "Tailstock handwheel"),
        ((70, 280), (34, 280), "Quick-change gearbox"),
        ((160, 355), (104, 360), "Motor and belt drive"),
    ]
    for n, ((px, py), (bx, by), _) in enumerate(parts, 1):
        g.balloon(px, py, bx, by, n)
    g.line(20, 448, 900, 448, "hair")
    for n, (_, _, name) in enumerate(parts, 1):
        col, row = (n - 1) // 5, (n - 1) % 5
        x, y = 34 + 300 * col, 474 + 20 * row
        g.circle(x, y - 4.5, 9, "balloon")
        g.text(x, y, str(n), "middle", "bn")
        g.text(x + 16, y, name)
    return g.svg()


FIGURES = {
    "centrifugal-pump-volute.svg": volute,
    "centrifugal-pump-section.svg": section,
    "centrifugal-pump-magnetic.svg": lambda: section(True),
    "centrifugal-pump-curves.svg": curves,
    "lathe-manual.svg": lathe,
}

if __name__ == "__main__":
    for name, draw in FIGURES.items():
        (HERE / name).write_text(draw(), encoding="utf-8")
        print(name)
