"""Corrections of the capability-map QA release (2026-12-13, phase C).

Each map's corrections are declared once (fix_*.py) against the records AC
holds: complete level definitions, corrected rules, sets for PER, site text
moved to the site profile, and bounded research tasks for every value not
yet known. apply_qa.py applies them to an export, re-runs the QA checker on
the result and only then posts them. Nothing here invents a value: a target
without a source is unknown and names the task that resolves it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-13"))
import maps_common as mc  # noqa: E402  (FORBIDDEN_SHA256, DESK, FIELD)

PROPOSED_BY = "Claude Code (claude-opus-5-5), map QA release 2026-12-13"
SITE = "proving-ground-estonia"
#: Maps are universal; the law that applies is that of the place of use.
JURISDICTION = ("Where it is applied. The proving ground's is Estonia (EU): see its site "
                "profile.")
UNIVERSAL = ("Any household or small community; written for temperate and cold climates "
             "with freezing winters. A site's conditions come from its site profile.")
HELD = "held until the maintainer opens targeted research (map QA release, 2026-12-13)"
EVIDENCE = ("Published sources of the kinds its boundaries name, each cited with a locator "
            "(page, table or section). Every value returned states how it is known: "
            "evidenced, calculated, estimated, assumed or unknown.")

FIXES: dict[str, "Fix"] = {}
TASKS: list[dict] = []


def Q(metric, target=None, unit="", compare=">=", state=None, source=None, locator="",
      basis="", research="", note=""):
    """A capacity, criterion or reliability value. Without a target it is
    unknown; with one its state must be given."""
    if target is None:
        state = state or "unknown"
    assert state, f"{metric}: a target needs its state"
    v = {"metric": metric, "target": target, "unit": unit, "compare": compare, "state": state,
         "basis": basis, "locator": locator, "research": research, "note": note}
    if source:
        v["source"] = source
    return v


def P(metric, basis, source=None, state="assumed", note=""):
    """A pass/fail criterion: met when observed as 1 (pass)."""
    return Q(metric, 1, "pass", "=", state, source=source, basis=basis, note=note)


def NA(metric, why):
    """A value that does not apply at this level."""
    return {"metric": metric, "target": None, "unit": "", "compare": ">=", "state": "n/a",
            "basis": why, "locator": "", "research": "", "note": ""}


def U(question, significance, research):
    return {"question": question, "significance": significance, "research": research}


def IF(condition, then):
    return {"if": {"condition": condition, "then": then}}


def PER(set_name, each):
    return {"per": {"set": set_name, "each": each}}


A, Y = mc.A, mc.Y


class Fix:
    def __init__(self, key, geography=UNIVERSAL, site=SITE, reopen=False):
        self.key, self.geography, self.site, self.reopen = key, geography, site, reopen
        self.levels, self.rules, self.nodes, self.sets, self.covers = {}, {}, {}, {}, {}
        self.added: list[dict] = []
        self.fields: dict = {}
        FIXES[key] = self

    def level(self, lv, *, outcome, demand, conditions, capacity, criteria, safety,
              verification, evidence, unknowns, reliability=(), jurisdiction=JURISDICTION,
              acceptance=None, note=None):
        d = {"outcome": outcome, "demand": demand, "conditions": conditions,
             "capacity": list(capacity), "criteria": list(criteria),
             "reliability": list(reliability), "safety": safety, "jurisdiction": jurisdiction,
             "verification": verification, "evidence": evidence, "unknowns": list(unknowns)}
        if acceptance is not None:
            d["acceptance"] = acceptance
        if note is not None:
            d["note"] = note
        self.levels[lv] = d
        return self

    def rule(self, lv, label, expr, note=""):
        """Replaces the level's rule. Leaves are node keys or capability codes."""
        self.rules[lv] = {"level": lv, "label": label, "expr": expr, "note": note}
        return self

    def node(self, key, optional=None, note=None):
        self.nodes[key] = {k: v for k, v in (("optional", optional), ("note", note))
                           if v is not None}
        return self

    def add(self, key, code, optional=False, note=""):
        """A node on a capability the map lacked (a named deficiency)."""
        self.added.append({"key": key, "capability": code, "optional": optional, "note": note,
                           "covers": {}})
        return self

    def set(self, name, members, basis="", note=""):
        self.sets[name] = {"members": list(members), "basis": basis, "note": note}
        return self

    def cover(self, node, set_name, members):
        self.covers.setdefault(node, {})[set_name] = list(members)
        return self

    def text(self, **fields):
        """Map fields replaced as given (boundary, users, assumptions...)."""
        self.fields.update(fields)
        return self


def T(fix, suffix, nodes, title, question, decision, deliverable, stop, *, inputs,
      acceptance, evidence=EVIDENCE, kind="capability-gap", priority=3, depends=(),
      reuses=(), boundaries=None):
    """A bounded research task (section 13), held until research reopens.
    Returns its key for a value's or unknown's research field."""
    key = f"map:{fix.key}:{suffix}"
    TASKS.append({
        "key": key, "kind": kind, "subject": "", "title": title, "priority": priority,
        "detail": {"map": fix.key, "node": ", ".join(nodes), "question": question,
                   "decision": decision, "inputs": inputs, "deliverable": deliverable,
                   "evidence": evidence, "acceptance": acceptance,
                   "boundaries": boundaries or (mc.FIELD if kind == "field-work" else mc.DESK),
                   "stop_condition": stop, "next_action": "Held: " + HELD,
                   "reviewer": "maintainer", "active": False, "held": HELD,
                   "stage": "map QA release", "reuses": list(reuses),
                   "depends_on": [d if ":" in d else f"map:{fix.key}:{d}" for d in depends]}})
    return key
