"""Capability ranking (maintainer 2026-12-20): what the step sees in the live
database. Read-only, rolled back. Run in ac-api:
    docker exec -i ac-api python - < check.py
"""
import sys

sys.path.insert(0, "/app")
import main  # noqa: E402
import research  # noqa: E402

with main.db() as conn, conn.cursor() as cur:
    low, target = research.rank_levels()
    have = main._rank_queue(cur)
    print(f"work in hand {have}; the step queues work below {low}, up to {target}"
          + ("" if have >= low else ": it will queue on the next pass"))
    caps = main._rank_capabilities(cur)
    cur.execute("SELECT DISTINCT c.code FROM implementations d JOIN capabilities c "
                "ON c.id = d.capability_id WHERE d.code LIKE %s AND d.status <> 'rejected'",
                (research.PACK_PREFIX + "%",))
    packs = {r["code"] for r in cur.fetchall()}
    print(f"capabilities ranked {len(caps)}, gaps {sum(c['gap'] for c in caps)}")
    for stream, share in research.rank_shares().items():
        members = [c["code"] for c in caps if main._rank_member(stream, c["code"], packs)]
        print(f"  {stream} {share:.0%}: {len(members)}; first {', '.join(members[:4])}")
    print("ready for engineering:",
          ", ".join(f"{r['technology']} ({r['supported_maturity']})"
                    for r in main._ready_for_engineering(cur)) or "none")
    conn.rollback()
