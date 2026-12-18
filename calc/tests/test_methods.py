# SPDX-License-Identifier: GPL-3.0-or-later
"""Every method carries its record, has a worked example, and METHODS.md is current."""
import inspect
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, CALC)
import accalc  # noqa: E402


def test_every_method_has_a_complete_record():
    assert len(accalc.METHODS) >= 25
    for name, fn in accalc.METHODS.items():
        m = fn.method
        for k in ("basis", "inputs", "output", "status", "history", "summary"):
            assert m[k], "%s has no %s" % (name, k)
        params = set(inspect.signature(fn).parameters)
        assert set(m["inputs"]) == params, "%s: inputs %s, parameters %s" % (name, sorted(m["inputs"]), sorted(params))
        assert "verified" not in m["status"].lower().replace("not independently", ""), name


def test_every_method_has_a_worked_example():
    src = open(os.path.join(HERE, "test_worked_examples.py"), encoding="utf-8").read()
    missing = [n for n in accalc.METHODS if ".%s(" % n.split(".")[1] not in src]
    assert not missing, "no worked example for %s" % missing


def test_every_method_has_a_title_equations_and_a_worked_example_that_runs():
    for name, fn in accalc.METHODS.items():
        m = fn.method
        assert m.get("title") and m.get("equations"), name
        x = m["example"]
        out = fn(**x["call"])
        if x.get("key") is not None:
            out = out[x["key"]]
        assert math.isclose(out, x["result"], rel_tol=2e-4), "%s returns %r, example says %r" % (name, out, x["result"])


def test_methods_md_is_current():
    proc = subprocess.run([sys.executable, os.path.join(CALC, "methods_md.py"), "--check"], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_") and callable(f):
            try:
                f()
                print("ok   ", n)
            except AssertionError as e:
                fails += 1
                print("FAIL ", n, e)
    sys.exit(1 if fails else 0)
