# SPDX-License-Identifier: GPL-3.0-or-later
"""Method records: every public calculation carries its basis, units, assumptions and limits."""

METHODS = {}

FIELDS = ("basis", "inputs", "output", "assumptions", "limits", "limitations", "status", "history")

STATUS = "implemented; regression-tested against the pack calculations it replaces; not independently reviewed"
HISTORY = ("1 (2026-12-17): lifted from the AC-BP pack calculations",)


class OutOfScope(ValueError):
    """An input lies outside the range the method's basis covers."""


def method(basis, inputs, output, assumptions=(), limits=(), limitations=(), status=STATUS, history=HISTORY):
    def wrap(fn):
        name = "%s.%s" % (fn.__module__.rsplit(".", 1)[-1], fn.__name__)
        fn.method = {"name": name, "basis": basis, "inputs": dict(inputs), "output": output,
                     "assumptions": list(assumptions), "limits": list(limits),
                     "limitations": list(limitations), "status": status, "history": list(history),
                     "summary": (fn.__doc__ or "").strip().split("\n")[0]}
        METHODS[name] = fn
        return fn
    return wrap


def scope(ok, message, allow):
    """Raise OutOfScope unless the input is in range or extrapolation is allowed; return True if extrapolated."""
    if ok:
        return False
    if not allow:
        raise OutOfScope(message)
    return True
