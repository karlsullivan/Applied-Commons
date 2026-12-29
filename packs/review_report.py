#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""What code can settle about one pack revision before a reviewer reads it (maintainer 2026-12-29:
a review spends its tokens on judgement, not on hashes and re-runs).

    python3 packs/review_report.py packs/PACK/REV [--run] [--attached=-]

Prints the opening of a review request's 'check_report': the manifest's hashes, the pack checks and,
with --run, the revision's own calc.py, tools/check.py and tools/test_pack.py on a copy; then the files
that exist but are not attached. --attached=- reads the attached paths from stdin as a JSON list.
--run executes the revision's own code: only for a revision whose code is trusted.
Exit status 0 when everything it ran passes, 1 when something fails; the report says what either way.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.join(HERE, "check_packs.py")
RESULTS = ("results.json", "results.md")
TIMEOUT = 600


def _run(*argv, cwd=None):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        p = subprocess.run([sys.executable, *argv], cwd=cwd, env=env, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return 1, [f"no answer in {TIMEOUT} s"]
    return p.returncode, [x.strip()[:220] for x in (p.stdout + p.stderr).splitlines() if x.strip()]


def hashes(folder, listed):
    """The manifest's files that are missing or differ from it."""
    bad = []
    for f in listed:
        path = os.path.join(folder, f["path"])
        if not os.path.isfile(path):
            bad.append(f"{f['path']} is missing")
            continue
        with open(path, "rb") as fh:
            if f.get("sha256") and hashlib.sha256(fh.read()).hexdigest() != f["sha256"]:
                bad.append(f"{f['path']} differs from the manifest")
    return bad


def recalculated(folder):
    """(ok, text) for calc.py run again on a copy; None where the revision has no calc.py that writes its results."""
    calc = os.path.join(folder, "engineering", "calculations", "calc.py")
    if not os.path.isfile(calc):
        return None
    with open(calc, encoding="utf-8") as f:
        if "__main__" not in f.read():
            return None
    tmp = tempfile.mkdtemp(prefix="review-report.")
    try:
        copy = os.path.join(tmp, "pack")
        shutil.copytree(folder, copy, ignore=shutil.ignore_patterns("__pycache__"))
        at = os.path.join(copy, "engineering", "calculations")
        kept = [r for r in RESULTS if os.path.isfile(os.path.join(at, r))]
        for r in kept:
            os.remove(os.path.join(at, r))
        code, said = _run(os.path.join(at, "calc.py"), cwd=copy)
        if not code and kept and not any(os.path.isfile(os.path.join(at, r)) for r in kept):
            return None  # it prints; the revision's build tool writes the results and its tools/check.py compares them
        differ = []
        for r in kept:
            new = os.path.join(at, r)
            if not os.path.isfile(new):
                differ.append(f"{r} was not written")
                continue
            with open(new, "rb") as a, open(os.path.join(folder, "engineering", "calculations", r), "rb") as b:
                if a.read() != b.read():
                    differ.append(f"{r} differs")
        if code or differ or not kept:
            return False, "calc.py run again: " + ("; ".join(differ) or (said[-1] if said else f"exit {code}"))
        return True, "calc.py run again on a copy: " + " and ".join(kept) + " come out identical"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def report(folder, attached=None, execute=False):
    """(ok, text) for the revision in ``folder``."""
    folder = os.path.abspath(folder)
    with open(os.path.join(folder, "manifest.json"), "rb") as f:
        raw = f.read()
    listed = json.loads(raw).get("files") or []
    unit = "/".join(folder.split(os.sep)[-2:])
    done, failed = [], []

    bad = hashes(folder, listed)
    (failed if bad else done).append(
        "manifest: " + "; ".join(bad[:20]) if bad else f"manifest: all {len(listed)} files are there and match their SHA-256")
    if execute:
        again = recalculated(folder)
        if again:
            (done if again[0] else failed).append(again[1])
    code, said = _run(CHECKS, os.path.dirname(os.path.dirname(folder)), f"--only={unit}", *(["--own"] if execute else []))
    own = [t for t in ("tools/check.py", "tools/test_pack.py") if os.path.isfile(os.path.join(folder, t))] if execute else []
    text = "packs/check_packs.py" + (" with the revision's own " + " and ".join(own) if own else "")
    if code:
        failed.append(text + ": " + " | ".join([x for x in said if x.startswith("FAIL")][:12] or said[-3:]))
    else:
        done.append(text + ": " + (said[-1] if said else "PASS"))

    lines = [f"DONE BY CODE on {unit}, manifest SHA-256 {hashlib.sha256(raw).hexdigest()}. Do not repeat it:"]
    lines += ["- " + x for x in done]
    if failed:
        lines += ["FAILS BY CODE, to judge as findings:"] + ["- " + x for x in failed]
    if attached is not None:
        away = [f for f in listed if f["path"] not in set(attached) and os.path.isfile(os.path.join(folder, f["path"]))]
        if away:
            lines.append("IN THE PACK BUT NOT ATTACHED (generated, binary or too long). They exist and match the manifest, so "
                         "their absence from 'files' is not a finding: "
                         + ", ".join(f"{f['path']} ({os.path.getsize(os.path.join(folder, f['path']))} bytes)" for f in away))
    lines.append("LEFT TO YOU: whether the methods, loads, assumptions, materials, geometry, steps and safety are right. "
                 "A calculation that runs again unchanged can still be the wrong calculation.")
    return not failed, "\n".join(lines)


def main(argv):
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 1:
        print(__doc__)
        return 2
    attached = json.load(sys.stdin) if "--attached=-" in argv else None
    ok, text = report(paths[0], attached, "--run" in argv)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
