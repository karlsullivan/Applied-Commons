"""Second graph reviews of technologies (jobs 1948-1982, queued by c2_rereview.py
and c2b_queue.py), applied as they return under the rule of c2_reviews.py: the
review's sourced maturity becomes the record's maturity, the hazards it lists
are added to the failure modes, and the corrections in SET are made.

  APPROVE  the review recommends approve; or it recommends revise and the record
           is not safety-critical. Approved, naming the review.
  HOLD     a safety-critical record whose second review still recommends revise,
           or any record whose review recommends reject. Corrected, left
           candidate, for the maintainer.

Run again as more reviews return: a record approved by an earlier run is left
alone. Capability reviews in the range are listed, not applied.

    c5_rereviews.py API OUT/ [--apply] [--show]
    c5_rereviews.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("c2", os.path.join(HERE, "c2_reviews.py"))
c2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2)
call = c2.call

JOBS = range(1948, 1983)
PROPOSER = "Claude Code (claude-opus-5-5), second technology reviews 2026-12-18"
SUMMARY = ("second technology reviews (jobs 1948-1982): sourced maturity, missing hazards "
           "and the corrections the reviews asked for")
SET = {
    "air-reusable-half-mask": {"description": (
        "Elastomeric half mask with replaceable particle or gas filters. It protects only with a "
        "fit check, the right filter and a seal on clean-shaven skin. Certified masks are bought; "
        "a 3D-printed frame is unproven against the facepiece standard (EN 140), and its filters "
        "against the filter standard (EN 143).")},
}
REWORD = {
    ("comms-offline-content", "Content accuracy"): (
        "The content itself can be wrong or incomplete in safety-critical fields: Wikipedia drug "
        "pages were found incomplete on contraindications and interactions (J Am Pharm Assoc "
        "2017), and an offline copy freezes those gaps with no way to correct them."),
    ("comms-offline-content", "Device failure"): (
        "Deployed devices fall into disrepair and go unused when no one maintains or replaces "
        "them."),
    ("comms-offline-content", "Licensing/copyright"): (
        "Redistributing copied reference content raises licensing questions: check each "
        "collection's licence."),
    ("comms-offline-content", "No monitoring"): (
        "Once deployed, nothing records which content is on which device, whether it is stale or "
        "whether it has been altered."),
    ("comms-offline-content", "Reading level"): (
        "Content may be written above its readers' literacy level, which makes health content "
        "less safe to use."),
}


def configure(reviews, impls):
    """Point c2_reviews at the second-review jobs, with HOLD worked out from
    the reviews that have returned."""
    c2.JOBS, c2.PROPOSER, c2.REREVIEW, c2.REPLACE_FM, c2.MATURITY = JOBS, PROPOSER, {}, {}, {}
    c2.REWORD, c2.USED = REWORD, set()
    latest = {}
    for r in reviews:
        if r.get("subject_type") == "implementation" and r.get("job_id") in JOBS:
            if r["code"] not in latest or r["id"] > latest[r["code"]]["id"]:
                latest[r["code"]] = r
    done = {c for c, i in impls.items() if i["status"] == "approved" and c in latest}
    for r in reviews:  # reviews of records an earlier run approved are not applied again
        if r.get("code") in done:
            r["job_id"] = None
    c2.HOLD = {c: f"second review {r['id']} recommends {r['recommendation']}"
               for c, r in latest.items() if c not in done and (r["recommendation"] == "reject" or (
                   impls[c]["safety_critical"] and r["recommendation"] != "approve"))}
    c2.SET = {c: v for c, v in SET.items() if c in latest and c not in done}
    c2.REWORD = {k: v for k, v in REWORD.items() if k[0] in latest and k[0] not in done}
    return sorted(done)


def main(argv):
    if argv[1] == "--rollback":
        return c2.rollback(argv[2], argv[3].rstrip("/"))
    api, out = argv[1].rstrip("/"), argv[2]
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    reviews = call(api, "GET", "/graph/reviews?limit=500")
    impls = {i["code"]: i for i in g["implementations"]}
    skipped = configure(reviews, impls)
    caps = [r for r in reviews if r.get("subject_type") == "capability" and r.get("job_id") in JOBS]
    source_keys = {s["id"]: s["key"] for s in call(api, "GET", "/graph/sources")}
    rows, problems, summary = c2.plan(g, reviews, source_keys)
    for code, s in summary.items():
        print(f"{s['action']:9} {code} | review {s['review']} {s['recommendation']} | {s['was']}"
              f"{' sc' if s['safety_critical'] else ''} | {s['maturity']} -> {s['to']} | hazards "
              f"+{s['hazards_added']} | set {s['set']}")
    for r in caps:
        print(f"capability {r.get('code')} | review {r['id']} {r['recommendation']} (not applied)")
    print("already approved:", skipped or "none")
    if "--show" in argv:
        for rec in rows:
            print("\n##", rec["code"], rec.get("evidence_maturity"))
            if "description" in c2.SET.get(rec["code"], {}):
                print("  description:", rec["description"])
            for x in rec["failure_modes"]:
                print("   -", x)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv or not rows:
        return 0
    if os.path.exists(os.path.join(out, "done.json")):
        print(f"{out} holds an earlier run: give a new OUT")
        return 1
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    json.dump(summary, open(os.path.join(out, "plan.json"), "w"), indent=1)
    r = call(api, "POST", "/graph/updates", {
        "origin": "maintainer", "proposed_by": PROPOSER,
        "summary": SUMMARY, "implementations": rows})
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"],
          "| quarantined", r.get("quarantined"))
    done = {"update": r["update_id"], "reopened": [], "approved": [], "refused": []}
    if not r["skipped"]:
        for code, s in summary.items():
            if s["action"] != "approve":
                continue
            try:
                call(api, "POST", f"/graph/implementations/{impls[code]['id']}/decision",
                     {"decision": "approved", "note": c2.SCOPE, "decided_by": c2.BY,
                      "independent_check": c2.check_text(s)})
                done["approved"].append(code)
            except urllib.error.HTTPError as e:
                done["refused"].append((code, e.code, e.read().decode()[:300]))
    json.dump(done, open(os.path.join(out, "done.json"), "w"), indent=1)
    print("approved", done["approved"], "| refused", done["refused"])
    return 0 if not (r["skipped"] or done["refused"]) else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
