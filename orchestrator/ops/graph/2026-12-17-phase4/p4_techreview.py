"""Technology maturity (controlling instruction 2026-12-15, section 7; phase 4,
2026-12-17): a graph review of every live technology whose maturity no
independent source supports yet, at its current revision, with the maintainer
focus so the paused job type is claimed. The review's sourced
evidence_maturity finding becomes the technology's supported maturity; for a
candidate it is also the independent check before approval. Priority 0.6,
behind the reassessments and reviews already queued. Runs inside the ac-api
container:

    docker exec -i -w /app ac-api python - [--apply] < p4_techreview.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

PRIORITY = 0.6
FOCUS = {"focus": "technology maturity",
         "note": "Authorised by the maintainer 2026-12-17 (controlling instruction section 7). This "
                 "record is a technology, not one design: establish how mature the technology is in "
                 "general from engineering references, standards and documented field use, and give "
                 "one evidence_maturity finding with its value (E0-E5), source URL and locator. An "
                 "established technology is not lowered because evidence for one design is missing. "
                 "Not every technology is safety-critical: check the safety claims the record makes.",
         "pick": False}
apply = "--apply" in sys.argv

with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM implementations WHERE technology_id IS NULL "
                    "AND status IN ('candidate', 'approved') ORDER BY code")
        rows = cur.fetchall()
        supported = graph._supported(cur, [r["id"] for r in rows])
        made, skipped = [], []
        for row in rows:
            if row["id"] in supported:
                continue
            key = f"{graph.REVIEW}:implementation:{row['id']}:{row['revision']}"
            cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
            old = cur.fetchone()
            if old and old["status"] == "cancelled":  # a cancelled review holds the key
                key, old = f"{key}:maturity-2026-12-17", None
            if old:
                skipped.append(f"{row['code']} (job {old['id']} {old['status']})")
                continue
            payload = json.loads(json.dumps(
                {**graph.review_input(cur, "implementation", row), "maintainer_focus": FOCUS},
                default=str))
            job = None
            if apply:
                cur.execute(
                    "INSERT INTO jobs (job_type, worker, priority, input, unit_key) "
                    "VALUES (%s, 'unassigned', %s, %s, %s) "
                    "ON CONFLICT (unit_key) WHERE unit_key IS NOT NULL DO NOTHING RETURNING id",
                    (graph.REVIEW, PRIORITY, Jsonb(payload), key))
                r = cur.fetchone()
                job = r["id"] if r else None
            made.append((row["code"], row["status"], job))
        if apply:
            conn.commit()
print("technologies", len(rows), "| supported", len(supported), "| queued", len(made),
      "| skipped", len(skipped))
print("by status", {s: sum(1 for m in made if m[1] == s) for s in ("candidate", "approved")})
print("skipped", skipped)
print("first", made[:5], "last", made[-3:])
