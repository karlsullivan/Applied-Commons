#!/usr/bin/env python3
"""Put every returned pack draft into the drafting branch as soon as it is returned, have
it reviewed, and hand each pack on to its next job (maintainer 2026-12-22: drafts are
always displayed, with the caveat that they are not build-ready; 2026-12-25: no pack waits
for a person; 2026-12-26: no step of this depends on a Claude session).

Export. For each pack revision with completed draft jobs it runs export_draft.py over all
of them in order (a later job replaces its stage's files), writes a review record where
there is none, and commits the revision's folder, and nothing else, on the drafting
branch. publish-stage.sh then publishes it.

Review. The newest returned draft of a revision gets a stage review: a pack-review job
(POST /packs/reviews/requests). A stage review is queued for Mistral, which reviews in the daily
review window on the Spark (ops/packs/mistral_review.py; maintainer decision 2026-12-27); one it
cannot answer goes to AC's worker. A whole-pack review, and every review while a file
'review-on-qwen' sits beside the state file, is done by a run of AC's worker that is not the
drafting run. When it returns, this script writes it into engineering/review.md.

Hand-off. A revision with no job in hand gets its next one. A review that asks for
changes (a blocker or major finding in a file of a stage drafted so far) sends the stage
that writes that file back with the findings, as instruction section 8 (2026-12-26) has
it: a correction after the first substantive rejection, a search for the root cause and
another approach after the second, a reassessment of the reference design and its
assumptions after the third; a fourth holds the revision for the maintainer (the
exception queue). A correction that returns the same files is held at once. Failed jobs
and the model's correction of its own checks are not rejections. Otherwise the next
stage is drafted, with the gaps the earlier stages raised and the stage reviews in the
pack as its findings. A model whose own checks fail is corrected once before it is
reviewed. The revision's status line in engineering/review.md says where it stands, so
the site shows it.

It stops for a revision, and says so in that status line, when its newest draft job was
cancelled, when a job has failed MAX_FAILED times, when a stage's fourth draft is still
rejected, or when every stage is drafted and reviewed (release is the maintainer's
decision). It stops for every revision while the file 'hold' stands beside the state
file. A job that failed is asked again once, as a new attempt (the API keeps one job for
one request).

Small jobs and a final check (maintainer 2026-12-29). A stage is one decision and one job; the
stages of a group (GROUPS) are reviewed together when the last of them is back. Every stage a
review finds fault in is corrected before the next review. A later review of a corrected stage
sends back what is not settled, what the correction broke and any blocker; a new major finding in
a file the correction did not touch waits for the final review. When a file changes in substance
after a later stage was drafted from it, that stage is brought up to date. The final review reads
the whole pack as its builder would, with the QC the export makes of the files against each other;
its corrections get one confirmation, and what is still open then is the maintainer's.

Start. While fewer than MAX_PACKS revisions are in development (not held, not every stage
drafted), one pack is started a run. First the ten packs of instruction section 18
(BACKLOG): a pack outside this pipeline whose newest revision is a draft with a review
that asks for changes gets its next revision, drafted from its own last revision with
that review's findings. Only the stages that write a file the review names are drafted,
with those that follow from them (FOLLOWS); the others are carried unchanged from the last
revision (maintainer 2026-12-28), until a review finds fault in a carried file and reopens
its stage. The revision is complete when every stage is drafted or carried.
Then a new pack for the best design that is ready (ready_designs: an approved, fabricated
design under an open or share-alike licence, of an approved technology with supported
field evidence, neither safety-critical), ordered by the productive systems of section
12.3. A design named in the file 'skip' beside the state file is never started; 'hold'
stops this too.

Anyone may add a section under "## Stage reviews" in a pack's engineering/review.md: it
is carried to the next stage like the worker's reviews. Nothing here approves or releases
anything, and it runs none of the drafted code.

    python3 -I draft_autoexport.py [--dry-run]
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

API = os.environ.get("AC_API_URL", "http://127.0.0.1:8100")
WT = os.environ.get("AC_DRAFT_WORKTREE", "/srv/orchestrator/worktrees/ac-phase8")
STATE = os.environ.get("AC_DRAFT_STATE", os.path.expanduser("~/.local/state/ac-draft-export/state.json"))
TEMPLATE = os.environ.get("AC_DRAFT_TEMPLATE", "AC-BP-WB/B")
FIRST_JOB = 2369  # the first job of the ac-pack-draft/1 format
ARTICLE_FORMAT = "ac-article/1"  # a technology article (maintainer 2026-12-27, the article pilot)
WHO = ["-c", "user.name=Applied Commons draft export", "-c", "user.email=noreply@appliedcommons.invalid"]
STAGES = ("basis", "model", "calculations", "risk", "materials", "tools", "costs", "economics", "build", "tests",
          "operation", "readme")
# The files that come from each stage: those it writes, as orchestrator/ops/packs/draft_job.py STAGES (a test
# keeps them the same), and those code writes from them.
STAGE_FILES = {
    "basis": ("design-basis.md", "design/parameters.json", "sources/sources.md", "ATTRIBUTION.md"),
    "model": ("design/model.json",),
    "calculations": ("engineering/calculations/checks.json", "engineering/calculations/results.md",
                     "engineering/calculations/results.json", "engineering/calculations/calc.py"),
    "risk": ("engineering/risk-assessment.md",),
    "materials": ("materials/bom.csv", "materials/stock.json", "materials/cut-list.csv", "materials/stock-plan.csv"),
    "tools": ("materials/procurement.md", "materials/tools.csv"),
    "costs": ("materials/prices.csv",),
    "economics": ("economics/productive-economics.md",),
    "build": ("construction/instructions.md",),
    "tests": ("commissioning/acceptance-tests.md", "commissioning/test-record.csv"),
    "operation": ("operation/operating-guide.md", "operation/maintenance.md"),
    "readme": ("README.md",),
}
# The stages reviewed together, once the last of them is back.
GROUPS = (("basis",), ("model",), ("calculations", "risk"), ("materials", "tools", "costs", "economics"),
          ("build", "tests"), ("operation", "readme"))
MAX_REFRESH = 2  # times a stage is brought up to date with changed earlier files; then the final review reads it
FINAL_REVIEWS = 2  # of the whole pack: the review, and one confirmation of its corrections
NO_REFERENCE = re.compile(r"no reference design", re.I)
# Written by the export, not by a stage: a finding in one of these sends nothing back.
PIPELINE_FILES = ("manifest.json", "CHANGELOG.md", "LICENSE.md", "engineering/review.md", "evidence/README.md")
# A new revision of an existing pack redrafts only the stages its review names, and carries the rest
# from the revision it follows (maintainer 2026-12-28). A redrafted stage brings these with it, where
# the earlier revision has them: results answer the parameters, and prices answer the BOM's lines.
FOLLOWS = {"basis": ("calculations",), "materials": ("costs",)}
MAX_FAILED = 2  # failed jobs of one stage, or failed requests for one review, before the revision stops
MAX_REJECTIONS = 3  # substantive rejections of a stage answered with a further draft (instruction 2026-12-26, 8)
# What the draft after the nth rejection of its stage is told, besides the findings. A rejected design is
# corrected; another approach only where a finding says the concept cannot work (maintainer 2026-12-28).
ESCALATION = {
    2: "the second substantive rejection of this stage: before changing the files, find why the earlier correction "
       "did not settle these findings (the root cause) and say it first in 'gaps'; correct the design rather than "
       "replace it, unless a finding says the concept itself cannot work, and then say which finding",
    3: "the third substantive rejection of this stage: settle each finding in turn against the files and keep the "
       "design unless a finding says the concept cannot work; where a requirement or assumption in design-basis.md "
       "is what cannot be met, reassess it and say in 'gaps' which must change and why",
}
MAX_PACKS = 6  # pack revisions in development at once (maintainer 2026-12-27: three raised to six)
# Of them, NEW_PLACES are kept for new work: revisions of the backlog packs take at most
# MAX_PACKS - NEW_PLACES (maintainer 2026-12-27). A blocked or held revision rests and takes no place.
NEW_PLACES = 1
# The existing packs, first (instruction 2026-12-26, section 18), in its order.
BACKLOG = ("AC-BP-WB", "AC-BP-PB", "AC-BP-SH", "AC-BP-ST", "AC-BP-DR", "AC-BP-MV", "AC-BP-TC", "AC-BP-HS",
           "AC-BP-HP", "AC-BP-CH")
# The productive systems of section 12.3, in order, by the capability codes they hold (the first that
# matches); a capability in none comes after them. Equipment that makes equipment comes first.
SYSTEMS = (
    ("woodworking workshop", ("ws-woodworking", "ws-work-holding", "ws-hand-tools-fastening", "ws-tool-sharpening",
                              "ws-safe-workspace", "ws-metrology", "ws-timber-", "ws-green-woodworking",
                              "ws-modular-storage")),
    ("timber conversion and processing", ("timber-",)),
    ("aquaponics and plant propagation", ("food-aquaculture", "food-soilless-cultivation", "food-sowing-transplanting",
                                          "food-seed-commons", "food-propagation")),
    ("agricultural production", ("food-", "soil-")),
    ("supporting fabrication equipment", ("ws-", "mech-", "mat-", "proc-")),
)
OPEN_LICENCES = ("open", "share-alike")  # the licence classes a pack may be started from
REVIEW_CHARS = 150_000  # of the 160,000 characters a review request may hold
CARRY_CHARS = 24_000  # of stage reviews carried to the next stage, newest kept
MAX_FINDINGS = 60  # what a draft request keeps (packs.DraftRequest), each cut at 1,500 characters
STALE_RUNS = 8  # runs (two hours) a draft may fail to export before the pack's status says so
PUBLISH_LOG = os.environ.get("AC_PUBLISH_LOG", "/opt/ac-draft-publish/publish-stage.log")
BY = "automatic stage hand-off (draft_autoexport.py)"
START_BY = "automatic pack start (draft_autoexport.py; maintainer decision 2026-12-27)"
#: An original pack's own files: the Applied Commons licences (LICENSE.md of every pack).
OWN_LICENCE = "share-alike"
#: The worker a stage review is queued for (see Review above). AC's worker does not claim it; a
#: failed attempt hands it back. Whole-pack reviews stay with AC's worker: Mistral answered 1 of 5
#: pack-sized blind review cases (2026-12-26).
REVIEW_WORKER = "mistral-review"
HOUSE = ("house conventions: metric stock sold in Europe (C24 softwood, European hardwoods, ISO fasteners, "
         "fixings with declared capacities), millimetres, newtons and kilograms, euro prices")
FOCUS = {}  # a stage's own line, besides what its instructions say
TAIL = ("Nothing in this revision is released, built or tested, and the pack has not had its independent review "
        "before release.")
MARK = "## Required before release"
NOT_REVIEWED = f"""# Review record

**Status: drafted by the pipeline; its stage review is not back yet.** {TAIL}

## Stage reviews

{MARK}

1. A stage review of each drafted stage by a run that is not the drafting run (queued by the pipeline when the stage returns).
2. Deterministic checks pass on the exact revision being released.
3. Independent review of the whole pack by a reviewer that is not the generating run.
4. The maintainer accepts or rejects that review and grants package maturity.
"""


def headers():
    try:
        with open(os.environ.get("AC_MAINTAINER_TOKEN_FILE", "/etc/ac-maintainer/token")) as f:
            return {"X-AC-Maintainer": f.read().strip()}
    except OSError:
        return {}


def get(path):
    with urllib.request.urlopen(API + path, timeout=120) as r:
        return json.loads(r.read().decode())


def post(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers()})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, {"detail": e.read().decode(errors="replace")[:600]}


def run(*argv, check=True):
    return subprocess.run(argv, check=check, capture_output=True, text=True)


def job_detail(job_id):
    job = get(f"/jobs/{job_id}")
    return job.get("job") or job


def draft_jobs(state):
    """Every pack draft job, oldest first (what it drafts, and its state now), and the state of
    every pack-review job. What a job drafts never changes, so it is read once and kept in the
    state file."""
    known = state.setdefault("_jobs", {})
    out, reviews = [], {}
    for j in get("/jobs?brief=true"):
        if j["job_type"] == "pack-review":
            reviews[j["id"]] = j["status"]
        if j["job_type"] != "build-pack" or j["id"] < FIRST_JOB:
            continue
        m = known.get(str(j["id"]))
        if m is None or (j["status"] == "completed" and ("files" not in m or (m.get("draft") and "paths" not in m))):
            job = job_detail(j["id"])
            inp = job.get("input") or {}
            design = (inp.get("brief") or {}).get("design") or {}
            m = {"draft": inp.get("format") == "ac-pack-draft/1", "pack": inp.get("pack_id"),
                 "revision": inp.get("revision"), "stage": inp.get("stage"), "title": inp.get("title"),
                 "design": design.get("code"), "project": design.get("project_id"),
                 "hazard": inp.get("hazard") or "low"}
            if inp.get("format") == ARTICLE_FORMAT:
                m["article"] = inp.get("technology")
                m["corrects"] = inp.get("corrects_sha256")
            if j["status"] == "completed":
                out_ = job.get("output") or {}
                m["paths"] = sorted(out_.get("files") or {}) if not m.get("article") else []
                m["files"] = bool(out_.get("article") if m.get("article") else out_.get("files"))
            known[str(j["id"])] = m
        if m["draft"] and m["pack"] and m["revision"]:
            out.append(dict(m, id=j["id"], status=j["status"]))
    return sorted(out, key=lambda j: j["id"]), reviews


def save(state):
    with open(STATE, "w") as f:
        json.dump(state, f, indent=1)


def returned_of(jobs):
    return [j for j in jobs if j["status"] == "completed" and j.get("files")]


def drafts_of(returned):
    """The returned jobs of each stage, oldest first: those that drafted it, or (an earlier format's
    larger stages) wrote its files."""
    return {s: [j for j in returned if j["stage"] == s or set(j.get("paths") or ()) & set(STAGE_FILES[s])]
            for s in STAGES}


def group_of(stage):
    return next(g for g in GROUPS if stage in g)


def folder_of(key):
    pack, revision = key.split("/")
    return os.path.join(WT, "packs", pack, revision)


def started_of(state, key, design):
    """The start record of a revision this run started as the next revision of an existing pack;
    {} for any other revision."""
    s = ((state or {}).get("_started") or {}).get(design) or {}
    pack, revision = key.split("/")
    return s if s.get("pack") == pack and s.get("revision") == revision else {}


#: The larger stage each smaller one came out of on 2026-12-29: a start recorded before then carries both.
CAME_FROM = {"risk": "calculations", "tools": "materials", "economics": "costs", "tests": "build", "readme": "operation"}


def carried_of(state, key, design):
    """The stages a revision carries unchanged from the revision it follows, in stage order."""
    s = started_of(state, key, design)
    if s.get("carried") and s.get("stages") != len(STAGES):
        s["carried"] = [x for x in STAGES if x in s["carried"] or CAME_FROM.get(x) in s["carried"]]
        s["stages"] = len(STAGES)
    carried = s.get("carried") or []
    return [s for s in STAGES if s in carried]


def uncarry(state, key, design, stages):
    """The stages are drafted after all (a review found fault in their carried files)."""
    s = started_of(state, key, design)
    if s:
        s["carried"] = [x for x in s.get("carried") or [] if x not in stages]


def carry_args(state, key, design):
    """What an export of a revision is told about the stages it carries."""
    s = started_of(state, key, design)
    carried = carried_of(state, key, design)
    if not (carried and s.get("template")):
        return []
    return ["--carried-from", s["template"].split("/")[1], "--carried-stages", *carried]


def export_cmd(key, returned, state=None):
    pack, revision = key.split("/")
    title = next((j["title"] for j in reversed(returned) if j["title"]), None)
    design = next((j["design"] for j in reversed(returned) if j["design"]), None)
    if not (title and design):
        return None
    return ["python3", "-I", os.path.join(WT, "orchestrator/ops/packs/export_draft.py"), "--packs",
            os.path.join(WT, "packs"), "--pack", pack, "--revision", revision, "--title", title,
            "--design", design, "--api", API, "--jobs", *[str(j["id"]) for j in returned],
            *carry_args(state, key, design)]


def commit(key, subject, body):
    pack, revision = key.split("/")
    folder = f"packs/{pack}/{revision}"
    run("git", "-C", WT, "add", "--", folder)
    if run("git", "-C", WT, "diff", "--cached", "--quiet", "--", folder, check=False).returncode == 0:
        return False
    run("git", "-C", WT, *WHO, "commit", "-q", "-m", f"{pack} revision {revision}: {subject}", "-m", body,
        "--", folder)
    return True


def export(revisions, state, dry):
    done = []
    for key, jobs in sorted(revisions.items()):
        returned = returned_of(jobs)
        ids = [j["id"] for j in returned]
        if not ids or state.get(key) == ids:
            continue
        cmd = export_cmd(key, returned, state)
        if cmd is None:
            print(f"{key}: the draft names no title or design; skipped")
            continue
        print(f"{key}: jobs {ids}" + (" (dry run)" if dry else ""))
        if dry:
            continue
        out = run(*cmd, check=False)
        bad = state.setdefault("_export_failed", {})
        if out.returncode != 0 and "files; blockers" not in out.stdout:
            # The export did not get as far as the manifest: nothing of it is committed, and the
            # folder goes back to what is committed. Said in the pack's status after STALE_RUNS.
            detail = one_line((out.stdout + out.stderr)[-300:], 300)
            runs = bad[key]["runs"] + 1 if (bad.get(key) or {}).get("job") == ids[-1] else 1
            bad[key] = dict(bad.get(key) or {}, job=ids[-1], detail=detail, runs=runs)
            folder = f"packs/{key}"
            run("git", "-C", WT, "checkout", "-q", "--", folder, check=False)
            run("git", "-C", WT, "clean", "-fdq", "--", folder, check=False)
            save(state)
            print(f"{key}: export failed ({runs}): {detail}")
            continue
        review = os.path.join(folder_of(key), "engineering", "review.md")
        if not os.path.exists(review):
            os.makedirs(os.path.dirname(review), exist_ok=True)
            with open(review, "w", encoding="utf-8") as f:
                f.write(NOT_REVIEWED)
            out = run(*cmd, check=False)  # so the manifest counts the review record
        note_checks(key, ids[-1], out.stdout, state)
        if commit(key, f"draft as returned (jobs {', '.join(map(str, ids))})",
                  "Exported by draft_autoexport.py as soon as the drafting run returned it. A draft: "
                  "not build-ready; its review record says where it stands."):
            done.append(key)
        state[key] = ids
        bad.pop(key, None)
        save(state)
    print("committed:", done or "nothing new")


def export_articles(state, dry):
    """Each returned article (maintainer 2026-12-27, the article pilot) written to
    articles/<code>.md and committed, once a technology: the API refused any that failed its check
    against the material, and articles/check_articles.py checks it here against the live graph,
    as the site does. A technology that has an article file already keeps it, except for a
    correction the daily review asked for (maintainer 2026-12-29), and that only while the file is
    the text that was reviewed: an article changed since is left alone. A check that fails says why
    in the state and the article is not tried again; one that could not run is tried by the next run."""
    done = state.setdefault("_articles", {})
    bad = state.setdefault("_article_failed", {})
    for jid, code, corrects, rev in sorted(
            (int(i), m["article"], m.get("corrects") or "", m.get("revision") or "A")
            for i, m in (state.get("_jobs") or {}).items() if m.get("article") and m.get("files")):
        if str(jid) in bad or (code in done and (not corrects or done[code] >= jid)):
            continue
        rel = f"articles/{code}.md"
        path = os.path.join(WT, rel)
        before = None
        if corrects:
            if os.path.exists(path):
                with open(path, encoding="utf-8", newline="") as f:
                    before = f.read()
            if before is None or hashlib.sha256(before.encode("utf-8")).hexdigest() != corrects:
                bad[str(jid)] = f"{rel} is not the text that was reviewed"
                print(f"article {code} (job {jid}): {rel} changed since its review; correction left out")
                continue
        elif os.path.exists(path):
            bad[str(jid)] = f"{rel} is there already"
            print(f"article {code} (job {jid}): {rel} is there already; left for the maintainer")
            continue
        print(f"article {code}: job {jid}" + (" (dry run)" if dry else ""))
        if dry:
            continue
        text = (job_detail(jid).get("output") or {}).get("article")
        if not text:
            bad[str(jid)] = "the job returned no article"
            continue
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        out = run("python3", "-I", os.path.join(WT, "articles", "check_articles.py"), f"--api={API}", path,
                  check=False)
        if out.returncode != 0:
            if before is None:
                os.remove(path)
            else:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(before)
            errors = [line for line in out.stdout.splitlines() if line.startswith("ERROR ")]
            if errors:
                bad[str(jid)] = one_line("; ".join(errors), 600)
            print(f"article {code}: not exported: " + one_line((out.stdout + out.stderr)[-300:], 300))
            save(state)
            continue
        run("git", "-C", WT, "add", "--", rel)
        run("git", "-C", WT, *WHO, "commit", "-q", "-m", f"Article {code} revision {rev} (job {jid})", "-m",
            ("Corrected by AC's worker after the daily review, from" if corrects else
             "Written by AC's worker from") + " the material its job was given, checked against that material "
            "by the API and against the live graph by articles/check_articles.py; exported by "
            "draft_autoexport.py. " + ("The correction is not yet reviewed." if corrects else
                                       "Not yet independently reviewed."), "--", rel)
        done[code] = jid
        save(state)
        print(f"article {code}: committed")


def note_checks(key, job_id, stdout, state):
    """Keep the pack checks an export reports as failing. A check that fails does not keep a
    draft off the site: it is a finding, given to the stage review and to the next job."""
    failing = [" ".join(line.split())[:400] for line in stdout.splitlines() if line.startswith("FAIL")]
    state.setdefault("_look", {})[key] = [" ".join(line.split())[5:405] for line in stdout.splitlines()
                                          if line.startswith("LOOK ")][:20]
    checks = state.setdefault("_checks", {})
    if failing:
        checks[key] = {"job": job_id, "failing": failing[:8]}
        print(f"{key}: pack checks that fail: {'; '.join(failing[:8])}")
    else:
        checks.pop(key, None)


def failing_checks(key, state):
    """The pack checks that fail on the exported draft, as findings."""
    return ["PACK CHECK that fails on the exported draft, to settle in the file it names: " + c
            for c in ((state.get("_checks") or {}).get(key) or {}).get("failing") or []]


def one_line(text, limit=1500):
    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
    return " ".join(text.split())[:limit]


# ---- the review record ---------------------------------------------------------------

def read_review(key):
    path = os.path.join(folder_of(key), "engineering", "review.md")
    if not os.path.exists(path):
        return NOT_REVIEWED
    with open(path, encoding="utf-8") as f:
        return f.read()


def with_status(text, status):
    """The review record with its status line saying ``status``."""
    line = f"**Status: {status}** {TAIL}"
    lines = text.split("\n")
    for n, old in enumerate(lines):
        if old.startswith("**Status:"):
            lines[n] = line
            return "\n".join(lines)
    return "\n".join(lines[:1] + ["", line] + lines[1:])


def with_section(text, section):
    """The review record with one more stage review, before what release requires."""
    if "## Stage reviews" not in text:
        section = "## Stage reviews\n\n" + section
    if MARK in text:
        return text.replace(MARK, section + MARK, 1)
    return text.rstrip("\n") + "\n\n" + section


def identity(entry):
    """The reviewer as the review record names it: the stored reviewer when another model reviewed."""
    who = entry.get("reviewer") or ""
    if who and not who.startswith("ac-research worker"):
        return f"{who}; queued by the pipeline"
    return (f"ac-research worker (pack-review job {entry['job']}): a run of AC's worker that is not the "
            "drafting run, on the same model; queued by the pipeline")


def section_of(draft, entry, key=None):
    """A stage review as it is written into the review record of revision ``key``."""
    stage = entry["stage"]
    findings = entry.get("findings") or []
    lines = [f"### {stage.capitalize()} stage, as returned by draft job {draft}: pack review {entry['review']}", "",
             "| Field | Value |", "|---|---|",
             f"| Reviewer identity and type | {identity(entry)} |",
             f"| Scope | the {stage} stage's files, read against the stages drafted before it |",
             f"| Date | {str(entry.get('date') or '')[:10]} |",
             f"| Recommendation (approve, revise, reject) | {entry['recommendation']} |", ""]
    body = [one_line(entry.get("summary") or "", 3000), ""]
    for n, f in enumerate(findings, 1):  # a paragraph each: each is carried to the next stage whole
        body += [finding_line(f, f"{n}. "), ""]
    if entry.get("unchecked"):
        body += ["Not checked in this review: " + "; ".join(one_line(u, 400) for u in entry["unchecked"]) + ".", ""]
    return "\n".join(lines + [plain(line, key) for line in body]) + "\n"


CITE = re.compile(r"\b(AC-BP-[A-Z]{2})((?:,? (?:and )?AC-BP-[A-Z]{2})*),? revision ([A-Z])\b")  # as check_packs.py
PATH = re.compile(r"\bpacks/(AC-BP-[A-Z]{2})/([A-Z])\b")


def plain(text, key=None):
    """A reviewer's words as text for the review record of revision ``key``: a link written in
    them is not a link on the site, and a pack revision they name that is not in packs/, or
    another revision of the record's own pack, is not a citation (the pack checks fail on a
    citation that does not resolve, and on a pack naming another of its own revisions)."""
    own_pack, own_revision = key.split("/") if key else (None, None)

    def there(pack, revision):
        return os.path.isdir(os.path.join(WT, "packs", pack, revision)) and not (
            pack == own_pack and revision != own_revision)

    def cite(m):
        ids = [m.group(1)] + re.findall(r"AC-BP-[A-Z]{2}", m.group(2) or "")
        return m.group(0) if all(there(i, m.group(3)) for i in ids) else m.group(0).replace(" revision ", " rev. ")

    def path(m):
        return m.group(0) if there(m.group(1), m.group(2)) else m.group(0).replace("packs/", "packs / ")
    return PATH.sub(path, CITE.sub(cite, text.replace("](", "] (")))


def review_paragraphs(key):
    """The stage reviews recorded in the pack, as findings for the next stage: the newest
    review first, as many as fit CARRY_CHARS, a paragraph each."""
    text = read_review(key)
    if "## Stage reviews" not in text:
        return []
    body = text.split("## Stage reviews", 1)[1].split(MARK, 1)[0]
    kept, used = [], 0
    for section in reversed(["### " + s if n else s for n, s in enumerate(body.split("\n### "))]):
        paragraphs = [p.strip() for p in section.split("\n\n")]
        paragraphs = [one_line(p, 1500) for p in paragraphs if p and not p.startswith("|")]  # not the tables
        size = sum(len(p) for p in paragraphs)
        if kept and used + size > CARRY_CHARS:
            break
        kept += paragraphs
        used += size
    if not kept:
        return []
    return ["STAGE REVIEWS so far, from engineering/review.md, the newest first. Each condition or finding in "
            "them that names this stage, or that no stage has settled yet, is yours to settle:"] + kept


def write_review(key, text):
    path = os.path.join(folder_of(key), "engineering", "review.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def edit_review(key, returned, text, why, state=None, checks=True):
    """Write the review record, export again so the manifest counts it, and commit. False when
    the export fails outright: nothing is committed then. With state, the export says which
    stages the revision carries, and (unless checks is False) the pack checks are noted."""
    write_review(key, text)
    out = run(*export_cmd(key, returned, state), check=False)
    if out.returncode != 0 and "files; blockers" not in out.stdout:
        # No manifest was written for the changed record: committing it would make the site leave
        # the pack out. The folder goes back to what is committed; the next run tries again.
        print(f"{key}: export after the review record changed failed: {one_line((out.stdout + out.stderr)[-300:])}")
        folder = f"packs/{key}"
        run("git", "-C", WT, "checkout", "-q", "--", folder, check=False)
        run("git", "-C", WT, "clean", "-fdq", "--", folder, check=False)
        return False
    if state is not None and checks:
        note_checks(key, returned[-1]["id"], out.stdout, state)
    commit(key, why, "Written by draft_autoexport.py: the review record says what AC's worker found and "
                     "where the revision stands. A draft: not build-ready.")
    return True


# ---- stage reviews ---------------------------------------------------------------------

def stage_of(path):
    """The stage that writes a file; None for a file the export writes or no stage knows."""
    path = (path or "").strip().lstrip("./")
    if path in PIPELINE_FILES or path.startswith("tools/"):
        return None
    for stage in STAGES:
        if path in STAGE_FILES[stage]:
            return stage
    return "model" if path.startswith("design/") else None


def finding_line(f, lead="REVIEW FINDING "):
    """One finding as one paragraph of at most 1,500 characters (what a draft request keeps of each)."""
    where = " ".join(one_line(x, 150) for x in (f.get("file"), f.get("location")) if x)
    text = f"{lead}({f.get('severity')})" + (f", {where}" if where else "") + ": " + one_line(f.get("issue") or "", 800)
    if f.get("suggestion"):
        text += " Suggested: " + one_line(f["suggestion"], 350)
    return text[:1500]


def findings_by_stage(entry, now, furthest, severities=("blocker", "major"), carried=()):
    """A review's findings of the given severities, by the stage that writes the file each is in.
    A finding in a file of a stage not drafted yet is not one (the review reads a draft in
    progress), unless the revision carries that stage's files from the revision it follows; a
    finding in a file the export writes sends nothing back; one that names no file falls to the
    stage under review."""
    out = {}
    for f in entry.get("findings") or []:
        if f.get("severity") not in severities:
            continue
        path = (f.get("file") or "").strip()
        stage = stage_of(path) if path else now
        if stage is None or (STAGES.index(stage) > furthest and stage not in carried):
            continue
        out.setdefault(stage, []).append(f)
    return out


def targeted(findings, earlier):
    """The stages a new revision of an existing pack redrafts: those that write a file a finding
    of the earlier revision's review names (blocker, major or minor; a note is not one, a finding
    that names no file falls to the basis, one in a file the export writes to none), with the
    stages that follow from them (FOLLOWS) where the earlier revision has their files. Every
    stage when its review names none."""
    named = set()
    for f in findings:
        if f.get("severity") not in ("blocker", "major", "minor"):
            continue
        path = (f.get("file") or "").strip()
        stage = stage_of(path) if path else "basis"
        if stage:
            named.add(stage)
    for stage in list(named):
        for follower in FOLLOWS.get(stage, ()):
            if any(os.path.exists(os.path.join(earlier, p)) for p in STAGE_FILES[follower]):
                named.add(follower)
    return [s for s in STAGES if s in named] or list(STAGES)


def review_worker(whole):
    """Who a review is queued for: Mistral, which drafted nothing, for a stage and for the whole pack
    (maintainer 2026-12-29; one it cannot answer goes to AC's worker), or AC's worker ('unassigned')
    while the file review-on-qwen sits beside the state file."""
    if os.path.exists(os.path.join(os.path.dirname(STATE), "review-on-qwen")):
        return "unassigned"
    return REVIEW_WORKER


def reviewed_by(worker):
    return "AC's worker" if worker in (None, "unassigned") else "Mistral in the daily review window"


def recorded(state, key):
    """The recorded reviews of a revision, oldest first, as (draft job, entry)."""
    asked = (state.get("_reviews") or {}).get(key) or {}
    return sorted(((int(d), a) for d, a in asked.items() if "review" in a), key=lambda x: x[0])


def earlier_review(state, key, stage, draft):
    """The newest recorded review of an earlier draft of the same group of stages, as ((draft job, pack
    review), its blocker and major findings); (None, []) for a group's first review."""
    done = [(d, a) for d, a in recorded(state, key) if a.get("stage") in group_of(stage) and d < int(draft)]
    if not done:
        return None, []
    d, a = done[-1]
    return (d, a["review"]), [f for f in a.get("findings") or [] if f.get("severity") in ("blocker", "major")]


def file_versions(returned, path):
    """The jobs that wrote a file, with its text, oldest first."""
    out = []
    for j in returned:
        if path in (j.get("paths") or ()):
            out.append((j["id"], ((job_detail(j["id"]).get("output") or {}).get("files") or {}).get(path)))
    return out


def late_findings(state, key, draft, entry, returned):
    """The new major findings of a review of corrected files that are in files the correction did not
    touch: they were there to be found the first time, so they wait for the final review instead of
    sending the stage round again. A blocker never waits."""
    before = [(d, a) for d, a in recorded(state, key) if a.get("stage") in group_of(entry["stage"]) and d < int(draft)]
    if not before or entry.get("whole"):
        return []
    since, prior = before[-1]
    was = {f.get("file") for f in prior.get("findings") or [] if f.get("severity") in ("blocker", "major")}
    out = []
    for f in entry.get("findings") or []:
        path = f.get("file") or ""
        if f.get("severity") != "major" or not path or path in was:
            continue
        versions = file_versions(returned, path)
        then = [t for i, t in versions if i <= since]
        if versions and then and then[-1] == versions[-1][1]:
            out.append(f)
    return out


NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def _leaves(node, path=""):
    """A JSON file's values by path; a list's objects by their id."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k not in ("source", "note", "notes"):
                yield from _leaves(v, f"{path}/{k}")
    elif isinstance(node, list):
        for n, v in enumerate(node):
            yield from _leaves(v, f"{path}/{(v.get('id') if isinstance(v, dict) else None) or n}")
    else:
        yield path, node if isinstance(node, (str, bool)) else "#"


def changed(path, old, new):
    """Whether a data file changed in substance. Numbers reach the later files through value marks and
    expressions, so a changed number alone needs no redraft, and neither does a value that was only
    added (except to the model, where an added part is a changed design)."""
    if path.endswith(".json"):
        try:
            a, b = dict(_leaves(json.loads(old))), dict(_leaves(json.loads(new)))
        except ValueError:
            return True
        return a != b if path == "design/model.json" else any(b.get(k) != v for k, v in a.items())
    return NUMBER.sub("#", " ".join(old.split())) != NUMBER.sub("#", " ".join(new.split()))


def stale_paths(key, last):
    """The data files a stage's newest draft was written from that have since changed in substance."""
    earlier = (job_detail(last["id"]).get("input") or {}).get("earlier") or {}
    out = []
    for path, text in sorted(earlier.items()):
        f = os.path.join(folder_of(key), path)
        if not path.endswith((".json", ".csv")) or path in STAGE_FILES[last["stage"]] or not os.path.isfile(f):
            continue
        with open(f, encoding="utf-8", errors="replace") as fh:
            if changed(path, text, fh.read()):
                out.append(path)
    return out


def code_report(key, attached):
    """What code settles about the whole pack before its review (packs/review_report.py), so that the
    reviewer does not do it again; empty when it cannot be had. A draft's own code is not run."""
    tool = os.path.join(WT, "packs", "review_report.py")
    if not os.path.isfile(tool):
        return ""
    try:
        p = subprocess.run([sys.executable, "-I", tool, folder_of(key), "--attached=-"], input=json.dumps(sorted(attached)),
                           capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return p.stdout.strip()[:8000] + "\n" if p.stdout.startswith("DONE BY CODE") else ""


def ask_review(key, last, returned, state, dry):
    """Queue the stage review of the newest returned draft: the revision's text files as they
    stand, with what the reviewer is to look at."""
    pack, revision = key.split("/")
    folder, stage = folder_of(key), last["stage"]
    carried = carried_of(state, key, last["design"])
    drafts = drafts_of(returned)
    drafted = [s for s in STAGES if s in carried or drafts[s]]
    group = [s for s in group_of(stage) if drafts[s]]
    later = [s for s in STAGES if s not in drafted]
    paths = ["manifest.json", *(p for s in group for p in STAGE_FILES[s])]
    for s in reversed(drafted):
        paths += STAGE_FILES[s]
    paths += ["design/model-report.md", "design/parts.csv", "engineering/review.md"]
    files, left, total = {}, [], 0
    for p in dict.fromkeys(paths):
        f = os.path.join(folder, p)
        if not os.path.isfile(f):
            continue
        with open(f, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if total + len(text) > REVIEW_CHARS:
            left.append(p)
            continue
        files[p] = text
        total += len(text)
    if "manifest.json" not in files:
        return f"no manifest.json in {folder}"
    with open(os.path.join(folder, "manifest.json"), "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    mine = ", ".join(p for s in group for p in STAGE_FILES[s] if p in files)
    focus = [("every stage is now drafted: this is the final check of the whole pack. Read it as the person who "
              "will build from it, in README.md's order, from the parts list to the finished thing in use, and say "
              "where you would have to stop, guess or look twice" if not later else
              f"this is a draft in progress, reviewed stage by stage. The {stage} stage has just been drafted "
              f"(draft job {last['id']}): review these files ({mine}) and whether they agree with the stages "
              "drafted before it")[:400],
             ("give each finding the path of the file that must change, so it goes to the stage that writes it"
              + (f"; the stages not drafted yet ({', '.join(later)}) and the files they will write are not findings"
                 if later else ""))[:400],
             "check the geometry and the arithmetic yourself: whether the parts as placed do what the design "
             "needs (each joint bears, hooks or clamps; no two parts share space; every named point is where the "
             "thing is), and whether each check could fail. A check that compares a value with itself or with a "
             "constant proves nothing",
             "blocker or major means it must change before the next stage builds on it; everything else is minor "
             "or a note",
             "code writes results.json, results.md, the cut list, the stock plan, the BOM prices and the values in "
             "the texts: a wrong number is a finding in the file it comes from (checks.json, parameters.json, "
             "stock.json, prices.csv); a finding that rests on arithmetic gives its sum in 'calculation'",
             HOUSE]
    if not later:
        focus.insert(1, "look for what review by parts cannot see: a requirement no part answers, two files that "
                        "describe different designs, a step that needs a part, tool or fact given nowhere, a decision "
                        "explained in a way a later change overtook, and text said twice")
        focus.insert(2, "the lines marked LOOK in check_report are places code noticed and could not judge: judge each")
    if carried:
        source = (started_of(state, key, last["design"]).get("template") or "/").split("/")[1]
        focus.insert(1, (f"the {', '.join(carried)} stage files are carried unchanged from revision {source}: "
                         "a place where they no longer agree with the redrafted files is a finding")[:400])
    if stage == "basis":
        focus.insert(1, ("the basis fixes requirements, configuration and parameters: strength, stiffness and "
                         "stability are checked in code by the calculations stage, so their absence here is not a "
                         "finding; a configuration that cannot work is")[:400])
    # A correction is reviewed against what its earlier review found (maintainer 2026-12-28): the target does not
    # move with each reviewer.
    earlier, prior = earlier_review(state, key, stage, last["id"])
    earlier_text = ""
    if prior:
        focus.insert(1, (f"this draft corrects draft job {earlier[0]}, whose review (pack review {earlier[1]}) found "
                         "the faults under EARLIER FINDINGS in check_report: say in the summary whether this draft "
                         "settles each; one it does not settle is a finding again")[:400])
        focus.insert(2, ("raise a new finding as blocker or major only where the design would not work, would be "
                         "unsafe or misses a requirement it states; anything else new is minor")[:400])
        earlier_text = (f"EARLIER FINDINGS (pack review {earlier[1]} of draft job {earlier[0]}), to check first:\n"
                        + "\n".join(finding_line(f, "EARLIER FINDING ") for f in prior) + "\n")
    late = [f for _, a in recorded(state, key) for f in a.get("late") or []] if not later else []
    if late:
        earlier_text += ("FINDINGS LEFT FOR THIS REVIEW by the stage reviews, to judge now:\n"
                         + "\n".join(finding_line(f, "LEFT FINDING ") for f in late[:20]) + "\n")
    if not later:
        earlier_text += "".join(f"LOOK {x}\n" for x in (state.get("_look") or {}).get(key) or [])
        earlier_text = code_report(key, files) + earlier_text
    if left:
        focus.append(("left out of 'files' for size: " + ", ".join(left))[:400])
    head = run("git", "-C", WT, "rev-parse", "HEAD", check=False).stdout.strip()
    request = {"pack_id": pack, "revision": revision, "title": last["title"], "manifest_sha256": sha,
               "commit": head[:64], "location": f"packs/{pack}/{revision}", "requested_by": BY,
               "hazard": last["hazard"], "files": files, "focus": focus, "worker": review_worker(not later),
               "check_report": (f"A draft in progress. Stages drafted: {', '.join(drafted)}"
                                + (f" (carried unchanged: {', '.join(carried)})" if carried else "") + ". Not drafted: "
                                f"{', '.join(later) or 'none'}. The outcome of the deterministic checks is in "
                                "manifest.json: status.blockers and status.limitations.\n"
                                + earlier_text + "\n".join(failing_checks(key, state)))[:20_000]}
    print(f"{key}: stage review of the {stage} stage (draft job {last['id']}): {len(files)} files, {total} "
          "characters" + (" (dry run)" if dry else ""))
    if dry:
        return None
    status, body = post("/packs/reviews/requests", request)
    job = (body.get("job") or {}).get("id") if status == 200 else None
    asked = state.setdefault("_reviews", {}).setdefault(key, {})
    if job is None:
        tried = state.setdefault("_ask_failed", {})
        tried[f"{key}:{last['id']}"] = tried.get(f"{key}:{last['id']}", 0) + 1
        problem = f"{status} {one_line(body, 300)}"
        if tried[f"{key}:{last['id']}"] >= MAX_FAILED:  # no review can be had: go on without one, and say so
            asked[str(last["id"])] = {"job": None, "stage": stage, "problem": problem}
        save(state)
        return f"the stage review could not be requested: {problem}"
    asked[str(last["id"])] = {"job": job, "stage": stage, "manifest": sha, "worker": request["worker"],
                              **({} if later else {"whole": True})}
    save(state)
    print(f"{key}: pack-review job {job}")
    return None


def record_reviews(key, reviews, state):
    """Stage reviews that have returned and are not yet in the review record: (draft job, entry)."""
    asked = (state.get("_reviews") or {}).get(key) or {}
    waiting = {d: a for d, a in asked.items() if a.get("job") and "review" not in a
               and reviews.get(a["job"]) == "completed"}
    if not waiting:
        return []
    pack, revision = key.split("/")
    stored = {r["job_id"]: r for r in get(f"/packs/reviews?pack_id={pack}&revision={revision}&limit=200")}
    new = []
    for draft, a in sorted(waiting.items(), key=lambda x: int(x[0])):
        r = stored.get(a["job"])
        if r is None:
            continue
        a.update(review=r["id"], recommendation=r["recommendation"], date=str(r.get("created_at") or ""),
                 reviewer=one_line(r.get("reviewer") or "", 400),
                 summary=one_line(r.get("summary") or "", 3000),
                 findings=[{k: one_line(f.get(k) or "", 1500) for k in ("severity", "file", "location", "issue",
                                                                         "suggestion")}
                           for f in r.get("findings") or []],
                 unchecked=[one_line(u, 400) for u in (r.get("unchecked") or [])[:12]])
        new.append((draft, a))
    return new


# ---- what a revision needs next -----------------------------------------------------------

def template_of(state, design):
    """The pack revision a revision's stages are drafted from: its own last revision for a new
    revision of an existing pack, else TEMPLATE."""
    return ((state.get("_started") or {}).get(design) or {}).get("template") or TEMPLATE


def self_corrected(state, key, model_drafts):
    """Whether the second model draft was the model's correction of its own checks: the first
    was never sent for review."""
    asked = (state.get("_reviews") or {}).get(key) or {}
    return len(model_drafts) >= 2 and str(model_drafts[0]["id"]) not in asked


def same_files(a, b, stage):
    """Whether two returned drafts of a stage hold the same files."""
    fa = (job_detail(a["id"]).get("output") or {}).get("files") or {}
    fb = (job_detail(b["id"]).get("output") or {}).get("files") or {}
    return bool(fa) and all(fa.get(p) == fb.get(p) for p in STAGE_FILES[stage])


def diagnosis(key, state, drafts):
    """Why a stage is blocked, for whoever takes it up: the files its reviews kept finding fault
    with (blocker and major findings in more than one review of it), and what its newest draft
    says must change (the first of its gaps)."""
    asked = (state.get("_reviews") or {}).get(key) or {}
    count = {}
    for d in drafts:
        entry = asked.get(str(d["id"])) or {}
        for name in {f.get("file") or "no file named" for f in entry.get("findings") or []
                     if f.get("severity") in ("blocker", "major")}:
            count[name] = count.get(name, 0) + 1
    recurring = sorted((x for x in count.items() if x[1] > 1), key=lambda x: (-x[1], x[0]))[:4]
    gaps = ((job_detail(drafts[-1]["id"]).get("output") or {}).get("gaps") or [])[:1]
    said = []
    if recurring:
        said.append("diagnosis: its reviews kept finding fault in "
                    + ", ".join(f"{name} ({n} reviews)" for name, n in recurring))
    if gaps:
        said.append("its newest draft says: " + one_line(gaps[0], 400))
    return "; ".join(said) or "diagnosis: no finding recurs across its reviews"


def next_job(key, jobs, state, reviews):
    """What a revision needs next. None: a job is in hand, or nothing has returned. Otherwise a
    dict with one of: 'wait' (a reason, for the log), 'review' (the draft job to review), 'draft'
    (a stage, with 'redraft', 'findings', 'last', 'status'), 'hold' or 'done' (the status to show)."""
    if any(j["status"] in ("queued", "running") for j in jobs):
        return None
    returned = returned_of(jobs)
    if not returned:
        # A pack whose first job has ended with nothing: once more, then it is given up.
        first = jobs[-1]
        failed = [j["id"] for j in jobs if j["status"] == "failed"]
        if first["status"] == "cancelled" or len(failed) >= MAX_FAILED or not (first["title"] and first["design"]):
            return {"hold": f"given up: the first job of this pack ended with nothing (jobs "
                            f"{', '.join(str(j['id']) for j in jobs)}: {first['status']})."}
        started = (state.get("_started") or {}).get(first["design"]) or {}
        carried = carried_of(state, key, first["design"])
        return {"draft": next(s for s in STAGES if s not in carried), "redraft": None,
                "findings": list(started.get("findings") or []), "last": first,
                "status": None, "attempt": len(failed) + 1, "template": template_of(state, first["design"]),
                "focus": started.get("focus") or start_focus(started.get("licence") or "unknown")}
    if state.get(key) != [j["id"] for j in returned]:
        return {"wait": "its newest draft is not exported; nothing is handed on from stale files"}
    newest, last = jobs[-1], returned[-1]
    if newest["status"] == "cancelled":
        return {"hold": f"held for the maintainer: draft job {newest['id']} was cancelled, so its next job is "
                        "yours to queue."}
    if last["stage"] not in STAGES or not last["title"] or not last["design"]:
        return {"wait": f"job {last['id']} names no known stage, title or design"}
    stage = last["stage"]
    drafts = drafts_of(returned)
    furthest = max(n for n, s in enumerate(STAGES) if drafts[s])
    carried = carried_of(state, key, last["design"])
    source = (started_of(state, key, last["design"]).get("template") or "/").split("/")[1]
    output = job_detail(last["id"]).get("output") or {}
    failing = [one_line(c, 600) for c in ((output.get("model") or {}).get("failing") or [])]

    def draft(to, redraft, findings, status, rejection=0):
        failed = [j["id"] for j in jobs if j["id"] > last["id"] and j["status"] == "failed" and j["stage"] == to]
        if len(failed) >= MAX_FAILED:
            return {"hold": f"held for the maintainer: the {to} stage has failed {len(failed)} times "
                            f"(jobs {', '.join(map(str, failed))})."}
        return {"draft": to, "redraft": redraft, "findings": findings, "last": last, "status": status,
                "attempt": len(failed) + 1, "rejection": rejection, "template": template_of(state, last["design"])}

    # A model whose own checks fail is corrected before anyone reads it, once.
    if stage == "model" and failing and len(drafts["model"]) == 1:
        return draft("model", last["id"], [
            "The model's own checks fail: " + "; ".join(failing) + ". Change the design so that each passes. "
            "Where a requirement of design-basis.md cannot be met, keep the check as it is and say in 'gaps' "
            "which requirement must change and to what. Do not loosen a check to make it pass."],
            f"the model's own checks fail (draft job {last['id']}); a correction is being drafted.")

    if stage == "basis" and "design/parameters.json" not in (output.get("files") or {}) \
            and any(NO_REFERENCE.search(str(g)) for g in output.get("gaps") or []):
        return {"hold": f"held: no existing design to start from was found (draft job {last['id']}); its search is in "
                        "sources/sources.md. A published design with its dimensions, added to the technology's "
                        "knowledge, lets it start again."}

    def gathered():
        """What the next stage is told: failing checks, the reviews so far and the gaps of the stages before it."""
        checks, gaps = [], []
        for earlier in reversed(STAGES[:furthest + 1]):  # the newest stage first: a request keeps 60 findings
            if not drafts[earlier]:
                continue
            j = drafts[earlier][-1]  # the newest returned job of a stage speaks for it
            out = output if j["id"] == last["id"] else (job_detail(j["id"]).get("output") or {})
            for check in (out.get("model") or {}).get("failing") or []:
                checks.append(f"The model's check that still fails (job {j['id']}), carried as open: "
                              + one_line(check, 600))
            for gap in (out.get("gaps") or [])[:12]:
                gaps.append(f"GAP raised by the {earlier} stage (job {j['id']}): " + one_line(gap))
        return (checks + failing_checks(key, state) + review_paragraphs(key) + gaps)[:MAX_FINDINGS]

    def corrected(to, asked, said):
        """The correction of a stage a review found fault in, or why there is none."""
        # Every draft of a stage after its first answered a rejection, except the model's correction of its
        # own checks and a draft that brought it up to date; this review is one more.
        own = 1 if to == "model" and self_corrected(state, key, drafts["model"]) else 0
        rejection = len(drafts[to]) - own - len([j for j in drafts[to] if j["id"] in refreshed(state, key)])
        if rejection > MAX_REJECTIONS:
            return {"hold": f"blocked: {said}; the {to} stage has had {rejection} substantive rejections (a "
                            "correction, a root-cause revision and a reassessment did not settle them), so it "
                            "takes no development place; " + diagnosis(key, state, drafts[to]) + "."}
        if rejection >= 2 and same_files(drafts[to][-1], drafts[to][-2], to):
            return {"hold": f"blocked: {said}; the {to} stage's correction (draft job {drafts[to][-1]['id']}) "
                            f"returned the same files as draft job {drafts[to][-2]['id']}, so it takes no "
                            "development place; " + diagnosis(key, state, drafts[to]) + "."}
        minor = findings_by_stage(asked, stage, furthest, ("minor",)).get(to, [])
        how = {2: " (second rejection: the root cause)",
               3: " (third rejection: the requirements and assumptions are reassessed)"}.get(rejection, "")
        return draft(to, drafts[to][-1]["id"],
                     ([finding_line(f) for f in faults(asked)[to] + minor] + failing_checks(key, state))[:MAX_FINDINGS],
                     f"{said}; the {to} stage is being redrafted on its findings{how}.", rejection)

    def faults(asked):
        """A review's blocker and major findings by the stage to correct, without those left for the end."""
        late = asked.get("late") or []
        found = findings_by_stage(dict(asked, findings=[f for f in asked.get("findings") or [] if f not in late]),
                                  asked["stage"], furthest, carried=carried)
        return {s: v for s, v in found.items() if drafts[s]}  # one not drafted yet reads them when it is

    # The stages a review found fault in are all corrected before the next review.
    asked = ((state.get("_reviews") or {}).get(key) or {}).get(str(last["id"]))
    past = recorded(state, key)
    if asked is None and past and past[-1][1]["recommendation"] in ("revise", "reject"):
        since, entry = past[-1]
        waiting = [s for s in STAGES if s in faults(entry) and drafts[s][-1]["id"] <= since]
        if waiting:
            return corrected(waiting[0], entry, f"pack review {entry['review']} ({entry['recommendation']}): the {stage} "
                                                "stage is corrected")
    # Then the rest of the group: its stages are reviewed together. A stage brought up to date after the
    # calculations is read by the final review.
    if asked is None:
        rest = [s for s in group_of(stage) if s not in carried and not drafts[s]]
        if rest:
            return draft(rest[0], None, gathered(), f"the {stage} stage (draft job {last['id']}) is drafted; the {rest[0]} "
                                                    "stage is being drafted, and they are reviewed together.")
        everything = all(drafts[s] or s in carried for s in STAGES)
        quiet = last["id"] in refreshed(state, key) and stage not in ("basis", "model", "calculations")
        plan = out_of_date(key, state, drafts, draft) if everything or quiet else None
        if plan:
            return plan
        if not quiet or everything:
            return {"review": last}
        asked = {"stage": stage, "job": None, "refreshed": True}
    job_state = reviews.get(asked.get("job"))
    if job_state in ("queued", "running"):
        return None
    if "review" in asked:
        by = asked.get("reviewer") or ""
        who = "Mistral" if by.startswith("Mistral") else "Claude" if by.startswith("Claude") else "AC's worker"
        said = (f"the {stage} stage (draft job {last['id']}) was reviewed by {who} (pack review "
                f"{asked['review']}: {asked['recommendation']})")
        found = findings_by_stage(asked, stage, furthest, carried=carried)
        reopened = [s for s in carried if s in found]
        if reopened and asked["recommendation"] in ("revise", "reject"):
            # A finding in a file carried from the earlier revision: that stage is drafted after all, in
            # its turn, and reads the finding in the review record.
            uncarry(state, key, last["design"], reopened)
            carried = carried_of(state, key, last["design"])
            said += (f"; its findings in files carried from revision {source} reopen the "
                     f"{', '.join(reopened)} stage{'s' if len(reopened) > 1 else ''}")
        found = faults(asked)
        late = len(asked.get("late") or [])
        if late:
            said += f"; {late} new finding{'s' if late > 1 else ''} in files the correction did not touch wait{'' if late > 1 else 's'} for the final review"
        if asked["recommendation"] in ("revise", "reject") and found:
            if asked.get("whole") and len([1 for _, a in past if a.get("whole")]) >= FINAL_REVIEWS:
                return {"hold": f"held for the maintainer: every stage is drafted and the final review's corrections are "
                                f"made; its confirmation (pack review {asked['review']}) still finds: "
                                + "; ".join(one_line(f.get("issue") or "", 200) for v in found.values() for f in v)[:900] + "."}
            return corrected(next(s for s in STAGES if s in found), asked, said)
    elif asked.get("refreshed"):
        said = f"the {stage} stage (draft job {last['id']}) is up to date with the files before it"
    else:
        said = (f"the review of the {stage} stage (draft job {last['id']}) "
                + (f"returned nothing (pack-review job {asked['job']}: {job_state})" if asked.get("job")
                   else "could not be requested")
                + ", so it is not reviewed")

    # The next stage that has no draft yet and is not carried.
    remaining = [s for s in STAGES if s not in carried and not drafts[s]]
    if not remaining:
        every = f"every stage is drafted or carried from revision {source}" if carried else "every stage is drafted"
        return {"done": f"{every}; {said}. Release is the maintainer's decision."}
    plan = out_of_date(key, state, drafts, draft)
    if plan:
        return plan
    to = remaining[0]
    return draft(to, None, gathered(), f"{said}; the {to} stage is being drafted.")


def refreshed(state, key):
    """The draft jobs of a revision that brought a stage up to date (no review rejected it)."""
    return set((state.get("_refreshed") or {}).get(key) or [])


def out_of_date(key, state, drafts, draft):
    """The plan that brings the earliest stage written from files that have since changed up to date."""
    for s in STAGES:
        if not drafts[s] or drafts[s][-1]["stage"] != s:
            continue
        if len([j for j in drafts[s] if j["id"] in refreshed(state, key)]) >= MAX_REFRESH:
            continue
        moved = stale_paths(key, drafts[s][-1])
        if moved:
            return dict(draft(s, drafts[s][-1]["id"], [
                "'previous' was written from earlier files that have since changed: " + ", ".join(moved) + ". Read them "
                "in 'earlier', change what no longer agrees with them, and leave the rest as it is."],
                f"the {s} stage is being brought up to date with {', '.join(moved)}."), refresh=True)
    return None


def queue_draft(key, plan, dry):
    """Queue the draft job of a plan; the problem, if it could not be queued."""
    stage, redraft, findings, last = plan["draft"], plan["redraft"], plan["findings"], plan["last"]
    pack, revision = key.split("/")
    focus = list(plan.get("focus") or [
        ("a correction: 'findings' are what the stage review or the model's own checks ask to change; settle "
         "each, or say in 'gaps' why it cannot be settled in these files") if redraft else
        ("there is no earlier draft of these files: 'findings' are the gaps the earlier stages raised and "
         "the stage reviews so far; settle each that falls to this stage and carry the rest in 'gaps'"),
        HOUSE])
    if stage in FOCUS:
        focus.append(FOCUS[stage])
    if plan.get("rejection") in ESCALATION:
        focus.append(ESCALATION[plan["rejection"]])
    if plan.get("attempt", 1) > 1:
        # The API keeps one job for one request: a job that failed is not queued again unless the
        # request differs, so a new attempt says that it is one.
        focus.append(f"attempt {plan['attempt']}: the earlier job of this request ended without a result")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as f:
        f.write("\n\n".join(findings))
    cmd = ["python3", "-I", os.path.join(WT, "orchestrator/ops/packs/draft_job.py"), "--packs",
           os.path.join(WT, "packs"), "--pack", pack, "--revision", revision, "--stage", stage,
           "--title", last["title"], "--design", last["design"], "--template", plan.get("template") or TEMPLATE,
           "--hazard", last["hazard"], "--by", BY, "--api", API]
    if findings:
        cmd += ["--findings", f.name]
    if last.get("project"):
        cmd += ["--project", str(last["project"])]
    if redraft:
        cmd += ["--redraft", str(redraft)]
    for line in focus:
        cmd += ["--focus", line]
    if dry:
        cmd.append("--dry-run")
    out = run(*cmd, check=False)
    os.unlink(f.name)
    what = f"{stage}" + (f" (correction of job {redraft})" if redraft else "") + f", {len(findings)} findings"
    tail = " ".join((out.stdout + out.stderr).split())[-300:]
    if out.returncode != 0:
        print(f"{key}: {what}: not queued: {tail}")
        return f"the {stage} job could not be queued: {tail[-200:]}"
    answer = {}
    for line in out.stdout.splitlines():
        if line.startswith("200 {"):
            try:
                answer = json.loads(line[4:])
            except ValueError:
                pass
    held = answer.get("job") or {}
    if answer.get("queued") is False and held.get("status") not in ("queued", "running"):
        # The same request exists already and is not running: nothing was queued.
        print(f"{key}: {what}: not queued: the API holds this request as job {held.get('id')} ({held.get('status')})")
        return (f"the {stage} job was not queued: the API already holds this request as job {held.get('id')} "
                f"({held.get('status')})")
    print(f"{key}: {what}" + (" (dry run): " if dry else ": ") + tail)
    plan["job"] = held.get("id")
    return None


# ---- starting the next pack -----------------------------------------------------------------

def start_focus(licence):
    return ["the first stage of a new pack for a published design: the pack holds the design in-house (one "
            "selected configuration with its duty, dimensions and materials, each with its source) and does not "
            "send the builder elsewhere for them",
            f"the design's licence class is '{licence}': copy from its files only what its licence allows, with "
            "attribution in ATTRIBUTION.md, and say which licence the derived files carry; mark non-commercial "
            "material; nothing is copied from a source whose licence is unknown or restricted",
            HOUSE]


def original_focus():
    return ["the first stage of a new pack for an original Applied Commons design: no open design of this "
            "technology is ready to build from. Find a published one all the same (this brief's sources and "
            "'reference_packs', then established practical references such as extension bulletins and plan "
            "services, then the web) and adapt its layout and dimensions to the capability's outcome",
            "dimensions, loads and proportions are facts and may be used with their source; drawings, files and text of a "
            "design whose licence is unknown or restricted are not copied; attribute in ATTRIBUTION.md",
            "choose the simplest configuration that meets the outcome, one whose geometry and loads the basis can "
            "fix completely and check by hand: give every dimension a mechanism needs, and prefer fixed or simply "
            "pivoted parts to linkages",
            "the pack's own files carry the Applied Commons licences (CERN-OHL-S-2.0 design files, CC-BY-SA-4.0 "
            "documents, GPL-3.0-or-later software); mark any non-commercial material",
            HOUSE]


def start_original(t, export, ids, state, dry):
    """Record the design an original pack realises (a candidate design of technology ``t``, under
    AC's own origin; the maintainer approves designs) and queue its basis stage. Returns (pack,
    design code, problem). A design recorded by a start that was not queued is used again."""
    originals = state.setdefault("_originals", {})
    name = " ".join(f"{t.get('name') or t['code']} (AC original)".split())[:200]
    code = originals.get(t["code"])
    pack = ("AC-BP-" + code[6:].upper()) if code else new_pack_id(name, ids | {
        "AC-BP-" + i["code"][6:].upper() for i in export["implementations"] if i["code"].startswith("ac-bp-")})
    code = code or "ac-bp-" + pack[6:].lower()
    risk = (t.get("risk") or {}).get("class")
    plan = {"draft": "basis", "redraft": None, "findings": [], "attempt": 1, "focus": original_focus(),
            "last": {"title": name, "design": code, "project": None,
                     "hazard": "high" if risk == "high" else "low" if risk == "low" else "moderate"}}
    if dry:
        print(f"(dry run) would record design {code} of {t['code']} and start {pack}")
        return pack, code, None
    if t["code"] not in originals:
        status, body = post("/graph/updates", {
            "origin": "applied-commons", "proposed_by": START_BY,
            "summary": f"Original pack {pack}: a candidate design of {t['code']}",
            "implementations": [{
                "code": code, "capability": t["capability"], "name": name, "kind": "design",
                "technology": t["code"], "pathway": "fabricate", "licence_class": OWN_LICENCE,
                "description": (f"Engineering pack {pack}: an original Applied Commons design of {t.get('name') or t['code']}, "
                                f"chosen and specified in the pack; its revisions are in the AC repository at packs/{pack}/.")}]})
        made = (body or {}).get("counts") or {}
        if status != 200 or not (made.get("implementations_created") or made.get("implementations_updated")):
            return pack, code, f"its design record was not made ({status}: {one_line(json.dumps(body), 300)})"
        originals[t["code"]] = code
        save(state)
    return pack, code, queue_draft(f"{pack}/A", plan, False)


def pipeline_status(export, revisions, resting, state):
    """Readiness, eligibility and throughput for the status file (maintainer 2026-12-27):
    technologies ready (approved, fabricated, E3+, not safety-critical, capability approved and
    serving a need), designs eligible (ready open designs) and originals eligible (ready
    technologies with sources and no ready design), what a free place starts next, whether a place
    is free, and the drafts and pack reviews returned in the last 7 days."""
    started = state.get("_started") or {}
    taken, _ids = pack_designs(revisions, started)
    skip = skipped(state.get("_start_failed") or {})
    reusable = set((state.get("_originals") or {}).values()) - set(started)
    work = new_work(export, taken, skip, reusable)
    active = sorted(k for k in revisions if k not in resting)
    week = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 7 * 86400))  # the API's times are UTC

    def recent(j):
        return (j.get("completed_at") or "")[:19] >= week
    jobs = get("/jobs?brief=true") or []
    return {"technologies_ready": len(technologies_ready(export)),
            "designs_eligible": len(ready_designs(export, taken, skip)),
            "originals_eligible": len([w for w in work if w[0] == "original"]),
            "places": {"in_development": len(active), "of": MAX_PACKS, "kept_for_new_work": NEW_PLACES,
                       "free": max(0, MAX_PACKS - len(active))},
            "next": [(w[1]["code"] if w[0] == "design" else w[2]["code"] + " (original)") for w in work[:5]],
            "drafts_returned_7d": sum(1 for j in jobs if j.get("job_type") == "build-pack"
                                      and j.get("status") == "completed" and recent(j)),
            "pack_reviews_7d": sum(1 for j in jobs if j.get("job_type") == "pack-review"
                                   and j.get("status") == "completed" and recent(j))}


def level(record):
    """The evidence level the graph holds as supported for a design or technology (0 when none)."""
    try:
        return int((record.get("evidence_maturity") or {}).get("level") or 0)
    except (TypeError, ValueError):
        return 0


def need_layers(export):
    """The most basic need layer each capability serves (capabilities that serve no need are absent)."""
    need_layer = {c["name"]: c["layer"] for c in export.get("categories") or []
                  if c.get("track") == "need" and c.get("layer") is not None}
    layers = {}
    for link in export.get("links") or []:
        if link.get("category") in need_layer:
            layers[link["capability"]] = min(need_layer[link["category"]], layers.get(link["capability"], 99))
    return layers


def contribution(export):
    """How many capabilities depend on each capability (its productive contribution: what it helps
    establish), from the graph's dependencies."""
    count = {}
    for d in export.get("dependencies") or []:
        if d.get("requires"):
            count[d["requires"]] = count.get(d["requires"], 0) + 1
    return count


def rank(capability, layers, helps):
    """The order of work for a capability: its productive system (SYSTEMS, the local priorities),
    then how many capabilities depend on it, then the most basic need it serves."""
    return (system_of(capability), -helps.get(capability, 0), layers.get(capability, 99))


def sourced(export):
    """The records that have at least one assessment with a source."""
    return {a.get("subject") for a in export.get("assessments") or [] if a.get("source")}


def technologies_ready(export):
    """Technology readiness: approved fabricated technologies with supported field evidence (E3 or
    more), not safety-critical, under an approved capability that serves a need."""
    caps = {c["code"]: c for c in export["capabilities"]}
    layers = need_layers(export)
    return [t for t in export["implementations"]
            if t.get("kind") == "technology" and t.get("status") == "approved" and t.get("pathway") == "fabricate"
            and not t.get("safety_critical") and level(t) >= 3
            and caps.get(t.get("capability") or "", {}).get("status") == "approved" and t.get("capability") in layers]


def ready_technologies(export, taken, skip=(), reusable=()):
    """The technologies an original pack can be started for (maintainer 2026-12-27: AC originates
    designs from approved technologies and the literature where no open design is ready), best
    first: a ready technology (technologies_ready) with a sourced assessment and no 'No source
    attached' in its description, not realised by a pack, not named in skip, and none of its own
    designs ready to start. ``reusable`` are designs recorded for an original start that was not
    queued: they realise nothing yet."""
    impls = {i["code"]: i for i in export["implementations"]}
    realised = {impls[d].get("technology") for d in taken if d in impls}
    realised |= {i.get("technology") for i in impls.values() if i["code"].startswith("ac-bp-")
                 and i.get("status") != "rejected" and i["code"] not in reusable}
    designed = {t["code"] for _, t in ready_designs(export, taken, skip)}
    has_source = sourced(export)
    layers, helps = need_layers(export), contribution(export)
    out = [t for t in technologies_ready(export)
           if t["code"] not in realised and t["code"] not in skip and t["code"] not in designed
           and t["code"] in has_source and "no source attached" not in (t.get("description") or "").lower()]
    return sorted(out, key=lambda t: (*rank(t["capability"], layers, helps), -level(t), t["code"]))


def new_work(export, taken, skip=(), reusable=()):
    """What a free place starts, best first, as (kind, design, technology): a ready design
    ('design'), or a technology for an original pack ('original', design None). Ordered by rank;
    within a capability, a ready open design before an original."""
    layers, helps = need_layers(export), contribution(export)
    work = [(rank(d.get("primary_capability") or d.get("capability") or t["capability"], layers, helps), 0, -level(d),
             d["code"], ("design", d, t)) for d, t in ready_designs(export, taken, skip)]
    work += [(rank(t["capability"], layers, helps), 1, -level(t), t["code"], ("original", None, t))
             for t in ready_technologies(export, taken, skip, reusable)]
    return [w[-1] for w in sorted(work, key=lambda w: w[:4])]


def ready_designs(export, taken, skip=()):
    """The designs a pack can be started for, best first, as (design, technology): an approved
    design that is fabricated, under an open or share-alike licence, of an approved technology
    with supported field evidence (E3 or more) under an approved capability that serves a need;
    neither design nor technology safety-critical (those are the maintainer's to start); the
    technology not realised by a pack yet. ``taken`` are the designs that have a pack. Ordered by
    rank (the productive system its capability belongs to, then how many capabilities depend on
    it, then the most basic need it serves), then the design's own supported evidence, then its
    code."""
    impls = {i["code"]: i for i in export["implementations"]}
    caps = {c["code"]: c for c in export["capabilities"]}
    layers, helps = need_layers(export), contribution(export)
    realised = {impls[d].get("technology") for d in taken if d in impls}
    realised |= {i.get("technology") for i in impls.values()
                 if i["code"].startswith("ac-bp-") and i.get("status") != "rejected"}
    out = []
    for d in impls.values():
        t = impls.get(d.get("technology") or "")
        cap = caps.get(d.get("primary_capability") or d.get("capability") or "")
        if (d.get("kind") != "design" or d.get("status") != "approved" or d.get("pathway") != "fabricate"
                or d.get("licence_class") not in OPEN_LICENCES or d.get("safety_critical")
                or d["code"] in taken or d["code"] in skip or not (d.get("name") or "").strip()
                or not t or t.get("kind") != "technology" or t.get("status") != "approved"
                or t.get("safety_critical") or level(t) < 3 or t["code"] in realised
                or not cap or cap.get("status") != "approved" or cap["code"] not in layers):
            continue
        out.append((*rank(cap["code"], layers, helps), -level(d), d["code"], d, t))
    return [(d, t) for *_, d, t in sorted(out, key=lambda x: x[:5])]


def system_of(capability):
    """The place in SYSTEMS of the productive system a capability belongs to."""
    return next((n for n, (_, prefixes) in enumerate(SYSTEMS) if capability.startswith(prefixes)), len(SYSTEMS))


def new_pack_id(name, taken):
    """A pack id of two letters (what the publish stage and the pack checks expect), from the
    design's name, that no pack has."""
    words = re.findall(r"[A-Z]+", name.upper())
    words = [w for w in words if len(w) > 1] or words or ["X"]
    tries = [a[0] + b[0] for n, a in enumerate(words) for b in words[n + 1:]]
    tries += [w[0] + c for w in words for c in w[1:]]
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    tries += [a + b for a in letters for b in letters]
    return next("AC-BP-" + t for t in tries if "AC-BP-" + t not in taken)


def newest_revision(pack):
    """(revision, manifest) of a pack's newest revision in packs/, or (None, None)."""
    folder = os.path.join(WT, "packs", pack)
    for revision in sorted(os.listdir(folder), reverse=True) if os.path.isdir(folder) else []:
        try:
            with open(os.path.join(folder, revision, "manifest.json"), encoding="utf-8") as f:
                return revision, json.load(f)
        except (OSError, ValueError):
            continue
    return None, None


def newer_revision(key):
    """The later revision of a pack that has every stage written, or None: it replaces the one named."""
    pack, revision = key.split("/")
    folder = os.path.join(WT, "packs", pack)
    for later in sorted(os.listdir(folder), reverse=True) if os.path.isdir(folder) else []:
        if re.fullmatch(r"[A-Z]", later) and later > revision:
            try:
                with open(os.path.join(folder, later, "manifest.json"), encoding="utf-8") as f:
                    if not (json.load(f).get("status") or {}).get("stages_pending"):
                        return later
            except (OSError, ValueError):
                continue
    return None


def backlog_state(revisions, resting):
    """Where each pack of BACKLOG stands, in its order, as (pack, what, where, review). 'what' is
    'in development' (a revision of it in this pipeline is not resting), 'rests' (every revision
    of it here is held or finished), 'released', 'approved' (the newest review of its newest
    revision recommends approve: release is the maintainer's), 'revise' (that review asks for
    changes: the pack gets its next revision), 'unreviewed' or 'absent'."""
    out = []
    for pack in BACKLOG:
        here = sorted(k for k in revisions if k.split("/")[0] == pack)
        if here:
            busy = [k for k in here if k not in resting]
            out.append((pack, "in development" if busy else "rests", ", ".join(busy or here), None))
            continue
        revision, manifest = newest_revision(pack)
        if revision is None:
            out.append((pack, "absent", "", None))
            continue
        where = f"{pack}/{revision}"
        if (manifest.get("status") or {}).get("release") not in (None, "draft"):
            out.append((pack, "released", where, None))
            continue
        rows = [r for r in get(f"/packs/reviews?pack_id={pack}&revision={revision}&limit=50") or []
                if isinstance(r, dict)]
        review = max(rows, key=lambda r: r.get("id") or 0) if rows else None
        what = "unreviewed" if review is None else "approved" if review.get("recommendation") == "approve" else "revise"
        out.append((pack, what, where, review))
    return out


def revision_focus(revision, review, carried=()):
    out = [f"a new revision of an existing pack: 'template' holds revision {revision}'s files of each stage; keep "
           "what its review did not question, settle that review's findings in this revision, and carry those that "
           "fall to a later stage in 'gaps'",
           f"pack review {review.get('id')} of revision {revision} ({str(review.get('created_at') or '')[:10]}) was "
           "made before the current checks: confirm each finding against the template's files before acting on it; "
           "one that quotes a value the files do not hold is not a finding, so say so in 'gaps'"]
    if carried:
        out.append((f"only the stages this review names are redrafted; {', '.join(carried)} "
                    f"{'are' if len(carried) > 1 else 'is'} carried unchanged from revision {revision}: keep this "
                    "stage's files consistent with them, and say in 'gaps' what a carried file must change")[:400])
    return out + [HOUSE]


def carry_stages(key, source, carried, dry):
    """Copy the carried stages' files from revision ``source`` into the new revision and commit
    them (before its first job is queued, so each stage reads them as accepted earlier files).
    The problem, if they could not be carried."""
    pack, revision = key.split("/")
    out = run("python3", "-I", os.path.join(WT, "orchestrator/ops/packs/export_draft.py"), "--carry", "--packs",
              os.path.join(WT, "packs"), "--pack", pack, "--revision", revision, "--design", "-",
              "--carried-from", source, "--carried-stages", *carried, check=False)
    if out.returncode != 0:
        return f"the {', '.join(carried)} stages could not be carried: {one_line((out.stdout + out.stderr)[-300:], 300)}"
    if not dry:
        commit(key, f"stages carried from revision {source}",
               f"The {', '.join(carried)} stages are carried unchanged from revision {source}: its review asks to "
               "change only the other stages (draft_autoexport.py; maintainer 2026-12-28).")
    return None


def start_revision(pack, revision, review, export, started, dry):
    """Queue the next revision of a backlog pack, drafted from its newest revision with that
    revision's review as findings: only the stages the review names (with those that follow from
    them) are drafted, and the rest are carried unchanged. The problem, if it could not be queued."""
    code = "ac-bp-" + pack.split("-")[-1].lower()
    d = next((i for i in export["implementations"] if i["code"] == code), None)
    if d is None:
        return f"the graph has no design {code}"
    following = chr(ord(revision) + 1)
    findings = [finding_line(f) for f in review.get("findings") or []]
    findings += ["UNCHECKED by that review: " + one_line(u, 400) for u in (review.get("unchecked") or [])[:12]]
    stages = targeted(review.get("findings") or [], os.path.join(WT, "packs", pack, revision))
    carried = [s for s in STAGES if s not in stages]
    if carried and not dry:
        problem = carry_stages(f"{pack}/{following}", revision, carried, dry)
        if problem:
            return problem
    risk = {(d.get("risk") or {}).get("class")}
    plan = {"draft": stages[0], "redraft": None, "findings": findings[:MAX_FINDINGS], "attempt": 1,
            "focus": revision_focus(revision, review, carried), "template": f"{pack}/{revision}",
            "last": {"title": " ".join((d.get("name") or pack).split())[:200], "design": code,
                     "project": d.get("project_id"),
                     "hazard": "high" if d.get("safety_critical") or "high" in risk else
                               "low" if risk == {"low"} else "moderate"}}
    problem = queue_draft(f"{pack}/{following}", plan, dry)
    if not (dry or problem):
        started[code] = {"pack": pack, "revision": following, "template": plan["template"],
                         "technology": d.get("technology"), "focus": plan["focus"], "findings": plan["findings"],
                         "carried": carried, "stages": len(STAGES)}
    return problem


def pack_designs(revisions, started):
    """(the designs that have a pack, the pack ids in use): from what this run started, the draft
    jobs, and the manifests in packs/."""
    taken, ids = set(started), {k.split("/")[0] for k in revisions} | {s.get("pack") for s in started.values()}
    for jobs in revisions.values():
        taken |= {j["design"] for j in jobs if j["design"]}
    packs = os.path.join(WT, "packs")
    for pack in sorted(os.listdir(packs)) if os.path.isdir(packs) else []:
        if not pack.startswith("AC-BP-"):
            continue
        ids.add(pack)
        for revision in sorted(os.listdir(os.path.join(packs, pack))):
            try:
                with open(os.path.join(packs, pack, revision, "manifest.json"), encoding="utf-8") as f:
                    taken.add((json.load(f).get("graph") or {}).get("design"))
            except (OSError, ValueError):
                continue
    return taken - {None}, ids - {None}


def skipped(refused):
    """Designs and technologies never started: those that could not be queued MAX_FAILED times, and
    those in the file 'skip' beside the state file (one code a line)."""
    skip = {code for code, n in refused.items() if n >= MAX_FAILED}
    path = os.path.join(os.path.dirname(STATE), "skip")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            skip |= {line.split("#")[0].strip() for line in f} - {""}
    return skip


def start_packs(revisions, resting, state, dry, backlog=()):
    """Start the next pack while fewer than MAX_PACKS are in development (maintainer 2026-12-26),
    one a run. The next revision of a backlog pack whose review asks for changes comes first, while
    backlog revisions hold fewer than MAX_PACKS - NEW_PLACES places; the place kept is for new work
    (maintainer 2026-12-27). New work is the best of new_work: a pack for a ready open design, or an
    original pack for a ready technology. A revision is in development until every stage is
    drafted, or it is held or blocked. A design or technology named in the file 'skip' beside the
    state file (one code a line) is never started."""
    folder = os.path.dirname(STATE)
    active = sorted(k for k in revisions if k not in resting)
    print(f"packs in development: {len(active)} of {MAX_PACKS}" + (f" ({', '.join(active)})" if active else ""))
    if len(active) >= MAX_PACKS or os.path.exists(os.path.join(folder, "hold")):
        return
    started = state.setdefault("_started", {})
    refused = state.setdefault("_start_failed", {})  # a design whose first job could not be queued, and how often
    export = get("/graph/export?candidates=true")
    busy = sum(1 for k in active if k.split("/")[0] in BACKLOG)
    for pack, what, where, review in backlog:
        code = "ac-bp-" + pack.split("-")[-1].lower()
        if what != "revise" or refused.get(code, 0) >= MAX_FAILED:
            continue
        if code in started:
            if not any(k.split("/")[0] == pack for k in revisions):
                busy += 1  # started: its job is not in the list yet
            continue
        if busy >= MAX_PACKS - NEW_PLACES:
            print(f"{pack} waits for its next revision: backlog revisions hold {busy} places, and "
                  f"{NEW_PLACES} is kept for new work")
            break
        problem = start_revision(pack, where.split("/")[1], review, export, started, dry)
        if dry:
            return
        if problem:
            refused[code] = refused.get(code, 0) + 1
            save(state)
            print(f"{where}: its next revision was not started ({refused[code]}): {problem}")
            continue
        save(state)
        print(f"started {pack}/{started[code]['revision']}: the next revision of {where}, on pack review "
              f"{review.get('id')} ({review.get('recommendation')})")
        return
    taken, ids = pack_designs(revisions, started)
    skip = skipped(refused)
    reusable = set((state.get("_originals") or {}).values()) - set(started)
    work = new_work(export, taken, skip, reusable)
    print("ready to start:", [(d["code"] if kind == "design" else t["code"] + " (original)")
                              for kind, d, t in work[:8]] or "nothing")
    for kind, d, t in work:
        if kind == "original":
            pack, code, problem = start_original(t, export, ids, state, dry)
            if dry:
                return
            if problem:
                refused[t["code"]] = refused.get(t["code"], 0) + 1
                save(state)
                print(f"{t['code']}: original pack not started ({refused[t['code']]}): {problem}")
                continue
            started[code] = {"pack": pack, "licence": OWN_LICENCE, "technology": t["code"], "original": True,
                             "focus": original_focus()}
            save(state)
            print(f"started {pack}: an original pack ({code}) for technology {t['code']}")
            return
        pack = new_pack_id(d["name"], ids)
        risk = {(r.get("risk") or {}).get("class") for r in (d, t)}
        plan = {"draft": "basis", "redraft": None, "findings": [], "attempt": 1,
                "focus": start_focus(d.get("licence_class")),
                "last": {"title": " ".join(d["name"].split())[:200], "design": d["code"], "project": d.get("project_id"),
                         "hazard": "high" if "high" in risk else "low" if risk == {"low"} else "moderate"}}
        problem = queue_draft(f"{pack}/A", plan, dry)
        if dry:
            return
        if problem:  # tried again by a later run, MAX_FAILED times in all; meanwhile the next design is tried
            refused[d["code"]] = refused.get(d["code"], 0) + 1
            save(state)
            print(f"{d['code']}: not started ({refused[d['code']]}): {problem}")
            continue
        started[d["code"]] = {"pack": pack, "licence": d.get("licence_class"), "technology": t["code"]}
        save(state)
        print(f"started {pack}: a pack for {d['code']} ({d['name']}), technology {t['code']}")
        return


# ---- what the console reads ---------------------------------------------------------------------

def last_publish():
    """How the last publish stage ended, from its log; None when the log cannot be read. (This
    run's own publish follows it, so this is the one before.)"""
    try:
        with open(PUBLISH_LOG, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 12_000))
            tail = f.read().decode(errors="replace")
    except OSError:
        return None
    starts = [m for m in re.finditer(r"^== (\d{4}-\d\d-\d\dT[\d:]+Z)$", tail, re.M)]
    if not starts:
        return None
    lines = [line for line in tail[starts[-1].end():].splitlines() if line.strip()]
    ok = any(line.startswith(("DONE ", "nothing new:")) for line in lines)
    words = ("production stays", "aborting", "STOPPED", "the publish failed", "refused")
    said = next((line for line in lines if any(w in line for w in words)), lines[-1] if lines else "it did not finish")
    return {"at": starts[-1].group(1), "ok": ok, "text": "published" if ok else one_line(said, 200)}


def write_status(revisions, resting, backlog=(), pipeline=None):
    """Where each pack stands, how the last publish ended and what is ready to start, for Apollo's
    console and its push alerts (status.json beside the state file): a pack that is held, one
    whose every stage is drafted, a backlog pack reviewed approve, and a site that was not
    published wait for the maintainer; a blocked pack says why and takes no place."""
    packs = {}
    for _pack, what, where, review in backlog:
        if what == "approved":
            packs[where] = {"state": "finished", "status": f"reviewed by AC's worker (pack review {review.get('id')}: "
                                                           "approve). Release is the maintainer's decision."}
    for key in sorted(revisions):
        line = next((x for x in read_review(key).split("\n") if x.startswith("**Status:")), "")
        m = re.match(r"\*\*Status: (.*?)\*\*", line)
        text = one_line(m.group(1), 300) if m else ""
        try:
            with open(os.path.join(folder_of(key), "manifest.json"), encoding="utf-8") as f:
                release = (json.load(f).get("status") or {}).get("release")
        except (OSError, ValueError):
            release = None
        if release is None:  # nothing exported yet
            text = "its first job ended with nothing" if key in resting else "its first stage is being drafted"
        if release not in (None, "draft"):
            where = "released"
        elif text.startswith("every stage is drafted"):
            where = "finished"
        elif text.startswith("blocked"):
            where = "blocked"
        elif key in resting or text.startswith("held for the maintainer"):
            where = "held"
        else:
            where = "in development"
        packs[key] = {"state": where, "status": text}
    path = os.path.join(os.path.dirname(STATE), "status.json")
    with open(path + ".new", "w", encoding="utf-8") as f:
        doc = {"at": int(time.time()), "packs": packs, "publish": last_publish()}
        if pipeline is not None:
            doc["pipeline"] = pipeline
        json.dump(doc, f, indent=1)
    os.replace(path + ".new", path)


def hand_off(revisions, reviews, state, dry):
    """Record returned reviews and give each revision what it needs next. Returns the revisions
    that are not in development: every stage drafted, or held."""
    held = os.path.exists(os.path.join(os.path.dirname(STATE), "hold"))
    if held:
        print("hand-off: held by the 'hold' file; returned reviews are still recorded")
    acted, resting = [], set()
    for key, jobs in sorted(revisions.items()):
        later = newer_revision(key)
        if later and not any(j["status"] in ("queued", "running") for j in jobs):
            resting.add(key)
            print(f"{key}: revision {later} replaces it; nothing more is drafted")
            continue
        returned = returned_of(jobs)
        if not returned:
            # Nothing has returned yet: a first job in hand, or one that ended with nothing.
            plan = (None if held else next_job(key, jobs, state, reviews)) or {}
            if "draft" in plan:
                problem = queue_draft(key, plan, dry)
                print(f"{key}: its first job is queued again" if not problem else f"{key}: {problem}")
            elif "hold" in plan:
                resting.add(key)
                print(f"{key}: {plan['hold']}")
            continue
        if export_cmd(key, returned) is None:
            continue
        if state.get(key) != [j["id"] for j in returned]:
            bad = (state.get("_export_failed") or {}).get(key) or {}
            print(f"{key}: its newest draft is not exported ({bad.get('detail') or 'no export yet'}); nothing is "
                  "recorded or handed on from stale files")
            exported = [j for j in returned if j["id"] in (state.get(key) or [])]
            if bad.get("runs", 0) >= STALE_RUNS and not bad.get("said") and exported and not dry:
                # Two hours of failed exports: the pack's status says so, on the files that are exported.
                bad["said"] = edit_review(key, exported, with_status(read_review(key), (
                    f"held for the maintainer: draft job {returned[-1]['id']} has returned and cannot be "
                    f"exported: {bad['detail']}.")), "review record: status", state, checks=False)
                save(state)
            if bad.get("said"):
                resting.add(key)
            continue
        before = text = read_review(key)
        new = record_reviews(key, reviews, state)
        for draft, entry in new:
            entry["late"] = late_findings(state, key, draft, entry, returned)
            text = with_section(text, section_of(draft, entry, key))
        if new and not dry:
            write_review(key, text)  # on disk before the plan reads the reviews it carries
        plan = (None if held else next_job(key, jobs, state, reviews)) or {}
        if "wait" in plan:
            print(f"{key}: {plan['wait']}")
        status = plan.get("status") or plan.get("hold") or plan.get("done")
        if "review" in plan:
            carried = carried_of(state, key, plan["review"]["design"])
            drafts = drafts_of(returned)
            whole = all(s in carried or drafts[s] for s in STAGES)
            status = (f"the {plan['review']['stage']} stage (draft job {plan['review']['id']}) is drafted; its "
                      f"review by {reviewed_by(review_worker(whole))} is queued.")
        if "draft" in plan:
            # Queued before the status is written, so the status never says a job is being drafted
            # when none is; a job that cannot be queued is tried again by every run.
            problem = queue_draft(key, plan, dry)
            if problem:
                status = "held for the maintainer: " + problem + "."
                resting.add(key)
            else:
                acted.append(f"{key} {plan['draft']}")
                if plan.get("refresh") and plan.get("job") and not dry:
                    state.setdefault("_refreshed", {}).setdefault(key, []).append(plan["job"])
                    save(state)
        if "hold" in plan or "done" in plan:
            resting.add(key)
            print(f"{key}: {status}")
        if status:
            text = with_status(text, status)
        if dry:
            if new or status:
                print(f"{key}: (dry run) would record {len(new)} review(s)" + (f"; status: {status}" if status else ""))
        elif text != before:
            if not edit_review(key, returned, text, "review record: " + (
                    f"pack review {', '.join(str(e['review']) for _, e in new)} recorded" if new else "status"), state):
                for _, entry in new:
                    entry.pop("review", None)  # not in the record yet: the next run writes it
                continue  # and no review is asked on a record that could not be written
            save(state)
        if "review" in plan:
            problem = ask_review(key, plan["review"], returned, state, dry)
            if problem:
                print(f"{key}: {problem}")
            else:
                acted.append(f"{key} review of {plan['review']['stage']}")
    print("handed on:", acted or "nothing")
    return resting


def main():
    dry = "--dry-run" in sys.argv
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    jobs, reviews = draft_jobs(state)
    revisions = {}
    for j in jobs:
        revisions.setdefault(f"{j['pack']}/{j['revision']}", []).append(j)
    if not dry:
        save(state)
    export(revisions, state, dry)
    export_articles(state, dry)
    resting = hand_off(revisions, reviews, state, dry)
    backlog = backlog_state(revisions, resting)
    print("section 18 packs:", "; ".join(f"{p[6:]} {w}" for p, w, _, _ in backlog))
    start_packs(revisions, resting, state, dry, backlog)
    try:
        pipeline = pipeline_status(get("/graph/export?candidates=true"), revisions, resting, state)
        print("pipeline:", json.dumps(pipeline))
    except Exception as e:  # the report never stops the run
        pipeline = {"error": one_line(str(e), 300)}
    if not dry:
        write_status(revisions, resting, backlog, pipeline)
    return 0


if __name__ == "__main__":
    sys.exit(main())
