"""Requeue AC jobs that failed "no result block" (2026-12-14), after the
tenant guard refuses a completion without its result object. attempts is
kept, so the bridge treats the claim as a retry and attaches the earlier
attempt's progress notes. Dry run by default; --apply writes; --rollback
FILE restores the printed pre-state."""
import json, os, sys, psycopg

IDS = [1071, 1495, 1501, 1506, 1541, 1558]
c = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)  # else transaction() is a savepoint never committed
if "--rollback" in sys.argv:
    pre = json.load(open(sys.argv[sys.argv.index("--rollback") + 1]))
    with c.transaction():
        for r in pre:
            c.execute("update jobs set status=%s, worker=%s, attempts=%s, error=%s, "
                      "completed_at=%s, lease_until=NULL where id=%s",
                      (r["status"], r["worker"], r["attempts"], r["error"], r["completed_at"], r["id"]))
    print("restored", [r["id"] for r in pre])
    sys.exit(0)
rows = c.execute("select id, status, worker, attempts, error, completed_at::text from jobs "
                 "where id = any(%s) order by id", (IDS,)).fetchall()
pre = [dict(zip(("id", "status", "worker", "attempts", "error", "completed_at"), r)) for r in rows]
print(json.dumps(pre))
todo = [r["id"] for r in pre if r["status"] == "failed" and "no result block" in (r["error"] or "")]
print("to requeue:", todo, file=sys.stderr)
if "--apply" in sys.argv:
    with c.transaction():
        c.execute("update jobs set status='queued', worker='unassigned', lease_until=NULL, "
                  "completed_at=NULL, error='requeued 2026-12-14 after the result-handover fix; was: ' "
                  "|| coalesce(error,'') where id = any(%s) and status='failed'", (todo,))
    print("requeued", todo, file=sys.stderr)
