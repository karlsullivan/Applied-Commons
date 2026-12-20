"""Sourced maturity a review stored as CONFLICTED (maintainer 2026-12-20).

A graph-review's "contradicted" maturity finding gives, from an external
source, the level the record should claim; the verdict is about the record's
earlier claim. graph.store_review now stores such a finding as SUPPORTED when
its level is within the review's sourced range. This applies the same rule to
the assessments stored before, recorded in one graph update for rollback.
Run in ac-api:

    docker exec -i ac-api python - [--apply] < evidence.py
    docker exec -i ac-api python - --rollback UPDATE_ID < evidence.py
"""
import collections
import sys

sys.path.insert(0, "/app")
import graph  # noqa: E402
import main  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

BY = "maintainer (2026-12-20; sourced maturity in a review's range is SUPPORTED)"


def gaps(cur):
    return sum(c["gap"] for c in main._rank_capabilities(cur))


with main.db() as conn, conn.cursor() as cur:
    args = sys.argv[1:]
    if args[:1] == ["--rollback"]:
        cur.execute("SELECT payload FROM graph_updates WHERE id = %s AND proposed_by = %s",
                    (int(args[1]), BY))
        ids = cur.fetchone()["payload"]["assessments_supported"]
        cur.execute("UPDATE graph_assessments SET state = 'CONFLICTED' WHERE id = ANY(%s) "
                    "AND state = 'SUPPORTED'", (ids,))
        print(f"rolled back {cur.rowcount} of {len(ids)}; gaps now {gaps(cur)}")
        conn.commit()
        sys.exit(0)
    cur.execute("""
        SELECT a.id, a.value, i.code, r.id AS review, r.supported_maturity_min AS lo,
               r.supported_maturity_max AS hi
        FROM graph_assessments a JOIN graph_sources s ON s.id = a.source_id
        JOIN implementations i ON i.id = a.subject_id
        JOIN graph_reviews r ON r.job_id = substring(a.assessor FROM 'graph-review job ([0-9]+)')::bigint
             AND r.subject_type = a.subject_type AND r.subject_id = a.subject_id
        WHERE a.subject_type = 'implementation' AND a.attribute = 'evidence_maturity'
          AND a.state = 'CONFLICTED' AND s.origin = 'external' ORDER BY a.id""")
    rows = cur.fetchall()
    take = [r for r in rows if graph._within(r["value"], (r["lo"], r["hi"]))]
    print(f"CONFLICTED sourced maturity from reviews: {len(rows)}; within the review's range: "
          f"{len(take)} on {len({r['code'] for r in take})} records")
    before = gaps(cur)
    ids = [r["id"] for r in take]
    cur.execute("INSERT INTO graph_updates (origin, proposed_by, summary, payload, counts) "
                "VALUES ('maintainer', %s, %s, %s, %s) RETURNING id",
                (BY, "sourced maturity a review stored as CONFLICTED, within its range, "
                     "now SUPPORTED", Jsonb({"assessments_supported": ids}),
                 Jsonb({"assessments_supported": len(ids)})))
    update_id = cur.fetchone()["id"]
    cur.execute("UPDATE graph_assessments SET state = 'SUPPORTED' WHERE id = ANY(%s)", (ids,))
    after = gaps(cur)
    print(f"gaps {before} -> {after}")
    by_code = collections.Counter(r["code"] for r in take)
    print("records:", ", ".join(f"{c} {n}" for c, n in sorted(by_code.items())))
    if "--apply" in args:
        conn.commit()
        print(f"APPLIED as graph update {update_id}; rollback: --rollback {update_id}")
    else:
        conn.rollback()
        print("dry run: rolled back")
