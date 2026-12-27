"""When a capability-map level counts as met (QA release 2026-12-13).

One implementation for the API, the export and ops/qa: no imports from the
rest of the app, so the QA scripts load it on their own.

A level's rule is an expression over capability codes (or node keys):
  "code"                                   that capability
  {"all": [e, ...]}                        every part (ALL)
  {"any": [e, ...]}                        at least one part (ANY)
  {"if": {"condition": text, "then": e}}   e applies only when the condition holds (IF)
  {"per": {"set": name, "each": e}}        e holds for every member of the map's set (PER)
BENEFITS_FROM and FEEDBACK are dependency kinds, never parts of a gate.

Within a PER, a capability counts for a member only where the map's node
for it covers that member (its scope) and the observation says it covers it:
a root cellar does not keep meat because someone records that it does
(Phase 1, 2026-12-27).

A level is satisfied only within a stated operating envelope where every
required capability has an operating implementation with evidence specific
to it, every capacity, criterion and reliability value that applies has an
evidenced or calculated value that meets its target, every PER set is
covered member by member, every IF condition is established, and every
safety-critical capability has the approval its jurisdiction requires. A
design, a tool, a route, general evidence about a technology or a finished
research task is never enough, and an unknown is never a pass.

A value with a condition applies only where the condition holds (chlorine
only in a chlorinated supply). A measured value that misses its target
means the outcome is not achieved: not satisfied, whatever else passes.
Partially satisfied is a PER set covered for some members, none failing.
"""
from __future__ import annotations

from typing import Any

LEVELS = ("minimum", "baseline", "improved")
OPS = ("all", "any", "if", "per")
#: How a value is known (release section 7).
VALUE_STATES = ("evidenced", "calculated", "estimated", "assumed", "unknown", "n/a")
#: How a measured value is compared with its target ("pass" criteria use = 1).
COMPARE = {">=": lambda v, t: v >= t, "<=": lambda v, t: v <= t, "=": lambda v, t: v == t,
           "<": lambda v, t: v < t, ">": lambda v, t: v > t}
#: What a complete level definition states (release section 4.2). The
#: required, conditional and alternative capabilities are the level's rule.
LEVEL_FIELDS = ("outcome", "demand", "conditions", "capacity", "criteria", "safety",
                "verification", "evidence", "unknowns")
STATES = ("acceptance criteria incomplete", "acceptance criteria defined",
          "implementation route selected", "implementation available", "validation pending",
          "partially satisfied", "satisfied within a defined operating envelope",
          "not satisfied", "unknown")
#: Approval steps, weakest first (release section 12). AI research,
#: calculations and packs never stand in for the later steps.
APPROVALS = ("research evidence", "preliminary design", "engineering verification",
             "competent-person review", "regulatory approval", "physical testing",
             "operational authorisation")
DEFAULT_SAFETY_APPROVAL = "competent-person review"


def leaves(expr: Any) -> list[str]:
    """Every capability (or node key) an expression names; a malformed
    expression is a ValueError."""
    if isinstance(expr, str):
        if not expr.strip():
            raise ValueError("an empty reference")
        return [expr]
    if not isinstance(expr, dict) or len(expr) != 1:
        raise ValueError(f"not a rule expression: {str(expr)[:80]}")
    (op, val), = expr.items()
    if op not in OPS:
        raise ValueError(f"not a rule expression: unknown operator {op!r}")
    if op in ("all", "any"):
        if not isinstance(val, list) or not val:
            raise ValueError(f"an {op} needs a non-empty list")
        return [r for v in val for r in leaves(v)]
    if op == "if":
        if not isinstance(val, dict) or not str(val.get("condition") or "").strip() \
                or "then" not in val:
            raise ValueError("an if needs a condition and then")
        return leaves(val["then"])
    if not isinstance(val, dict) or not str(val.get("set") or "").strip() or "each" not in val:
        raise ValueError("a per needs a set and each")
    return leaves(val["each"])


def sets_named(expr: Any) -> list[str]:
    """The sets a PER in the expression ranges over."""
    if isinstance(expr, str):
        return []
    (op, val), = expr.items()
    if op in ("all", "any"):
        return [s for v in val for s in sets_named(v)]
    if op == "if":
        return sets_named(val["then"])
    return [val["set"], *sets_named(val["each"])]


def mandatory(expr: Any) -> set[str]:
    """Codes required unconditionally: inside all, outside any, if and per."""
    if isinstance(expr, str):
        return {expr}
    (op, val), = expr.items()
    if op == "all":
        return set().union(*(mandatory(v) for v in val))
    return set()


def rename(expr: Any, name) -> Any:
    """The expression with each leaf passed through name()."""
    if isinstance(expr, str):
        return name(expr)
    (op, val), = expr.items()
    if op in ("all", "any"):
        return {op: [rename(v, name) for v in val]}
    if op == "if":
        return {"if": {"condition": str(val["condition"]).strip(), "then": rename(val["then"], name)}}
    return {"per": {"set": str(val["set"]).strip(), "each": rename(val["each"], name)}}


def missing_fields(level: dict | None) -> list[str]:
    level = level or {}
    return [f for f in LEVEL_FIELDS if not level.get(f)]


def level_state(level: dict | None) -> str:
    """The state of a level with nothing yet observed: its definition is
    either incomplete or defined. Observation records move it further
    (evaluate_level)."""
    return STATES[0] if missing_fields(level) else STATES[1]


def evaluate_level(level: dict, rule: Any, observed: dict | None, sets: dict | None = None,
                   conditions: dict | None = None,
                   scope: dict | None = None) -> tuple[str, list[str]]:
    """The acceptance state of one level, and the reasons for it.

    level: the definition (LEVEL_FIELDS); capacity, criteria and reliability
      are lists of {metric, target, compare (COMPARE), state, condition}.
    rule: the level's expression over capability codes.
    observed: {"capabilities": {code: {"route", "implementation",
      "operating": bool, "evidence": "specific"|"general"|None,
      "covers": {set: [members]}, "safety_critical": bool,
      "approval": one of APPROVALS, "approval_required": one of APPROVALS}},
      "measurements": {metric: {"value": number|None, "state": VALUE_STATES}},
      "envelope": the operating envelope the observations hold for}
    sets: {name: [members]} for PER; conditions: {condition: bool} for IF
      and for values with a condition.
    scope: {capability code or node key: {set: [members]}}, the map's node
      covers: given, a capability serves a PER member only inside its scope,
      whatever the observation says; a capability with no scope for a set
      serves none of it. Without it, the observation alone says what each covers.
    """
    sets = sets or {}
    conditions = conditions or {}
    observed = observed or {}
    why: list[str] = []
    missing = missing_fields(level)
    if missing:
        return STATES[0], ["definition missing " + ", ".join(missing)]
    caps = observed.get("capabilities") or {}
    if not caps and not observed.get("measurements"):
        return STATES[1], ["nothing observed"]

    def has(code: str, member: tuple[str, str] | None = None) -> bool:
        o = caps.get(code) or {}
        if not (o.get("implementation") and o.get("operating")):
            return False            # a design, tool or route alone is not the capability
        if member:
            s, x = member
            if scope is not None and x not in ((scope.get(code) or {}).get(s) or []):
                return False        # outside what the map lets this capability serve
            return x in (o.get("covers") or {}).get(s, [])
        return True

    partial_per: list[str] = []

    def met(expr: Any, member: tuple[str, str] | None = None) -> bool | None:
        """True, False, or None when a condition or set is not established."""
        if isinstance(expr, str):
            return has(expr, member)
        (op, val), = expr.items()
        if op in ("all", "any"):
            parts = [met(v, member) for v in val]
            if op == "all":
                return False if False in parts else (None if None in parts else True)
            return True if True in parts else (None if None in parts else False)
        if op == "if":
            c = conditions.get(val["condition"])
            if c is None:
                return None          # condition not established: unknown, never a pass
            return met(val["then"], member) if c else True
        members = sets.get(val["set"])
        if not members:
            return None              # the set is undefined: it cannot be covered
        parts = [met(val["each"], (val["set"], x)) for x in members]
        if True in parts and not all(p is True for p in parts):
            partial_per.append(val["set"])
        return False if False in parts else (None if None in parts else True)

    topo = met(rule)
    refs = set(leaves(rule))
    selected = [c for c in refs if (caps.get(c) or {}).get("route")]
    available = [c for c in refs if has(c)]
    if topo is None:
        why.append("a condition or set is not established")
    elif not topo:
        why.append("required capabilities not all operating")
    if partial_per:
        why.append("PER set covered only in part: " + ", ".join(partial_per))
    general = [c for c in refs if has(c) and caps[c].get("evidence") != "specific"]
    if general:
        why.append("only general or no evidence for " + ", ".join(sorted(general)))
    unsafe = []
    for c in sorted(refs):
        o = caps.get(c) or {}
        if o.get("safety_critical") and has(c):
            need = o.get("approval_required") or DEFAULT_SAFETY_APPROVAL
            got = o.get("approval")
            if got not in APPROVALS or APPROVALS.index(got) < APPROVALS.index(need):
                unsafe.append(c)
    if unsafe:
        why.append("safety approval missing for " + ", ".join(unsafe))
    meas = observed.get("measurements") or {}
    unknown, failed = [], []
    for c in [*(level.get("capacity") or []), *(level.get("criteria") or []),
              *(level.get("reliability") or [])]:
        if c.get("state") == "n/a":
            continue
        if c.get("condition"):
            applies = conditions.get(c["condition"])
            if applies is False:
                continue                         # not this situation's value
            if applies is None:
                unknown.append(f"{c.get('metric')} (not established whether {c['condition']})")
                continue
        m = meas.get(c.get("metric")) or {}
        v, st = m.get("value"), m.get("state")
        if v is None or st not in ("evidenced", "calculated") or c.get("target") is None:
            unknown.append(c.get("metric"))      # an unknown is never a pass
            continue
        cmp = c.get("compare") or ">="
        ok = COMPARE.get(cmp, COMPARE[">="])(v, c["target"])
        if not ok:
            failed.append(c.get("metric"))
    if unknown:
        why.append("not measured, not evidenced or target unknown: "
                   + ", ".join(dict.fromkeys(map(str, unknown))))
    if failed:
        why.append("target not met: " + ", ".join(dict.fromkeys(map(str, failed))))
    envelope = observed.get("envelope")
    if topo is True and envelope and not (general or unsafe or unknown or failed):
        return STATES[6], why
    if failed:
        return STATES[7], why
    if topo is None:
        return STATES[8], why
    if topo is False:
        if partial_per:
            return STATES[5], why
        if available:
            return STATES[3], why
        return (STATES[2] if selected else STATES[1]), why
    if not envelope:
        why.append("no operating envelope stated")
    return STATES[4], why
