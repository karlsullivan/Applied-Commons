"""Independent check of the 41 candidate library links (maintainer
authorisation 2026-12-14): each link goes to a queued graph-review of the
capability it targets; the 7 links to approved capabilities go to job 1685
as other_library_links. Dry run by default; --apply writes; --rollback FILE
restores the printed inputs. Decisions follow the reviews (link decision
endpoint), not this script."""
import json, os, sys, psycopg
from psycopg.types.json import Jsonb

JOBS = {237: 1685, 239: 1684, 77: 1666, 101: 1661}
OTHER_TO = 1685
ADD = (" Also check record.library_links (and other_library_links, if present): library "
       "items Applied Commons proposes to attach to a capability. Give one finding per "
       "link: attribute 'library_link:<link_id>', claim '<item> serves <capability code>', "
       "verdict confirmed (the item provides or directly supports that capability), "
       "contradicted (it does not, or belongs to another capability: name it in note) or "
       "unclear. The item's own description may settle it; say so in note. These findings "
       "do not change your recommendation on the record.")

c = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)  # else transaction() is a savepoint never committed
if "--rollback" in sys.argv:
    pre = json.load(open(sys.argv[sys.argv.index("--rollback") + 1]))
    with c.transaction():
        for jid, inp in pre.items():
            c.execute("update jobs set input=%s where id=%s and status='queued'", (Jsonb(inp), int(jid)))
    print("restored", list(pre)); sys.exit(0)

def short(p):
    for k in ("description", "summary", "purpose", "function", "notes"):
        v = (p or {}).get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()[:300]
    return ""

links = c.execute("""select l.id, l.target_id, r.external_key, r.entity_type, r.name, r.payload, l.basis,
                     cap.code, cap.name, cap.description, cap.status
                     from library_links l join library_records r on r.id=l.record_id
                     join capabilities cap on cap.id=l.target_id
                     where l.status='candidate' and l.target_type='capability' order by l.id""").fetchall()
print(len(links), "candidate links", file=sys.stderr)
jobs = {j: c.execute("select status, input from jobs where id=%s", (j,)).fetchone() for j in set(JOBS.values())}
assert all(s == "queued" for s, _ in jobs.values()), {j: s for j, (s, _) in jobs.items()}
print(json.dumps({j: inp for j, (_, inp) in jobs.items()}))
new = {j: json.loads(json.dumps(inp)) for j, (_, inp) in jobs.items()}
for lid, cap_id, key, etype, name, payload, basis, code, cname, cdesc, cstatus in links:
    entry = {"link_id": lid, "item": key, "item_type": etype, "item_name": name,
             "item_description": short(payload), "basis": basis}
    if cap_id in JOBS:
        new[JOBS[cap_id]]["record"].setdefault("library_links", []).append(entry)
    else:
        entry.update(capability=code, capability_name=cname, capability_description=(cdesc or "")[:300])
        new[OTHER_TO]["record"].setdefault("other_library_links", []).append(entry)
for j, inp in new.items():
    if ADD not in inp["instructions"]:
        inp["instructions"] += ADD
    rec = inp["record"]
    print(j, rec.get("code"), len(rec.get("library_links", [])), len(rec.get("other_library_links", [])), file=sys.stderr)
if "--apply" in sys.argv:
    with c.transaction():
        for j, inp in new.items():
            c.execute("update jobs set input=%s where id=%s and status='queued'", (Jsonb(inp), j))
    print("applied", file=sys.stderr)
