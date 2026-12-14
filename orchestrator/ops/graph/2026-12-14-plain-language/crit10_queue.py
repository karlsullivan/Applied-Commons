"""Criterion 10, live: one literature collection on question 851, already
answered (6 findings, 2026-12-10). Expected: completes with no findings and
says so. Separate unit key, so the pipeline's own unit is untouched."""
import sys
import main, research
KEY = "literature-collection:question:851:nothing-new-check"
with main.db() as conn, conn.cursor() as cur:
    if main._unit_exists(cur, KEY):
        sys.exit("already queued")
    cur.execute("""SELECT q.id, q.project_id, q.question, q.priority, p.code AS project_code,
                   p.name AS project_name, p.maslow_level
                   FROM questions q JOIN projects p ON p.id = q.project_id WHERE q.id = 851""")
    q = cur.fetchone()
    job = main._enqueue(cur, unit_key=KEY, job_type=research.LITERATURE, priority=0.9,
                        payload=research.literature_input(q),
                        project_id=q["project_id"], question_id=q["id"])
    conn.commit()
    print(job)
