"""Map operations for closeout phase 7 (decisions.MAPS), shared by register.py
and apply.py so the approved register and the applied maps are the same."""
import copy

DAY = "2026-12-18"
PLACED = f"Placed {DAY} (closeout phase 7)."


def is_if(x):
    return isinstance(x, dict) and "if" in x


def refs(expr):
    """Capability codes and set names an expression names."""
    out = []
    if isinstance(expr, str):
        out.append(expr)
    elif isinstance(expr, list):
        for x in expr:
            out += refs(x)
    elif isinstance(expr, dict):
        if "if" in expr:
            out.append(expr["if"]["then"])
        elif "per" in expr:
            out += refs(expr["per"]["each"])
        else:
            for v in expr.values():
                out += refs(v)
    return out


def strip(expr, code):
    if isinstance(expr, list):
        return [strip(x, code) for x in expr
                if x != code and not (is_if(x) and x["if"]["then"] == code)]
    if isinstance(expr, dict):
        if "if" in expr:
            return expr
        return {k: strip(v, code) for k, v in expr.items()}
    return expr


def swap(expr, old, new):
    if isinstance(expr, list):
        return [swap(x, old, new) for x in expr]
    if isinstance(expr, dict):
        if "if" in expr:
            if expr["if"]["then"] == old:
                return {"if": {**expr["if"], "then": new}}
            return expr
        return {k: swap(v, old, new) for k, v in expr.items()}
    return new if expr == old else expr


def make_cond(expr, code, condition):
    """Every reference to code made conditional, with this condition."""
    if isinstance(expr, list):
        return [make_cond(x, code, condition) for x in expr]
    if isinstance(expr, dict):
        if "if" in expr:
            if expr["if"]["then"] == code:
                return {"if": {**expr["if"], "condition": condition}}
            return expr
        return {k: make_cond(v, code, condition) for k, v in expr.items()}
    if expr == code:
        return {"if": {"then": code, "condition": condition}}
    return expr


def replace_bare(expr, code, new):
    """A bare reference in the top-level list replaced by an expression."""
    return {**expr, "all": [copy.deepcopy(new) if x == code else x for x in expr["all"]]}


def any_add(expr, code, new):
    if isinstance(expr, list):
        return [any_add(x, code, new) for x in expr]
    if isinstance(expr, dict):
        if "if" in expr:
            return expr
        out = {k: any_add(v, code, new) for k, v in expr.items()}
        if isinstance(out.get("any"), list) and code in out["any"] and new not in out["any"]:
            out["any"] = out["any"] + [new]
        return out
    return expr


def dedupe(expr):
    if isinstance(expr, list):
        seen, out = [], []
        for x in expr:
            x = dedupe(x)
            if x in seen:
                continue
            seen.append(x)
            out.append(x)
        return out
    if isinstance(expr, dict):
        if "if" in expr:
            return expr
        return {k: dedupe(v) for k, v in expr.items()}
    return expr


_USED = {}  # map key -> node keys used before or during the migration (never reused)


def _node_key(m):
    used = _USED.setdefault(m["key"], set()) | {n["key"] for n in m["nodes"]}
    prefix = m["nodes"][0]["key"].rstrip("0123456789")
    nums = [int(k[len(prefix):]) for k in used if k.startswith(prefix) and k[len(prefix):].isdigit()]
    k = f"{prefix}{max(nums) + 1:02d}"
    _USED[m["key"]].add(k)
    return k


def _has(m, code):
    return any(n["capability"] == code for n in m["nodes"])


def _add_node(m, code, optional, note):
    if _has(m, code):
        for n in m["nodes"]:
            if n["capability"] == code:
                n["optional"] = n.get("optional") or optional
                if note:
                    n["note"] = note
        return
    m["nodes"].append({"key": _node_key(m), "capability": code, "optional": optional,
                       "note": note or PLACED, "covers": {}})


def apply_ops(need, ops, problems):
    """(need row fields changed, map) after the operations."""
    m = copy.deepcopy(need["map"])
    _USED[m["key"]] = {n["key"] for n in m["nodes"]}
    fields = {}
    key = m["key"]
    for op in ops:
        kind = op[0]
        if kind == "swap":
            _, old, new, note = op
            if not _has(m, old):
                problems.append(f"{key}: swap {old}: no node")
            if _has(m, new):
                # The kept node also covers what the dropped one covered.
                gone = [n for n in m["nodes"] if n["capability"] == old]
                m["nodes"] = [n for n in m["nodes"] if n["capability"] != old]
                for n in m["nodes"]:
                    if n["capability"] == new:
                        if note:
                            n["note"] = note
                        covers = n.setdefault("covers", {})
                        for g in gone:
                            for s, members in (g.get("covers") or {}).items():
                                covers[s] = covers.get(s, []) + [x for x in members if x not in covers.get(s, [])]
            else:
                for n in m["nodes"]:
                    if n["capability"] == old:
                        n["capability"] = new
                        n["note"] = note if note else n.get("note", "")
            for r in m["rules"]:
                r["expr"] = swap(r["expr"], old, new)
        elif kind == "strip":
            _, code = op
            if not _has(m, code):
                problems.append(f"{key}: strip {code}: no node")
            m["nodes"] = [n for n in m["nodes"] if n["capability"] != code]
            for r in m["rules"]:
                r["expr"] = strip(r["expr"], code)
        elif kind == "strip_level":
            _, code, level = op
            for r in m["rules"]:
                if r["level"] == level:
                    r["expr"] = strip(r["expr"], code)
        elif kind == "cond":
            _, code, condition, levels = op
            for r in m["rules"]:
                if r["level"] in levels:
                    if code not in refs(r["expr"]):
                        problems.append(f"{key}: cond {code}: not in {r['level']}")
                    r["expr"] = make_cond(r["expr"], code, condition)
            for n in m["nodes"]:
                if n["capability"] == code:
                    n["optional"] = True
        elif kind == "add":
            _, code, condition, levels, note = op
            _add_node(m, code, condition is not None, note)
            item = code if condition is None else {"if": {"then": code, "condition": condition}}
            for r in m["rules"]:
                if r["level"] in levels and code not in refs(r["expr"]):
                    r["expr"]["all"].append(copy.deepcopy(item))
        elif kind == "node":
            _, code, optional, note = op
            _add_node(m, code, optional, note)
        elif kind == "rules":
            for r in m["rules"]:
                if r["level"] in op[1]:
                    r["expr"] = {"all": copy.deepcopy(op[1][r["level"]])}
        elif kind == "replace_bare":
            _, level, code, new = op
            for r in m["rules"]:
                if r["level"] == level:
                    if code not in r["expr"]["all"]:
                        problems.append(f"{key}: replace_bare {code}: not bare at {level}")
                    r["expr"] = replace_bare(r["expr"], code, new)
        elif kind == "any_add":
            for r in m["rules"]:
                r["expr"] = any_add(r["expr"], op[1], op[2])
        elif kind == "note":
            _, code, text = op
            for n in m["nodes"]:
                if n["capability"] == code:
                    n["note"] = text
        elif kind == "threshold":
            _, level, text = op
            fields[f"{level}_threshold"] = text
            m.setdefault("thresholds", {}).setdefault(level, {})["outcome"] = text
        elif kind == "label":
            for r in m["rules"]:
                if r["level"] == op[1]:
                    r["label"] = op[2]
        elif kind == "assume":
            m["assumptions"] = (m.get("assumptions") or []) + [op[1]]
        elif kind == "external":
            m["external_dependencies"] = (m.get("external_dependencies") or []) + [op[1]]
        elif kind == "boundary":
            m["safety_boundary"] = ((m.get("safety_boundary") or "") + " " + op[1]).strip()
        elif kind == "metric":
            m["metrics"] = (m.get("metrics") or []) + [op[1]]
        elif kind == "accept":
            _, level, text = op
            t = m.setdefault("thresholds", {}).setdefault(level, {})
            t["acceptance"] = ((t.get("acceptance") or "") + " " + text).strip()
        elif kind == "set_basis":
            m["sets"][op[1]]["basis"] = op[2]
        elif kind == "field":
            m[op[1]] = op[2]
        else:
            problems.append(f"{key}: unknown operation {kind}")
    for r in m["rules"]:
        r["expr"] = dedupe(r["expr"])
    return fields, m


def check_map(m, active, problems):
    """Every rule reference is a node or a set; every node is an active capability."""
    nodes = {n["capability"] for n in m["nodes"]}
    sets = set((m.get("sets") or {}).keys())
    for n in m["nodes"]:
        if n["capability"] not in active:
            problems.append(f"{m['key']}: node {n['key']} names {n['capability']}, not active")
    keys = [n["key"] for n in m["nodes"]]
    if len(keys) != len(set(keys)):
        problems.append(f"{m['key']}: duplicate node keys")
    caps = [n["capability"] for n in m["nodes"]]
    if len(caps) != len(set(caps)):
        problems.append(f"{m['key']}: a capability has two nodes")
    for r in m["rules"]:
        for c in refs(r["expr"]):
            if c not in nodes and c not in sets:
                problems.append(f"{m['key']} {r['level']}: {c} has no node")


def fmt(expr):
    """A rule expression in words."""
    if isinstance(expr, str):
        return f"`{expr}`"
    if isinstance(expr, list):
        return ", ".join(fmt(x) for x in expr)
    if "if" in expr:
        return f"`{expr['if']['then']}` if {expr['if'].get('condition', '')}"
    if "per" in expr:
        return f"for each {expr['per']['set']}: {fmt(expr['per']['each'])}"
    if "any" in expr:
        return "any of (" + " | ".join(fmt(x) for x in expr["any"]) + ")"
    if "all" in expr:
        return "(" + fmt(expr["all"]) + ")"
    return str(expr)
