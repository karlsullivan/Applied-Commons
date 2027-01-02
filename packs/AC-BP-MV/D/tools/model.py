# SPDX-License-Identifier: GPL-3.0-or-later
"""The parametric model of an engineering pack revision (format ac-pack-model/1).

design/parameters.json holds the governing values. design/model.json places
every part and every named point of the design in one frame, each number a
value or an expression of those parameters, and states the geometric
conditions the design needs as checks. This module reads the two and derives,
the same way every time: the checks' results, a general arrangement drawing
(three views, SVG), an OpenSCAD and an STL model, and a parts list. It is
ordinary arithmetic: it runs no code from the pack.

    python3 model.py PACK_FOLDER            report; exit 1 on an error or a failing check
    python3 model.py PACK_FOLDER --write    also write the derived files
    python3 model.py --guide                the format, with a worked example

The folder holds design/parameters.json and design/model.json. The guide is
GUIDE below."""
import ast
import hashlib
import json
import math
import os
import sys

VERSION = "1"
FORMAT = "ac-pack-model/1"
#: Files derived from the model, relative to the pack folder ({code} is the
#: pack id's last part in upper case: AC-BP-HS -> HS).
DRAWING = "design/drawings/{code}-001-general-arrangement.svg"
STATUS = "DRAFT: not released for construction."
SCAD = "design/cad/model.scad"
STL = "design/cad/model.stl"
PARTS = "design/parts.csv"
REPORT = "design/model-report.md"
TOL = 1.0          # mm: parts closer than this touch
SIDES = 12         # a cylinder is drawn and exported as a prism of this many sides
FUNCTIONS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
             "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan,
             "atan2": math.atan2, "radians": math.radians, "degrees": math.degrees,
             "hypot": math.hypot, "round": round}

GUIDE = r'''# The pack model: design/model.json (format ac-pack-model/1)

One file places the whole design in space. Drawings, the CAD model and the parts list are
generated from it by model.py, and so are the checks that say whether the geometry works.

## Frame and numbers

One right-handed frame, millimetres. Say what the axes are in "frame" (for example: x along
the bench from its rear end, y across from the centreline, z up from the floor). The floor is
z = 0 unless "ground" says otherwise.

A number is a value (95) or an expression in a string that starts with "=":

    "=seat.height + bridge.rise"      parameters from design/parameters.json, by their path
    "=H - 47"                         a name defined in "let"
    "=P.pivot.z"                      a coordinate of a named point
    "=zmax('rail-l')"                 xmin xmax ymin ymax zmin zmax of a part listed earlier, by its id
    "=dist('pivot', 'foot-bar')"      the distance between two named points

"let" is worked out first, then "points", then "parts" in the order listed, then "checks":
a point may not use a part, a part may use points and the parts before it.

Operators + - * / ** and brackets; min max abs sqrt sin cos tan asin acos atan atan2 radians
degrees hypot round. Take every governing dimension from design/parameters.json. A value the
basis does not give goes in "let", with the reason in "notes".

## Parts

Every physical part once, where it sits when the design is assembled and at rest.

    {"id": "rail-l", "name": "Left rail", "material": "C24 softwood", "stock": "45 x 95",
     "shape": "box", "size": [1500, 45, 95], "at": [0, 60, 355]}

- box: "size" is its extent along x, y and z; "at" is its corner with the lowest x, y and z.
- cylinder: "diameter", "length", "axis" ("x", "y" or "z"); "at" is the centre of its end with
  the lowest coordinate along the axis.
- "rotate": {"axis": "y", "deg": 12, "about": [x, y, z]} turns the part about a line parallel
  to that axis through "about" (right-handed; without "about", through "at"). Use it for a
  splayed leg, a ramp or a lever arm.
- "mirror": "y" adds the same part mirrored in the plane y = 0 (id with "-m"). Also "x".
- "stock" is the section or size as bought; "material" the grade or species.

Parts must bear on each other as they would when built: a part that touches nothing is
reported. Two boxes may share space only where one is let into the other; list those pairs
in "joints": [["leg-fl", "rail-l"]].

## Points and checks

"points" names the places the function depends on: pivots, contact points, the foot bar, the
user's reach. "checks" states every geometric condition the design needs, each an expression
that is true when the condition holds:

    {"id": "C2", "what": "the head contact is above the bridge by the work thickness",
     "expr": "=P.head.z - P.bridge.z >= 0 and P.head.z - P.bridge.z <= work.max_thickness"}

Write a check for each clearance, reach, travel and bearing condition, and for every
dimension the design basis states (overall length, seat height, lever ratio). A check that
fails is fixed in the geometry or raised as a gap: never deleted.

## Worked example

A bench with two rails on four legs and a pivoted clamp arm.

    {
     "format": "ac-pack-model/1",
     "units": "mm",
     "frame": "x along the bench from its rear end, y across from the centreline, z up from the floor",
     "let": {"H": "=seat.height", "rail_top": "=H - seat.thickness"},
     "notes": {"H": "the reference seat height: the middle of the range in the basis"},
     "points": {
      "pivot": ["=bench.length - 250", 0, "=rail_top - 47"],
      "head": ["=P.pivot.x", 0, "=P.pivot.z + clamp.head_arm"],
      "foot-bar": ["=P.pivot.x", 0, "=P.pivot.z - clamp.foot_arm"]
     },
     "parts": [
      {"id": "rail", "name": "Rail", "material": "C24 softwood", "stock": "45 x 95", "shape": "box",
       "size": ["=bench.length", 45, 95], "at": [0, 50, "=rail_top - 95"], "mirror": "y"},
      {"id": "leg-rear", "name": "Rear leg", "material": "C24 softwood", "stock": "45 x 95", "shape": "box",
       "size": [95, 45, "=rail_top - 95"], "at": [100, 50, 0], "mirror": "y"},
      {"id": "leg-front", "name": "Front leg", "material": "C24 softwood", "stock": "45 x 95", "shape": "box",
       "size": [95, 45, "=rail_top - 95"], "at": ["=bench.length - 195", 50, 0], "mirror": "y"},
      {"id": "seat", "name": "Seat board", "material": "C24 softwood", "stock": "45 x 195", "shape": "box",
       "size": [600, 195, "=seat.thickness"], "at": [50, -97.5, "=rail_top"]},
      {"id": "arm", "name": "Clamp arm", "material": "ash", "stock": "45 x 70", "shape": "box",
       "size": [70, 45, "=clamp.head_arm + clamp.foot_arm"],
       "at": ["=P.pivot.x - 35", -22.5, "=P.pivot.z - clamp.foot_arm"]},
      {"id": "pin", "name": "Pivot bolt M10", "material": "steel 8.8", "stock": "M10 x 200", "shape": "cylinder",
       "diameter": 10, "length": 200, "axis": "y", "at": ["=P.pivot.x", -100, "=P.pivot.z"]}
     ],
     "checks": [
      {"id": "C1", "what": "the pivot is below the head contact", "expr": "=P.pivot.z < P.head.z"},
      {"id": "C2", "what": "the foot bar is 100 to 250 above the floor",
       "expr": "=P['foot-bar'].z >= 100 and P['foot-bar'].z <= 250"},
      {"id": "C3", "what": "lever ratio as the basis states it",
       "expr": "=abs(clamp.foot_arm / clamp.head_arm - clamp.lever_ratio) < 0.05"},
      {"id": "C4", "what": "the seat top is at the seat height", "expr": "=zmax('seat') == seat.height"}
     ]
    }

A point whose name has a hyphen is written P['foot-bar'].z; other names as P.pivot.z.
'''


def example() -> str:
    """The guide's worked example, as the text of a design/model.json."""
    block = GUIDE.split("## Worked example", 1)[1]
    return "\n".join(ln[4:] for ln in block.splitlines() if ln.startswith("    ")) + "\n"


class ModelError(ValueError):
    """The model cannot be read: a number, a name or a shape is wrong."""


# ---- expressions -------------------------------------------------------------------

class _Points:
    def __init__(self, points):
        self._p = points

    def get(self, name):
        if name not in self._p:
            raise ModelError(f"no point named {name!r}")
        return self._p[name]


def _param(params, path):
    """A parameter by its dotted path: nested objects, or one flat dotted key; an
    object with "value" stands for its value."""
    node = params
    if path in params:
        node = params[path]
    else:
        for key in path.split("."):
            if isinstance(node, dict) and "value" in node and key not in node:
                node = node["value"]
            if not isinstance(node, dict) or key not in node:
                raise ModelError(f"{path!r} is not in design/parameters.json or 'let'")
            node = node[key]
    if isinstance(node, dict) and "value" in node:
        node = node["value"]
    if isinstance(node, bool) or not isinstance(node, (int, float)):
        raise ModelError(f"parameter {path!r} is not a number")
    return node


class _Scope:
    def __init__(self, params):
        self.params, self.let, self.points, self.boxes = params, {}, {}, {}

    def name(self, dotted):
        if dotted in self.let:
            return self.let[dotted]
        return _param(self.params, dotted)

    def bbox(self, part, axis, hi):
        if part not in self.boxes:
            raise ModelError(f"no part with id {part!r}")
        return self.boxes[part][1 if hi else 0][axis]

    def call(self, fn, args):
        if fn in ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax"):
            if len(args) != 1 or not isinstance(args[0], str):
                raise ModelError(f"{fn}() takes one part id in quotes")
            return self.bbox(args[0], "xyz".index(fn[0]), fn.endswith("max"))
        if fn == "dist":
            if len(args) != 2 or not all(isinstance(a, str) for a in args):
                raise ModelError("dist() takes two point names in quotes")
            a, b = (_Points(self.points).get(n) for n in args)
            return math.dist(a, b)
        if fn not in FUNCTIONS:
            raise ModelError(f"no function {fn}()")
        if any(isinstance(a, str) for a in args):
            raise ModelError(f"{fn}() takes numbers")
        return FUNCTIONS[fn](*args)


_BIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b, ast.Mod: lambda a, b: a % b}
_CMP = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b,
        ast.GtE: lambda a, b: a >= b, ast.Eq: lambda a, b: abs(a - b) <= 1e-6,
        ast.NotEq: lambda a, b: abs(a - b) > 1e-6}


def _dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return None, None
    parts.append(node.id)
    return list(reversed(parts)), node


def _eval(node, scope):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float, str)):
            raise ModelError(f"{node.value!r} is not a number")
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        a, b = _eval(node.left, scope), _eval(node.right, scope)
        if isinstance(a, str) or isinstance(b, str):
            raise ModelError("text is only for part ids and point names")
        return _BIN[type(node.op)](a, b)
    if isinstance(node, ast.UnaryOp):
        v = _eval(node.operand, scope)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        if isinstance(node.op, ast.Not):
            return not v
    if isinstance(node, ast.BoolOp):
        values = [_eval(v, scope) for v in node.values]
        return all(values) if isinstance(node.op, ast.And) else any(values)
    if isinstance(node, ast.Compare):
        left = _eval(node.left, scope)
        for op, right_node in zip(node.ops, node.comparators):
            right = _eval(right_node, scope)
            if type(op) not in _CMP:
                raise ModelError("that comparison is not supported")
            if not _CMP[type(op)](left, right):
                return False
            left = right
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        return scope.call(node.func.id, [_eval(a, scope) for a in node.args])
    # P.name.x and P['a-name'].x
    if isinstance(node, ast.Attribute) and node.attr in ("x", "y", "z"):
        inner = node.value
        name = None
        if isinstance(inner, ast.Attribute) and isinstance(inner.value, ast.Name) and inner.value.id == "P":
            name = inner.attr
        elif (isinstance(inner, ast.Subscript) and isinstance(inner.value, ast.Name) and inner.value.id == "P"
              and isinstance(inner.slice, ast.Constant) and isinstance(inner.slice.value, str)):
            name = inner.slice.value
        if name is not None:
            return _Points(scope.points).get(name)["xyz".index(node.attr)]
    if isinstance(node, (ast.Name, ast.Attribute)):
        parts, _ = _dotted(node)
        if parts:
            return scope.name(".".join(parts))
    raise ModelError("that expression is not supported")


def value(v, scope, what="a value", number=True):
    """A model value: a number as it stands, or '=expression' evaluated."""
    if isinstance(v, bool):
        raise ModelError(f"{what}: {v!r} is not a number")
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and v.startswith("="):
        try:
            out = _eval(ast.parse(v[1:].strip(), mode="eval").body, scope)
        except ModelError as e:
            raise ModelError(f"{what}: {v!r}: {e}") from e
        except (SyntaxError, ZeroDivisionError, ValueError, TypeError, OverflowError) as e:
            raise ModelError(f"{what}: {v!r}: {type(e).__name__}: {e}") from e
        if number and (isinstance(out, (bool, str)) or not math.isfinite(out)):
            raise ModelError(f"{what}: {v!r} does not give a number")
        return float(out) if number else out
    raise ModelError(f"{what}: {v!r} is neither a number nor an '=expression'")


# ---- geometry ----------------------------------------------------------------------

def _rot(p, axis, deg, about):
    a, c, s = "xyz".index(axis), math.cos(math.radians(deg)), math.sin(math.radians(deg))
    i, j = (a + 1) % 3, (a + 2) % 3
    q = [p[k] - about[k] for k in range(3)]
    r = list(q)
    r[i], r[j] = q[i] * c - q[j] * s, q[i] * s + q[j] * c
    return [r[k] + about[k] for k in range(3)]


def _solid(part, scope, where):
    """A part's vertices and faces (lists of vertex numbers) before rotation."""
    shape = part.get("shape")
    at = _vec(part.get("at"), scope, f"{where} at")
    if shape == "box":
        size = _vec(part.get("size"), scope, f"{where} size")
        if min(size) <= 0:
            raise ModelError(f"{where}: size {size} must be positive")
        v = [[at[0] + dx * size[0], at[1] + dy * size[1], at[2] + dz * size[2]]
             for dz in (0, 1) for dy in (0, 1) for dx in (0, 1)]
        faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        dims = sorted(size, reverse=True)
        return v, faces, {"length": dims[0], "width": dims[1], "thickness": dims[2]}, at
    if shape == "cylinder":
        d = value(part.get("diameter"), scope, f"{where} diameter")
        length = value(part.get("length"), scope, f"{where} length")
        axis = part.get("axis")
        if axis not in ("x", "y", "z") or d <= 0 or length <= 0:
            raise ModelError(f"{where}: a cylinder needs a positive diameter and length and an axis x, y or z")
        a = "xyz".index(axis)
        i, j = (a + 1) % 3, (a + 2) % 3
        v = []
        for end in (0.0, length):
            for n in range(SIDES):
                p = list(at)
                p[a] += end
                p[i] += d / 2 * math.cos(2 * math.pi * n / SIDES)
                p[j] += d / 2 * math.sin(2 * math.pi * n / SIDES)
                v.append(p)
        faces = [list(range(SIDES)), list(range(SIDES, 2 * SIDES))]
        faces += [[n, (n + 1) % SIDES, SIDES + (n + 1) % SIDES, SIDES + n] for n in range(SIDES)]
        return v, faces, {"length": length, "width": d, "thickness": None}, at
    raise ModelError(f"{where}: shape must be 'box' or 'cylinder'")


def _vec(v, scope, what):
    if not isinstance(v, (list, tuple)) or len(v) != 3:
        raise ModelError(f"{what}: give [x, y, z]")
    return [value(c, scope, what) for c in v]


def _bbox(vertices):
    return ([min(p[k] for p in vertices) for k in range(3)], [max(p[k] for p in vertices) for k in range(3)])


def resolve(parameters: dict, model: dict) -> dict:
    """The model with every number worked out: points, parts (vertices, faces,
    box), the checks' results, and what the tool itself found. Errors mean the
    model cannot be drawn; warnings and failing checks mean it does not yet work."""
    out = {"errors": [], "warnings": [], "points": {}, "parts": [], "checks": [], "let": {}}
    err = out["errors"].append
    if not isinstance(model, dict) or model.get("format") != FORMAT:
        err(f"format must be {FORMAT!r}")
        return out
    if not isinstance(parameters, dict):
        err("design/parameters.json must be one JSON object")
        return out
    scope = _Scope(parameters)
    for name, v in (model.get("let") or {}).items():
        try:
            scope.let[name] = value(v, scope, f"let {name}")
        except ModelError as e:
            err(str(e))
    out["let"] = dict(scope.let)
    for name, v in (model.get("points") or {}).items():
        try:
            scope.points[name] = _vec(v, scope, f"point {name}")
        except ModelError as e:
            err(str(e))
    out["points"] = {k: [round(c, 3) for c in p] for k, p in scope.points.items()}
    ground = 0.0
    try:
        ground = value(model.get("ground", 0), scope, "ground")
    except ModelError as e:
        err(str(e))
    seen = set()
    for n, part in enumerate(model.get("parts") or [], 1):
        pid = part.get("id") if isinstance(part, dict) else None
        where = f"part {pid or n}"
        if not isinstance(part, dict) or not isinstance(pid, str) or not pid:
            err(f"{where}: needs an id")
            continue
        try:
            vertices, faces, dims, at = _solid(part, scope, where)
            rot = part.get("rotate")
            if rot:
                if rot.get("axis") not in ("x", "y", "z"):
                    raise ModelError(f"{where}: rotate needs an axis x, y or z")
                deg = value(rot.get("deg"), scope, f"{where} rotate deg")
                about = _vec(rot["about"], scope, f"{where} rotate about") if "about" in rot else at
                vertices = [_rot(p, rot["axis"], deg, about) for p in vertices]
            copies = [(pid, vertices)]
            mirror = part.get("mirror")
            if mirror:
                if mirror not in ("x", "y"):
                    raise ModelError(f"{where}: mirror is 'x' or 'y'")
                k = "xy".index(mirror)
                copies.append((pid + "-m", [[-p[i] if i == k else p[i] for i in range(3)] for p in vertices]))
        except ModelError as e:
            err(str(e))
            continue
        for cid, vs in copies:
            if cid in seen:
                err(f"part id {cid!r} is used twice")
                continue
            seen.add(cid)
            lo, hi = _bbox(vs)
            scope.boxes[cid] = (lo, hi)
            out["parts"].append({
                "id": cid, "name": str(part.get("name") or cid), "material": str(part.get("material") or ""),
                "stock": str(part.get("stock") or ""), "shape": part["shape"], "rotated": bool(part.get("rotate")),
                "length": round(dims["length"], 1), "width": round(dims["width"], 1),
                "thickness": None if dims["thickness"] is None else round(dims["thickness"], 1),
                "vertices": [[round(c, 3) for c in p] for p in vs], "faces": faces,
                "box": ([round(c, 3) for c in lo], [round(c, 3) for c in hi])})
    if not out["parts"] and not out["errors"]:
        err("the model has no parts")
    for n, chk in enumerate(model.get("checks") or [], 1):
        cid = str((chk or {}).get("id") or f"C{n}")
        row = {"id": cid, "what": str((chk or {}).get("what") or ""), "expr": str((chk or {}).get("expr") or ""),
               "pass": False, "detail": ""}
        try:
            got = value(row["expr"], scope, f"check {cid}", number=False)
            if not isinstance(got, bool):
                row["detail"] = f"gives {got!r}: a check must be a comparison"
            else:
                row["pass"] = got
        except ModelError as e:
            row["detail"] = str(e)
        out["checks"].append(row)
    if out["parts"]:
        lo, hi = _bbox([p for part in out["parts"] for p in part["vertices"]])
        out["envelope"] = {"min": [round(c, 1) for c in lo], "max": [round(c, 1) for c in hi],
                           "size": [round(hi[k] - lo[k], 1) for k in range(3)]}
        out["warnings"] += _found(out["parts"], model.get("joints") or [], ground)
    return out


def _gap(a, b):
    """How far apart two boxes are (0 when they touch or overlap) and the volume
    they share."""
    gap, share = 0.0, 1.0
    for k in range(3):
        over = min(a[1][k], b[1][k]) - max(a[0][k], b[0][k])
        gap = max(gap, -over)
        share *= max(over, 0.0)
    return gap, share


def _found(parts, joints, ground):
    """What the tool finds without being asked: parts that touch nothing, parts
    below the floor, and boxes that occupy the same space outside a joint."""
    said = []
    allowed = {frozenset(j) for j in joints if isinstance(j, (list, tuple)) and len(j) == 2}
    for p in parts:
        if p["box"][0][2] < ground - TOL:
            said.append(f"{p['id']} goes {round(ground - p['box'][0][2], 1)} mm below the floor")
        on_floor = p["box"][0][2] <= ground + TOL
        if not on_floor and not any(_gap(p["box"], q["box"])[0] <= TOL for q in parts if q is not p):
            said.append(f"{p['id']} touches no other part and does not stand on the floor")
    for i, p in enumerate(parts):
        for q in parts[i + 1:]:
            if p["rotated"] or q["rotated"] or p["shape"] != "box" or q["shape"] != "box":
                continue
            share = _gap(p["box"], q["box"])[1]
            if share > 1000 and frozenset((p["id"], q["id"])) not in allowed:
                said.append(f"{p['id']} and {q['id']} occupy the same space ({round(share / 1000, 1)} cm3) "
                            "and are not listed as a joint")
    return said


# ---- derived files -----------------------------------------------------------------

def parts_csv(res) -> str:
    """The parts list: identical parts on one line, by material, stock and length."""
    groups = {}
    for p in res["parts"]:
        key = (p["material"], p["stock"], p["shape"], p["length"], p["width"], p["thickness"], p["name"])
        groups.setdefault(key, []).append(p["id"])
    rows = ["item,qty,name,material,stock,shape,length_mm,width_mm,thickness_mm,parts"]
    order = sorted(groups, key=lambda k: (k[0], k[1], -k[3], k[6]))
    for n, key in enumerate(order, 1):
        material, stock, shape, length, width, thickness, name = key
        cells = [f"P{n:02d}", str(len(groups[key])), name, material, stock, shape, _n(length), _n(width),
                 "" if thickness is None else _n(thickness), " ".join(sorted(groups[key]))]
        rows.append(",".join('"' + c.replace('"', '""') + '"' if any(x in c for x in ',"\n') else c
                             for c in cells))
    return "\n".join(rows) + "\n"


def _n(x) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}"


def _esc(text) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def drawing_svg(res, pack: str, revision: str, title: str) -> str:
    """Three views of the model on an A3 sheet: elevations on x-z and y-z, plan on x-y."""
    lo, hi = res["envelope"]["min"], res["envelope"]["max"]
    size = [max(hi[k] - lo[k], 1.0) for k in range(3)]
    gap, margin, head = 30.0, 20.0, 12.0
    scale = min((420 - 2 * margin - gap) / (size[0] + size[1]), (297 - 2 * margin - gap - 34 - head) / (size[2] + size[1]))
    n = next((s for s in (1, 2, 2.5, 5, 10, 20, 25, 50, 100, 200) if 1 / s <= scale), 500)
    scale = 1 / n
    ox, oy = margin, margin + head
    views = {  # name: (horizontal axis, vertical axis, flip vertical, origin)
        "Side": (0, 2, True, (ox, oy)),
        "End": (1, 2, True, (ox + size[0] * scale + gap, oy)),
        "Plan": (0, 1, False, (ox, oy + size[2] * scale + gap)),
    }
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm" '
           'font-family="sans-serif" font-size="3.2">',
           f"<title>{_esc(pack)} revision {_esc(revision)}: general arrangement</title>",
           '<rect x="5" y="5" width="410" height="287" fill="#fff" stroke="#000" stroke-width="0.35"/>']
    for name, (h, v, flip, (x0, y0)) in views.items():
        def at(p, h=h, v=v, flip=flip, x0=x0, y0=y0):
            y = (hi[v] - p[v]) if flip else (p[v] - lo[v])
            return round(x0 + (p[h] - lo[h]) * scale, 2), round(y0 + y * scale, 2)
        lines = set()
        for part in res["parts"]:
            vs = part["vertices"]
            for face in part["faces"]:
                for i, a in enumerate(face):
                    p, q = at(vs[a]), at(vs[face[(i + 1) % len(face)]])
                    if p != q:
                        lines.add((min(p, q), max(p, q)))
        out.append(f'<g id="view-{name.lower()}" stroke="#111" stroke-width="0.25" fill="none">')
        out += [f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>' for a, b in sorted(lines)]
        out.append("</g>")
        for pname, p in sorted(res["points"].items()):
            x, y = at(p)
            out.append(f'<path d="M{x - 1.5} {y}H{x + 1.5}M{x} {y - 1.5}V{y + 1.5}" stroke="#c00" stroke-width="0.25"/>'
                       f'<text x="{x + 2}" y="{y - 1}" fill="#c00" font-size="2.6">{_esc(pname)}</text>')
        w, t = size[h] * scale, size[v] * scale
        label = f"{'Plan' if name == 'Plan' else 'Elevation'}: {'xyz'[h]} across, {'xyz'[v]} {'up' if flip else 'down'}"
        out.append(f'<text x="{x0}" y="{round(y0 - 3, 2)}" font-weight="bold">{label}</text>'
                   f'<text x="{round(x0 + w / 2, 2)}" y="{round(y0 + t + 6, 2)}" text-anchor="middle">'
                   f'{_n(size[h])} {"xyz"[h]}  ×  {_n(size[v])} {"xyz"[v]}</text>')
    fails = [c["id"] for c in res["checks"] if not c["pass"]]
    notes = [f"{_esc(title)}", f"{_esc(pack)} revision {_esc(revision)}: general arrangement, drawing "
             f"{_esc(pack.split('-')[-1])}-001", f"Scale 1:{_n(n)} on A3. Dimensions in millimetres. Overall "
             f"{_n(size[0])} x {_n(size[1])} x {_n(size[2])}.",
             "Generated from design/model.json and design/parameters.json by tools/model.py. Do not scale: "
             "use the dimensions in the parts list.",
             STATUS
             + (f" Model checks failing: {', '.join(fails)}." if fails else "")
             + (f" {len(res['warnings'])} thing(s) found by the tool: see design/model-report.md."
                if res["warnings"] else "")]
    for i, line in enumerate(notes):
        out.append(f'<text x="212" y="{round(264 + i * 5.2, 1)}"' + (' font-weight="bold" font-size="4"' if i == 0 else "")
                   + f">{line}</text>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def scad(res, pack: str, revision: str, title: str) -> str:
    lines = [f"// {pack} revision {revision}: {title}", "// Generated from design/model.json by tools/model.py. Millimetres.", ""]
    for p in res["parts"]:
        pts = ", ".join("[" + ", ".join(_f(c) for c in v) + "]" for v in p["vertices"])
        faces = ", ".join("[" + ", ".join(str(i) for i in f) + "]" for f in _outward(p))
        lines.append(f"// {p['id']}: {p['name']}")
        lines.append(f"polyhedron(points=[{pts}], faces=[{faces}]);")
    return "\n".join(lines) + "\n"


def _f(x) -> str:
    return f"{x:.3f}".rstrip("0").rstrip(".") if "." in f"{x:.3f}" else f"{x:.3f}"


def _outward(part):
    """The part's faces wound so that each normal points away from its centre
    (clockwise seen from outside, as OpenSCAD's polyhedron wants)."""
    vs = part["vertices"]
    c = [sum(v[k] for v in vs) / len(vs) for k in range(3)]
    out = []
    for face in part["faces"]:
        a, b, d = vs[face[0]], vs[face[1]], vs[face[2]]
        u, w = [b[k] - a[k] for k in range(3)], [d[k] - a[k] for k in range(3)]
        nrm = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        away = sum(nrm[k] * (a[k] - c[k]) for k in range(3))
        out.append(list(face) if away < 0 else list(reversed(face)))
    return out


def stl(res, pack: str, revision: str) -> str:
    lines = [f"solid {pack}-{revision}"]
    for p in res["parts"]:
        vs = p["vertices"]
        for face in _outward(p):
            face = list(reversed(face))  # counter-clockwise from outside
            for i in range(1, len(face) - 1):
                a, b, c = vs[face[0]], vs[face[i]], vs[face[i + 1]]
                u, w = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
                n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
                size = math.sqrt(sum(x * x for x in n)) or 1.0
                lines.append("facet normal " + " ".join(_f(x / size) for x in n))
                lines.append("outer loop")
                lines += ["vertex " + " ".join(_f(x) for x in v) for v in (a, b, c)]
                lines += ["endloop", "endfacet"]
    lines.append(f"endsolid {pack}-{revision}")
    return "\n".join(lines) + "\n"


def report_md(res, pack: str, revision: str, parameters_sha: str) -> str:
    out = [f"# Model report: {pack} revision {revision}", "",
           f"Generated by tools/model.py (model tool version {VERSION}) from design/model.json and "
           f"design/parameters.json (SHA-256 {parameters_sha[:12]}). The checks are the model's own "
           "statements of what the geometry must do; the tool works them out. Nothing here is a test of "
           "a built object.", ""]
    if res["errors"]:
        out += ["## Errors: the model cannot be drawn", ""] + [f"- {e}" for e in res["errors"]] + [""]
    if res.get("envelope"):
        s = res["envelope"]["size"]
        out += [f"Overall size: {_n(s[0])} x {_n(s[1])} x {_n(s[2])} mm (x, y, z). Parts: {len(res['parts'])}.", ""]
    out += ["## Checks", ""]
    if res["checks"]:
        out += ["| Check | What must hold | Expression | Result |", "|---|---|---|---|"]
        for c in res["checks"]:
            result = "pass" if c["pass"] else "FAIL" + (f": {c['detail']}" if c["detail"] else "")
            out.append(f"| {c['id']} | {c['what']} | `{c['expr'].replace('|', '/')}` | {result} |")
    else:
        out.append("The model states no checks.")
    out += ["", "## Found by the tool", ""]
    out += [f"- {w}" for w in res["warnings"]] or ["Nothing: every part bears on another or stands on the "
                                                   "floor, and no two boxes share space outside a listed joint."]
    if res["points"]:
        out += ["", "## Named points", "", "| Point | x | y | z |", "|---|---|---|---|"]
        out += [f"| {k} | {_n(p[0])} | {_n(p[1])} | {_n(p[2])} |" for k, p in sorted(res["points"].items())]
    return "\n".join(out) + "\n"


def code_of(pack: str) -> str:
    return pack.split("-")[-1].upper()


def derive(parameters_text: str, model_text: str, pack: str, revision: str, title: str) -> tuple[dict, dict]:
    """(resolved model, derived files by path). With errors there are no
    drawings, only the report."""
    res = resolve(json.loads(parameters_text), json.loads(model_text))
    sha = hashlib.sha256(parameters_text.encode("utf-8")).hexdigest()
    files = {REPORT: report_md(res, pack, revision, sha)}
    if not res["errors"]:
        files[DRAWING.format(code=code_of(pack))] = drawing_svg(res, pack, revision, title)
        files[SCAD] = scad(res, pack, revision, title)
        files[STL] = stl(res, pack, revision)
        files[PARTS] = parts_csv(res)
    return res, files


def summary(res) -> dict:
    """What a manifest and a reviewer need from the model's result."""
    return {"errors": res["errors"], "warnings": res["warnings"],
            "failing": [f"{c['id']}: {c['what']}" + (f" ({c['detail']})" if c["detail"] else "")
                        for c in res["checks"] if not c["pass"]],
            "checks": len(res["checks"]), "parts": len(res["parts"]),
            "size": (res.get("envelope") or {}).get("size")}


def main(argv) -> int:
    if "--guide" in argv:
        print(GUIDE)
        return 0
    folders = [a for a in argv[1:] if not a.startswith("--")]
    if len(folders) != 1:
        print(__doc__)
        return 2
    folder = folders[0]
    try:
        with open(os.path.join(folder, "design/parameters.json"), encoding="utf-8") as f:
            parameters = f.read()
        with open(os.path.join(folder, "design/model.json"), encoding="utf-8") as f:
            model = f.read()
        man = {}
        if os.path.exists(os.path.join(folder, "manifest.json")):
            with open(os.path.join(folder, "manifest.json"), encoding="utf-8") as f:
                man = json.load(f)
        res, files = derive(parameters, model, man.get("id") or "AC-BP-XX", man.get("revision") or "A",
                            man.get("title") or "draft")
    except (OSError, ValueError) as e:
        print(f"ERROR {type(e).__name__}: {e}")
        return 1
    s = summary(res)
    for e in s["errors"]:
        print("ERROR  ", e)
    for c in res["checks"]:
        print("pass   " if c["pass"] else "FAIL   ", c["id"], c["what"], ("(" + c["detail"] + ")") if c["detail"] else "")
    for w in s["warnings"]:
        print("FOUND  ", w)
    if s["size"]:
        print(f"{s['parts']} parts, overall {s['size'][0]} x {s['size'][1]} x {s['size'][2]} mm (x, y, z)")
    if "--write" in argv:
        for path, text in files.items():
            target = os.path.join(folder, path)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        print("wrote:", ", ".join(sorted(files)))
    return 1 if s["errors"] or s["failing"] or s["warnings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
