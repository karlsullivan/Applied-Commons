# SPDX-License-Identifier: GPL-3.0-or-later
"""Drawings from a pack model: dimensioned orthographic views, isometric and exploded views,
cutting plans and nameplates, as SVG sheets.

The parts are those tools/model.py resolves from design/model.json (each with "id", "name",
"material", "vertices", "faces" and "box"). Everything here is deterministic: the same parts give
the same file byte for byte. Not a calculation method: it has no method records."""
import html
import json
import math

SCALES = (1, 2, 2.5, 5, 10, 15, 20, 25, 50, 100)
FILL = {"timber": "#fbf6ec", "ply": "#f3ead7", "steel": "#d9dee3", "plastic": "#e4ecf7", "hardwood": "#f1dfc4",
        "new": "#f4b183", "part": "#ffffff"}
STYLE = ("<style>.part{fill:#fff;stroke:#111;stroke-width:0.3}"
         ".timber{fill:#fbf6ec;stroke:#111;stroke-width:0.3}.ply{fill:#f3ead7;stroke:#111;stroke-width:0.3}"
         ".steel{fill:#d9dee3;stroke:#111;stroke-width:0.3}.plastic{fill:#e4ecf7;stroke:#111;stroke-width:0.3}"
         ".hardwood{fill:#f1dfc4;stroke:#111;stroke-width:0.3}.new{fill:#f4b183;stroke:#111;stroke-width:0.3}"
         ".thin{stroke:#555;stroke-width:0.18}.dim{stroke:#1f4e79;stroke-width:0.18}"
         ".hole{fill:none;stroke:#c00000;stroke-width:0.25}.frame{fill:none;stroke:#111;stroke-width:0.5}"
         ".cl{stroke:#1f4e79;stroke-width:0.18;stroke-dasharray:4,1,1,1}"
         ".t{font-family:DejaVu Sans,Arial,sans-serif;fill:#111}.b{font-weight:bold}"
         ".warn{font-family:DejaVu Sans,Arial,sans-serif;fill:#c00000;font-weight:bold}</style>")


def fmt(v):
    """A dimension as drawn: whole millimetres without a decimal point, else one decimal."""
    v = round(float(v), 1)
    return str(int(v)) if v.is_integer() else "%.1f" % v


def kind(part):
    """The drawing class of a part, from its material."""
    m = (part.get("material") or "").lower()
    if "plywood" in m or m.startswith("ply"):
        return "ply"
    if any(w in m for w in ("steel", "zinc", "galvan", "stainless", "iron")):
        return "steel"
    if any(w in m for w in ("pe-", "uhmw", "plastic", "nylon", "rubber", "polyamide", "pla", "petg")):
        return "plastic"
    if any(w in m for w in ("oak", "ash", "beech", "birch", "maple", "hardwood")):
        return "hardwood"
    return "timber"


class Sheet:
    """An SVG drawing sheet in millimetres (A3 landscape by default)."""

    def __init__(self, title, w=420, h=297):
        self.w, self.h, self.title = w, h, title
        self.items, self.dims = [], {}

    def add(self, s):
        self.items.append(s)

    def rect(self, x, y, w, h, cls="part"):
        self.add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" class="%s"/>' % (x, y, w, h, cls))

    def poly(self, pts, cls="part", fill=None):
        f = ' style="fill:%s"' % fill if fill else ""
        self.add('<polygon points="%s" class="%s"%s/>' % (" ".join("%.2f,%.2f" % p for p in pts), cls, f))

    def line(self, x1, y1, x2, y2, cls="thin"):
        self.add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="%s"/>' % (x1, y1, x2, y2, cls))

    def circle(self, x, y, r, cls="hole"):
        self.add('<circle cx="%.2f" cy="%.2f" r="%.2f" class="%s"/>' % (x, y, r, cls))

    def text(self, x, y, s, size=3.0, anchor="middle", cls="t", rot=None, extra=""):
        tr = ' transform="rotate(%d %.2f %.2f)"' % (rot, x, y) if rot else ""
        self.add('<text x="%.2f" y="%.2f" font-size="%.1f" text-anchor="%s" class="%s"%s%s>%s</text>' % (
            x, y, size, anchor, cls, tr, extra, html.escape(str(s))))

    def lines(self, x, y, rows, size=2.8, step=None, cls="t"):
        """Left-aligned lines of text from (x, y) down."""
        step = step or size * 1.45
        for i, s in enumerate(rows):
            self.text(x, y + i * step, s, size, "start", cls)
        return y + len(rows) * step

    def _dim(self, key, value):
        self.dims[key] = fmt(value)
        return ' data-dim="%s" data-value="%s"' % (html.escape(key), fmt(value))

    def dim_h(self, x1, x2, y_ref, offset, value, key):
        """A horizontal dimension between x1 and x2, drawn offset from the feature at y_ref."""
        y = y_ref + offset
        tick = 1.5 if offset > 0 else -1.5
        self.line(x1, y_ref, x1, y + tick)
        self.line(x2, y_ref, x2, y + tick)
        self.line(x1, y, x2, y, "dim")
        for x in (x1, x2):
            self.line(x - 1, y + 1, x + 1, y - 1, "dim")
        self.text((x1 + x2) / 2, y - 1, fmt(value), 2.5, extra=self._dim(key, value))

    def dim_v(self, y1, y2, x_ref, offset, value, key):
        """A vertical dimension between y1 and y2, drawn offset from the feature at x_ref."""
        x = x_ref + offset
        tick = 1.5 if offset > 0 else -1.5
        self.line(x_ref, y1, x + tick, y1)
        self.line(x_ref, y2, x + tick, y2)
        self.line(x, y1, x, y2, "dim")
        for y in (y1, y2):
            self.line(x - 1, y + 1, x + 1, y - 1, "dim")
        self.text(x - 1, (y1 + y2) / 2, fmt(value), 2.5, rot=-90, extra=self._dim(key, value))

    def frame(self, number, name, pack, revision, title, scale, sheet_of, param_hash, status, licence="CERN-OHL-S-2.0"):
        """Border, title block and the status line every sheet carries."""
        self.rect(10, 10, self.w - 20, self.h - 20, "frame")
        x0, y0 = self.w - 200, self.h - 52
        self.rect(x0, y0, 190, 42, "frame")
        for yy in (y0 + 10, y0 + 20, y0 + 30):
            self.line(x0, yy, x0 + 190, yy)
        self.text(x0 + 3, y0 + 7, "%s  %s" % (number, name), 4, "start", "t b")
        self.text(x0 + 3, y0 + 17, "%s revision %s: %s" % (pack, revision, title), 2.7, "start")
        self.text(x0 + 3, y0 + 27, "Units mm. Scale %s on A3. Do not scale from a screen. Sheet %s." % (scale, sheet_of),
                  2.6, "start")
        self.text(x0 + 3, y0 + 37, "Parameters %s. Licence %s. Applied Commons." % (param_hash, licence), 2.6, "start")
        self.text(20, 20, status, 4, "start", "warn")

    def render(self, meta):
        meta = dict(meta)
        meta["dims"] = dict(sorted(self.dims.items()))
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" viewBox="0 0 %s %s">\n'
                '<title>%s</title>\n<metadata id="ac-pack">%s</metadata>\n%s\n%s\n</svg>\n') % (
                    self.w, self.h, self.w, self.h, html.escape(self.title),
                    html.escape(json.dumps(meta, sort_keys=True)), STYLE, "\n".join(self.items))


# ------------------------------------------------------------------ geometry

def hull(points):
    """Convex hull of 2-D points, anticlockwise (monotone chain)."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def moved(part, offset):
    """A copy of a part shifted by (dx, dy, dz): for exploded views."""
    if not offset or not any(offset):
        return part
    q = dict(part)
    q["vertices"] = [[v[k] + offset[k] for k in range(3)] for v in part["vertices"]]
    q["box"] = ([part["box"][0][k] + offset[k] for k in range(3)], [part["box"][1][k] + offset[k] for k in range(3)])
    return q


#: Orthographic views: (horizontal axis, vertical axis, depth axis, viewer on the + side of depth,
#: horizontal flipped). "front" looks along +y (x right, z up), "end" along -x (y right, z up),
#: "plan" down -z (x right, y up).
VIEWS = {"front": (0, 2, 1, False, False), "end": (1, 2, 0, True, False), "plan": (0, 1, 2, True, False),
         "back": (0, 2, 1, True, True), "end-left": (1, 2, 0, False, True)}


def extent(parts, view):
    h, v = VIEWS[view][:2]
    lo = [min(p["box"][0][k] for p in parts) for k in range(3)]
    hi = [max(p["box"][1][k] for p in parts) for k in range(3)]
    return lo[h], hi[h], lo[v], hi[v]


def fit(spans, w, h):
    """The largest standard scale 1:n at which the spans (width, height in mm) fit w by h on paper."""
    sw, sh = spans
    for n in SCALES:
        if sw / n <= w and sh / n <= h:
            return n
    return SCALES[-1]


class View:
    """Where a view sits on the sheet: maps model coordinates to paper."""

    def __init__(self, parts, view, ox, oy, n):
        self.view, self.n = view, float(n)
        self.h, self.v, self.d, self.near_plus, self.flip = VIEWS[view]
        self.x0, self.x1, self.y0, self.y1 = extent(parts, view)
        self.ox, self.oy = ox, oy

    def at(self, p):
        x = (self.x1 - p[self.h]) if self.flip else (p[self.h] - self.x0)
        return self.ox + x / self.n, self.oy + (self.y1 - p[self.v]) / self.n

    def xy(self, a, b):
        """Paper position of model coordinates (a along the horizontal axis, b along the vertical)."""
        p = [0.0, 0.0, 0.0]
        p[self.h], p[self.v] = a, b
        return self.at(p)

    @property
    def size(self):
        return (self.x1 - self.x0) / self.n, (self.y1 - self.y0) / self.n


def draw_view(sheet, parts, view, highlight=(), label=None):
    """Draw parts in an orthographic view, far ones first, so near parts hide what is behind them."""
    sign = 1 if view.near_plus else -1
    order = sorted(parts, key=lambda p: (sign * p["box"][1 if view.near_plus else 0][view.d], p["id"]))
    for p in order:
        pts = hull(view.at(q) for q in p["vertices"])
        sheet.poly(pts, "new" if p["id"] in highlight else kind(p))
    if label:
        sheet.text(view.ox, view.oy - 4, label, 3.2, "start", "t b")


# ------------------------------------------------------------------ isometric

VIEWER = (1 / math.sqrt(3), 1 / math.sqrt(3), 1 / math.sqrt(3))
LIGHT = (0.35, 0.55, 0.76)


def iso_pt(p):
    """Isometric projection: x to the lower left, y to the lower right, z up; the viewer is on the
    +x, +y, +z side."""
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    return (p[1] - p[0]) * c, (p[0] + p[1]) * s - p[2]


def _normal(vs, face):
    n = [0.0, 0.0, 0.0]
    for i, a in enumerate(face):
        p, q = vs[a], vs[face[(i + 1) % len(face)]]
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    size = math.sqrt(sum(x * x for x in n)) or 1.0
    return [x / size for x in n]


def _shade(hexcol, f):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    k = 0.62 + 0.38 * f
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(c * k)))) for c in (r, g, b))


def iso_order(parts):
    """Back to front for the isometric viewer: a part goes before one it lies wholly behind along any
    axis; ties and cycles fall back to the depth of the box centre."""
    def depth(p):
        return sum((p["box"][0][k] + p["box"][1][k]) / 2 for k in range(3))

    def behind(a, b):
        return any(a["box"][1][k] <= b["box"][0][k] + 1e-6 for k in range(3))

    rest = sorted(parts, key=lambda p: (depth(p), p["id"]))
    out = []
    while rest:
        for i, a in enumerate(rest):
            if not any(behind(b, a) and not behind(a, b) for b in rest if b is not a):
                out.append(rest.pop(i))
                break
        else:
            out.append(rest.pop(0))
    return out


def iso_fit(parts, w, h):
    pts = [iso_pt(v) for p in parts for v in p["vertices"]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys), fit((max(xs) - min(xs), max(ys) - min(ys)), w, h)


def draw_iso(sheet, parts, x, y, w, h, highlight=(), offsets=None, labels=False, faded=()):
    """Shaded isometric view of the parts inside the box (x, y, w, h); with offsets, an exploded view."""
    offsets = offsets or {}
    parts = [moved(p, offsets.get(p["id"])) for p in parts]
    x0, y0, sw, sh, n = iso_fit(parts, w, h)
    ox, oy = x + (w - sw / n) / 2 - x0 / n, y + (h - sh / n) / 2 - y0 / n
    for p in iso_order(parts):
        vs = p["vertices"]
        c = [sum(v[k] for v in vs) / len(vs) for k in range(3)]
        base = FILL["new"] if p["id"] in highlight else ("#f2f2f2" if p["id"] in faded else FILL[kind(p)])
        for face in p["faces"]:
            nrm = _normal(vs, face)
            fc = [sum(vs[i][k] for i in face) / len(face) for k in range(3)]
            if sum(nrm[k] * (fc[k] - c[k]) for k in range(3)) < 0:
                nrm = [-a for a in nrm]
            if sum(nrm[k] * VIEWER[k] for k in range(3)) <= 1e-9:
                continue
            lit = max(0.0, sum(nrm[k] * LIGHT[k] for k in range(3)))
            pts = [iso_pt(vs[i]) for i in face]
            sheet.poly([(ox + a / n, oy + b / n) for a, b in pts], "part", _shade(base, lit))
    if labels:
        for p in parts:
            a, b = iso_pt([(p["box"][0][k] + p["box"][1][k]) / 2 for k in range(3)])
            sheet.text(ox + a / n, oy + b / n + 1, p.get("label") or p["id"], 2.4)
    return n


# ------------------------------------------------------------------ plans and plates

def cutting_plan(sheet, plan, stock_length, layouts, sheet_size, x=20, y=30, w=380, title_lengths=None,
                 title_sheets=None):
    """Draw the timber cutting plan (each stock length as a bar) and the sheet layouts."""
    n = max(1.0, stock_length / (w - 40))
    yy = y
    sheet.text(x, yy, title_lengths or "Timber: %s mm lengths, %d needed" % (fmt(stock_length), plan["count"]),
               3.4, "start", "t b")
    yy += 5
    for i, b in enumerate(plan["boards"], 1):
        sheet.text(x, yy + 4.5, "L%d" % i, 2.6, "start")
        sheet.rect(x + 8, yy, stock_length / n, 6, "thin")
        cx = x + 8 + 10 / n
        for pid, ln in b["pieces"]:
            sheet.rect(cx, yy, ln / n, 6, "timber")
            sheet.text(cx + ln / n / 2, yy + 4.2, "%s %s" % (pid, fmt(ln)), 2.2)
            cx += ln / n + 3 / n
        sheet.text(x + 8 + stock_length / n + 2, yy + 4.2, "offcut %s" % fmt(b["offcut"]), 2.2, "start")
        yy += 9
    yy += 6
    if layouts and layouts["count"]:
        sheet.text(x, yy, title_sheets or "Sheets: %s x %s mm, %d needed" % (
            fmt(sheet_size[0]), fmt(sheet_size[1]), layouts["count"]), 3.4, "start", "t b")
        yy += 5
        avail = sheet.h - 62 - yy
        k = max(sheet_size[0] / ((w - 20) / max(1, layouts["count"])), sheet_size[1] / avail, 1.0)
        k = next((s for s in SCALES if s >= k), SCALES[-1])
        for i, s in enumerate(layouts["sheets"]):
            sx = x + i * (sheet_size[0] / k + 12)
            sheet.rect(sx, yy, sheet_size[0] / k, sheet_size[1] / k, "thin")
            sheet.text(sx, yy + sheet_size[1] / k + 4, "Sheet %d, scale 1:%s" % (i + 1, fmt(k)), 2.6, "start")
            for pid, px, py, a, b in s:
                sheet.rect(sx + px / k, yy + py / k, a / k, b / k, "ply")
                sheet.text(sx + (px + a / 2) / k, yy + (py + b / 2) / k + 1, "%s %s x %s" % (pid, fmt(a), fmt(b)), 2.2)
        yy += sheet_size[1] / k + 8
    return yy


def nameplate(pack, revision, title, rows, status, param_hash, w=120, h=70):
    """A small plate to print, laminate and fix to the built object."""
    s = Sheet("%s revision %s: nameplate" % (pack, revision), w, h)
    s.rect(2, 2, w - 4, h - 4, "frame")
    s.text(6, 10, title, 3.6, "start", "t b")
    s.text(6, 16, "%s revision %s. Applied Commons." % (pack, revision), 2.8, "start")
    s.lines(6, 23, rows, 2.6)
    s.text(6, h - 9, status, 2.6, "start", "warn")
    s.text(6, h - 5, "Parameters %s." % param_hash, 2.2, "start")
    return s
