"""Phase 7 (2026-12-17): an independent graph review of each technology added by
p7_technologies.py, with the technology-maturity focus of p4_techreview.py.
For a candidate it is also the independent check before approval. A review
already queued for the same revision (safety-critical candidates get one
automatically) is left alone. Runs inside the ac-api container:

    docker exec -i -w /app ac-api python - [--apply] < p7_techreview.py
"""
import json
import os
import sys

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

import graph

CODES = ("timber-chainsaw-frame-milling", "timber-mechanised-sawmilling", "timber-air-drying",
         "timber-visual-strength-grading")
PRIORITY = 0.85
FOCUS = {"focus": "technology maturity",
         "note": "Authorised by the maintainer 2026-12-17 (phase 7, productive systems). This record is "
                 "a technology, not one design: establish how mature the technology is in general from "
                 "engineering references, standards and documented field use, and give one "
                 "evidence_maturity finding with its value (E0-E5), source URL and locator. Check every "
                 "figure the description gives against its cited source.",
         "pick": False}
apply = "--apply" in sys.argv

with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM implementations WHERE code = ANY(%s) AND technology_id IS NULL",
                    (list(CODES),))
        rows = cur.fetchall()
        made, skipped = [], []
        for row in rows:
            key = f"{graph.REVIEW}:implementation:{row['id']}:{row['revision']}"
            cur.execute("SELECT id, status FROM jobs WHERE unit_key = %s", (key,))
            old = cur.fetchone()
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
print("found", len(rows), "of", len(CODES), "| queued", made, "| skipped", skipped)
