#!/usr/bin/env python3
"""Weekly performance report of AC's workers (Qwen engineering directive 2026-12-22,
item 12): compute by workstream against the directive's targets, package throughput,
review outcomes, rework, repeated work and queue health. Read-only.

    python3 -I weekly_report.py [--since 2026-12-22T02:30] [--packs DIR] [--api URL]

Time is job time, from a job's start to its completion (or to now while it runs), cut to
the window. It is what the API records; it is not GPU time and includes a worker's waits
and retries inside a job."""
import argparse
import collections
import datetime
import glob
import json
import os
import re
import urllib.request

TARGETS = {"Engineering packages": 35, "Calculations and verification": 20, "Integrated systems": 10,
           "Targeted literature": 15, "Independent reviews": 15, "Discovery": 5}
UTC = datetime.timezone.utc


def ts(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since")
    ap.add_argument("--api", default="http://127.0.0.1:8100")
    ap.add_argument("--packs", default="/srv/orchestrator/worktrees/ac-phase8/packs")
    args = ap.parse_args()
    now = datetime.datetime.now(UTC)
    since = (ts(args.since).replace(tzinfo=UTC) if args.since and ts(args.since).tzinfo is None
             else ts(args.since)) if args.since else now - datetime.timedelta(days=7)
    tok = ""
    try:
        tok = open(os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")).read().strip()
    except OSError:
        pass

    def get(path):
        req = urllib.request.Request(args.api + path, headers={"X-AC-Maintainer": tok})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)

    jobs = get("/jobs?brief=true")
    detail = {}

    def stream(j):
        t = j["job_type"]
        if t == "build-pack":
            d = detail.setdefault(j["id"], (get(f"/jobs/{j['id']}").get("input") or {}))
            if d.get("format") != "ac-pack-draft/1":
                return "Catalogue and other"
            return "Calculations and verification" if d.get("stage") == "calculations" else "Engineering packages"
        return {"graph-review": "Independent reviews", "pack-review": "Independent reviews",
                "system-design": "Integrated systems", "literature-collection": "Targeted literature",
                "library-research": "Targeted literature", "candidate-discovery": "Discovery"
                }.get(t, "Catalogue and other")

    hours, count = collections.Counter(), collections.Counter()
    done, failed = collections.Counter(), collections.Counter()
    for j in jobs:
        start, end = ts(j.get("started_at")), ts(j.get("completed_at"))
        if not start or (end and end < since) or j["status"] in ("queued", "cancelled", "dismissed"):
            continue
        if j["status"] not in ("running", "completed", "failed"):
            continue
        s = stream(j)
        hours[s] += max(((end or now) - max(start, since)).total_seconds(), 0) / 3600
        count[s] += 1
        if j["status"] == "completed":
            done[s] += 1
        elif j["status"] == "failed":
            failed[s] += 1
    total = sum(hours.values()) or 1
    days = (now - since).total_seconds() / 86400
    print(f"# AC worker report: {since:%Y-%m-%d %H:%M} to {now:%Y-%m-%d %H:%M} UTC ({days:.1f} days)\n")
    print("## Compute by workstream\n")
    print("| Workstream | Target % | Actual % | Job hours | Jobs | Completed | Failed |")
    print("|---|---|---|---|---|---|---|")
    for s in list(TARGETS) + ["Catalogue and other"]:
        print(f"| {s} | {TARGETS.get(s, 0)} | {100 * hours[s] / total:.0f} | {hours[s]:.1f} | {count[s]} | {done[s]} | {failed[s]} |")
    print(f"| Total | 100 | 100 | {sum(hours.values()):.1f} | {sum(count.values())} | {sum(done.values())} | {sum(failed.values())} |")
    print(f"\nJob hours per day: {sum(hours.values()) / max(days, 1e-9):.0f} (six workers running all day would give 144).")

    print("\n## Packages\n")
    print("| Pack | Stage | Job | State | Hours | Attempts | Redraft |")
    print("|---|---|---|---|---|---|---|")
    drafts = []
    for j in sorted(jobs, key=lambda j: j["id"]):
        if j["job_type"] != "build-pack" or j["status"] in ("cancelled", "dismissed"):
            continue
        start, end = ts(j.get("started_at")), ts(j.get("completed_at"))
        if (end and end < since) or (not start and ts(j.get("created_at")) and ts(j["created_at"]) < since):
            continue
        d = detail.setdefault(j["id"], (get(f"/jobs/{j['id']}").get("input") or {}))
        if d.get("format") != "ac-pack-draft/1":
            continue
        h = ((end or now) - start).total_seconds() / 3600 if start else 0
        drafts.append((d, j, h))
        print(f"| {d.get('pack_id')} | {d.get('stage')} | {j['id']} | {j['status']} | {h:.1f} | {j.get('attempts')} | "
              f"{'yes' if d.get('findings') and d.get('previous') else 'no'} |")
    returned = [x for x in drafts if x[1]["status"] == "completed"]
    redrafts = [x for x in drafts if x[0].get("findings") and x[0].get("previous")]
    print(f"\nStages returned: {len(returned)}. Redrafts queued or run: {len(redrafts)} "
          f"({sum(x[2] for x in redrafts):.1f} h). Jobs that needed more than one attempt: "
          f"{sum(1 for x in drafts if (x[1].get('attempts') or 0) > 1)}.")

    print("\n## Review outcomes (stage reviews recorded in the packs)\n")
    tally = collections.Counter()
    for path in sorted(glob.glob(os.path.join(args.packs, "AC-BP-*", "*", "engineering", "review.md"))):
        text = open(path, encoding="utf-8").read()
        if "drafted by" not in text and "draft job" not in text:
            continue
        unit = "/".join(path.split(os.sep)[-4:-2])
        for stage, body in re.findall(r"^### (.+?)$(.*?)(?=^### |^## |\Z)", text, re.M | re.S):
            m = re.search(r"^\| Recommendation[^|]*\|\s*([a-z]+)", body, re.M)
            if m:
                tally[m.group(1)] += 1
                print(f"- {unit}: {stage.strip()}: {m.group(1)}")
    print(f"\nStages reviewed: {sum(tally.values())}; passed on: {tally.get('approve', 0)}; sent back: {tally.get('revise', 0)}; rejected: {tally.get('reject', 0)}.")

    print("\n## Repeated work\n")
    seen = collections.Counter()
    for j in jobs:
        end = ts(j.get("completed_at"))
        if j["job_type"] == "graph-review" and j["status"] == "completed" and end and end >= since:
            d = get(f"/jobs/{j['id']}").get("input") or {}
            seen[(d.get("subject_type"), (d.get("record") or {}).get("code"))] += 1
    again = {k: n for k, n in seen.items() if n > 1}
    print(f"Graph reviews completed: {sum(seen.values())} of {len(seen)} records; reviewed more than once: "
          f"{len(again)}" + (": " + ", ".join(f"{k[1]} x{n}" for k, n in sorted(again.items(), key=str)) if again else "") + ".")

    print("\n## Queue\n")
    queued, oldest = collections.Counter(), {}
    for j in jobs:
        if j["status"] == "queued":
            queued[j["job_type"]] += 1
            c = ts(j.get("created_at"))
            if c and (j["job_type"] not in oldest or c < oldest[j["job_type"]]):
                oldest[j["job_type"]] = c
    print("| Job type | Queued | Oldest waiting (h) |\n|---|---|---|")
    for t, n in sorted(queued.items()):
        print(f"| {t} | {n} | {(now - oldest[t]).total_seconds() / 3600:.0f} |" if t in oldest else f"| {t} | {n} | |")
    running = collections.Counter(j["job_type"] for j in jobs if j["status"] == "running")
    print("\nRunning now: " + (", ".join(f"{n} {t}" for t, n in sorted(running.items())) or "nothing") + ".")


if __name__ == "__main__":
    main()
