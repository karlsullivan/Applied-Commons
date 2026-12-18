# SPDX-License-Identifier: GPL-3.0-or-later
"""Phase 6 acceptance (policies/presentation-refinement-closeout.md, sections 2
and 5): what research, engineering and review jobs actually receive.

Runs with the API's code against its database: the queued research and review
jobs are passed through the claim path (main._refresh_on_claim) and a pack and
a project review are built the same way; every change is rolled back. Checks:
each job knows its technical subject and everything applicable it inherits
(the same records the knowledge endpoint gives); parents pass their findings
on; components and dependencies pass only what describes the part; no job
carries the need layer. Jobs whose project has no technical subject are a
data-mapping item, reported apart from software defects.

    docker exec -i ac-api python - < jobinputs.py
"""
import os
import sys

import psycopg
from psycopg.rows import dict_row

sys.path.insert(0, "/app")
import knowledge  # noqa: E402
import main  # noqa: E402

PART = knowledge.ONWARD + knowledge.ONE_HOP
fails, data, assess = [], [], []


def ok(text):
    print("ok    " + text)


def bad(text):
    print("FAIL  " + text)
    fails.append(text)


def expected(cur, subject):
    """The records whose knowledge applies to a subject, as the endpoint gives them."""
    if subject["type"] == "capability":
        k = knowledge.of_capability(cur, knowledge.capability_row(cur, code=subject["code"]))
    else:
        k = knowledge.of_implementation(cur, knowledge.implementation_row(cur, code=subject["code"]))
    return k, {r["from"]["code"] for r in k["inherited"] if not knowledge._empty(r)}


def check(cur, label, known):
    """One job's knowledge against what applies to its subject."""
    subject = (known or {}).get("subject")
    if not subject:
        data.append(label)
        return
    k, want = expected(cur, subject)
    got = {i["from"] for i in known.get("inherited") or []}
    parts = [i for i in known.get("inherited") or [] if any(f"-{v}->" in i["path"] for v in PART)]
    parents = [i for i in known.get("inherited") or [] if i not in parts]
    leaked = [i["from"] for i in parts if i.get("findings") or i.get("conclusions")]
    if got != want:
        bad(f"{label}: inherits from {sorted(got)}, the endpoint gives {sorted(want)}")
    elif leaked:
        bad(f"{label}: findings passed on by parts {leaked}")
    else:
        ok(f"{label}: subject {subject['code']}, inherits from {len(got)} records "
           f"({len(parents)} parent or reference, {len(parts)} part), "
           f"{sum(len(i.get('findings') or []) for i in parents)} parent findings, "
           f"{sum(len(i.get('assessments') or []) + len(i.get('failure_modes') or []) for i in parts)} "
           "part assessments and failure modes, "
           f"withheld {sum(k['withheld'].values())}")


conn = psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)
try:
    cur = conn.cursor()
    print("== Queued research jobs, through the claim path")
    cur.execute("SELECT * FROM jobs WHERE status = 'queued' AND job_type = ANY(%s) "
                "AND (project_id IS NOT NULL OR question_id IS NOT NULL) ORDER BY id",
                (list(main.research.KNOWING),))
    rows = cur.fetchall()
    for row in rows:
        job = main._refresh_on_claim(cur, row)
        inp = job["input"] or {}
        label = f"job {job['id']} {job['job_type']}"
        if "maslow_level" in inp:
            bad(f"{label}: still carries the need layer")
        check(cur, label, inp.get("known"))
    if not rows:
        print("      (none queued)")

    print("== Queued graph reviews, through the claim path")
    cur.execute("SELECT * FROM jobs WHERE status = 'queued' AND job_type = %s ORDER BY "
                "input->>'subject_type' = 'capability' DESC, id LIMIT 12", (main.graph.REVIEW,))
    for row in cur.fetchall():
        job = main._refresh_on_claim(cur, row)
        label = f"job {job['id']} graph-review of {job['input'].get('subject_type')} {job['input'].get('subject_id')}"
        rk = job["input"].get("related_knowledge")
        if rk is None:
            _, want = expected(cur, {"type": job["input"]["subject_type"],
                                     "code": (knowledge.capability_row(cur, cid=job["input"]["subject_id"])
                                              if job["input"]["subject_type"] == "capability" else
                                              knowledge.implementation_row(cur, nid=job["input"]["subject_id"]))["code"]})
            (bad if want else ok)(f"{label}: no related knowledge" + ("" if want else " (nothing applies)"))
            continue
        check(cur, label, rk)

    print("== Engineering pack reviews, built as at claim")
    cur.execute("SELECT DISTINCT ON (pack_id) pack_id, revision FROM design_revisions "
                "WHERE status <> 'superseded' ORDER BY pack_id, revision DESC")
    for r in cur.fetchall():
        job = {"job_type": main.packs.REVIEW, "input": {"pack_id": r["pack_id"]}}
        k = main._review_subject_knowledge(cur, job)
        label = f"{r['pack_id']} {r['revision']} pack review"
        if k is None:
            bad(f"{label}: no related knowledge")
            continue
        rk = knowledge.with_context({}, k)["related_knowledge"]
        tech = k["subject"]["technology"]
        if tech and not any("-realises-> " in i["path"] for i in rk.get("inherited") or []):
            assess.append(f"{r['pack_id']}: its technology {tech} has no knowledge recorded to pass on")
        check(cur, label, rk)

    print("== Project reviews, built as at claim")
    cur.execute("SELECT DISTINCT ON (project_id) project_id FROM jobs WHERE job_type = %s "
                "AND project_subject(project_id) IS NOT NULL ORDER BY project_id DESC LIMIT 5",
                (main.research.REVIEW,))
    for r in cur.fetchall():
        check(cur, f"project {r['project_id']} review", main._knowledge(cur, r["project_id"], questions=True))

    print("== What applies along the aquaponics family (sections 2 and 6)")
    for code in ("food-aquaponics", "food-aquaponics-media-bed", "mach-gingery-bootstrap"):
        k = knowledge.of_implementation(cur, knowledge.implementation_row(cur, code=code))
        for r in k["inherited"]:
            vias = [h["via"] for h in r["path"]]
            part = any(v in PART for v in vias)
            if part and (r["findings"] or r["conclusions"]):
                bad(f"{code}: findings from part {r['from']['code']} via {vias}")
        parents = [r for r in k["inherited"] if not any(v in PART for v in (h["via"] for h in r["path"]))]
        ok(f"{code}: {sum(len(r['findings']) for r in parents)} findings from parents and references; "
           f"parts pass {sum(len(r['assessments']) + len(r['failure_modes']) for r in k['inherited'] if r not in parents)} "
           f"assessments and failure modes; withheld {k['withheld']}")
finally:
    conn.rollback()
    conn.close()

print("######## DATA MAPPING (not software defects)")
print(f"{len(data)} jobs whose project has no technical subject receive only that project's own findings"
      + (": " + ", ".join(data[:12]) + (" ..." if len(data) > 12 else "") if data else ""))
print("######## TECHNICAL ASSESSMENT (not software defects)")
for line in assess:
    print("      " + line)
print("PASS" if not fails else f"FAIL: {len(fails)}")
sys.exit(1 if fails else 0)
