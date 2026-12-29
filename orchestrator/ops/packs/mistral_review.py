"""Stage reviews by Mistral in the daily review window (maintainer decision 2026-12-27).

Configuration A of the autonomy instruction (4.4): Qwen drafts, Mistral reviews. The draft run queues
each stage review for the worker 'mistral-review'. The Spark serves Mistral from 02:00 Perth time
until the reviews are done, 08:00 at the latest (/srv/models/switch/review-window.sh); otherwise Qwen.

Run every 5 minutes (ac-mistral-review.timer, as orchestrator):

- While Mistral answers, each review queued for 'mistral-review' is claimed by id and reviewed in one
  request, as the blind review cases were (the reviewer brief, the request the draft run made, the
  pack's files without its review record): reasoning effort low, at most 65,000 tokens, up to 6 at
  once. The answer becomes the pack-review result, with Mistral named as the reviewer. No answer, or
  one that does not parse, fails the attempt, and the API hands the job to AC's worker (Hermes on
  Qwen), which reviews it as before.
- While Mistral does not answer, a review queued for more than 30 hours is handed to AC's worker the
  same way, so a missed window holds a pack back by a day at most.

- Once no pack review is waiting, Mistral checks published articles (maintainer 2026-12-29: Qwen writes
  and reviews its own work, Mistral checks once a day): each text once, against the material AC holds,
  safety-critical technologies first, ARTICLES_A_DAY at most. Findings that ask for a change go to AC,
  which queues their correction for its worker. What was found is kept in STATE_DIR/articles.json.

    python3 -I mistral_review.py [--dry-run]
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = os.environ.get("AC_API_URL", "http://127.0.0.1:8100")
MISTRAL = os.environ.get("AC_MISTRAL_URL", "http://10.50.0.2:30001")
STATE_DIR = os.environ.get("AC_MISTRAL_STATE", os.path.expanduser("~/.local/state/ac-mistral-review"))
MODEL = "mistral5-nano"
WORKER = "mistral-review"
EFFORT = "low"
MAX_TOKENS = 65_000
PARALLEL = 6
REQUEST_SECONDS = 75 * 60
HEARTBEAT_SECONDS = 240
HAND_BACK_HOURS = 30
POLL_SECONDS = 60
#: The window lasts 6 hours at most; no review starts in its last 75 minutes.
LAST_START = 6 * 3600 - REQUEST_SECONDS
REVIEWER = ("Mistral 5 Nano (mistral5-nano, reasoning effort low; one request with the pack's files, no web "
            "access): a different model from the drafting run, in the daily review window")
BRIEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mistral_reviewer.md")
#: The published articles and their review.
ARTICLES = os.environ.get("AC_ARTICLES_DIR", os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "articles")))
ARTICLES_A_DAY = 30
ARTICLE_TOKENS = 32_000
ARTICLE_TRIES = 2  # windows in which one text may fail to get an answer
ARTICLE_BRIEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mistral_article_reviewer.md")
ARTICLE_REVIEWER = "Mistral 5 Nano (mistral5-nano, reasoning effort low), in the daily review window"
ARTICLE_LOCK = threading.Lock()
LEFT_OUT = ("engineering/review.md",)  # nobody's review is shown to the reviewer
SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "revise", "escalate", "reject"]},
        "findings": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "severity": {"type": "string", "enum": ["minor", "major", "critical"]},
                "location": {"type": "string"},
                "defect": {"type": "string"},
                "correction": {"type": "string"},
                "evidence": {"type": "string"},
                "calculation": {"type": "object", "properties": {
                    "expression": {"type": "string"}, "result": {"type": "number"}},
                    "required": ["expression", "result"]}},
            "required": ["severity", "location", "defect", "correction", "evidence", "calculation"]}}},
    "required": ["verdict", "findings"],
}
SHAPE = ('{"verdict": "pass|revise|escalate|reject", "findings": [{"severity": "minor|major|critical", '
         '"location": "file that must change", "defect": "...", "correction": "...", "evidence": "...", '
         '"calculation": {"expression": "numbers only, e.g. 1.35*400*0.6/2, or empty", "result": 0}}]}')
SEVERITY = {"critical": "blocker", "major": "major", "minor": "minor"}
RECOMMENDATION = {"pass": "approve", "revise": "revise", "escalate": "revise", "reject": "reject"}
AREAS = (("engineering/calculations", "calculations"), ("design-basis", "design-basis"),
         ("design/parameters", "design-basis"), ("design/", "drawings"), ("drawings/", "drawings"),
         ("materials/", "materials"), ("costs", "economics"), ("economics/", "economics"),
         ("construction/", "instructions"), ("risk-assessment", "safety"), ("safety", "safety"),
         ("commissioning/", "commissioning"), ("operation/", "operation"), ("sources/", "sources"))
UNCHECKED = ["sources, standards clauses and prices: this review had no web access",
             "calculations: re-done by hand from the files, not run"]
STAGE = re.compile(r"The (\w+) stage has just been drafted")


def call(method, url, body=None, timeout=30):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"null")


def api(method, path, body=None):
    return call(method, API + path, body)


def mistral_serves():
    try:
        models = call("GET", MISTRAL + "/v1/models", timeout=10)
    except (OSError, ValueError):
        return False
    return MODEL in [m.get("id") for m in (models or {}).get("data") or []]


def waiting():
    return sorted((j for j in api("GET", "/jobs?brief=true") if j["job_type"] == "pack-review"
                   and j["status"] == "queued" and j["worker"] == WORKER), key=lambda j: j["id"])


def claim(job_id):
    return (api("POST", "/jobs/claim", {"worker": WORKER, "job_types": ["pack-review"], "job_id": job_id})
            or {}).get("job")


def fail(job_id, error):
    api("POST", f"/jobs/{job_id}/fail", {"worker": WORKER, "error": error[:500]})


def hours_queued(job, now):
    created = datetime.datetime.fromisoformat(str(job["created_at"]))
    return (now - created.timestamp()) / 3600


def focus_of(inp):
    if inp.get("focus"):
        return [str(f) for f in inp["focus"]]
    parts = (inp.get("instructions") or "").split(" Pay particular attention to: ")[1:]
    return [p.split(". Never invent sources")[0].rstrip(". ") for p in parts]


def request_text(inp):
    focus = focus_of(inp)
    stage = next((m.group(1) for m in map(STAGE.search, focus) if m), None)
    lines = [f"Review request: pack {inp.get('pack_id')} revision {inp.get('revision')}, "
             + (f"stage {stage}." if stage else "whole pack."), "", "Focus:"]
    lines += [f"- {f}" for f in focus]
    lines += ["", f"Answer with one JSON object: {SHAPE}", "", "Files:"]
    for path, text in (inp.get("files") or {}).items():
        if path not in LEFT_OUT:
            lines += ["", f"===== {path} =====", str(text).rstrip()]
    if (inp.get("check_report") or "").strip():
        lines += ["", "===== deterministic check report =====", inp["check_report"].rstrip()]
    return "\n".join(lines)


def parse(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        pass
    m = re.search(r"\{.*\}", text or "", re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except ValueError:
            pass
    return None


def valid(obj):
    if not isinstance(obj, dict) or obj.get("verdict") not in RECOMMENDATION:
        return False
    if not isinstance(obj.get("findings"), list):
        return False
    keys = {"severity", "location", "defect", "correction", "evidence"}
    return all(isinstance(f, dict) and keys <= set(f) and f["severity"] in SEVERITY
               and all(isinstance(f[k], str) for k in keys) for f in obj["findings"])


def clip(text, n):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[:n - 1] + "…"


def file_of(location, paths):
    hits = [p for p in paths if p in (location or "")]
    return max(hits, key=len) if hits else ""


def area_of(path):
    return next((area for prefix, area in AREAS if prefix in path), "other")


def to_result(obj, inp):
    """The pack-review result (packs.PackReviewResult) for one Mistral answer."""
    paths = list(inp.get("files") or {})
    findings = []
    for f in obj["findings"][:60]:
        path = file_of(f["location"], paths)
        issue = f["defect"].strip() or "(no text)"
        if f["evidence"].strip():
            issue += " Evidence: " + f["evidence"].strip()
        findings.append({"area": area_of(path or f["location"]), "severity": SEVERITY[f["severity"]],
                         "file": path[:200], "location": clip(f["location"], 300), "issue": clip(issue, 1500),
                         "suggestion": clip(f["correction"], 1500), "source_url": None,
                         "calculation": f["calculation"] if isinstance(f.get("calculation"), dict) else None})
    count = {s: sum(1 for f in obj["findings"][:60] if f["severity"] == s) for s in SEVERITY}
    verdict = obj["verdict"]
    summary = (f"Stage review by Mistral 5 Nano: verdict {verdict}, {len(findings)} findings "
               f"({count['critical']} critical, {count['major']} major, {count['minor']} minor).")
    if verdict == "escalate":
        summary += " The reviewer could not decide; the maintainer should look at it."
    worst = [f for f in obj["findings"] if f["severity"] in ("critical", "major")][:3]
    if worst:
        summary += " Must change: " + " ".join(clip(f["defect"], 400) for f in worst)
    return {"summary": clip(summary, 2000), "reviewer": REVIEWER, "findings": [], "evidence": [],
            "review": {"recommendation": RECOMMENDATION[verdict], "summary": clip(summary, 2900),
                       "findings": findings, "checked": [], "unchecked": UNCHECKED}}


def review_one(job_id, brief, log):
    job = claim(job_id)
    if job is None:
        log(f"{job_id}: not claimable")
        return "skipped"
    stop = threading.Event()

    def beat():
        while not stop.wait(HEARTBEAT_SECONDS):
            try:
                api("POST", f"/jobs/{job_id}/heartbeat", {"worker": WORKER})
            except (OSError, ValueError) as exc:
                log(f"{job_id}: heartbeat failed: {exc}")

    threading.Thread(target=beat, daemon=True).start()
    try:
        obj, reason, took = ask(brief, request_text(job["input"] or {}), MAX_TOKENS)
        if obj is None:
            fail(job_id, f"mistral-review: {reason}, {took}; handed to AC's worker")
            log(f"{job_id}: {reason} ({took}); handed to AC's worker")
            return "handed_back"
        try:
            api("POST", f"/jobs/{job_id}/complete", {"worker": WORKER, "output": to_result(obj, job["input"] or {})})
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            fail(job_id, f"mistral-review: result refused by AC: HTTP {e.code} {detail}; handed to AC's worker")
            log(f"{job_id}: result refused (HTTP {e.code} {detail}); handed to AC's worker")
            return "handed_back"
        log(f"{job_id}: {obj['verdict']}, {len(obj['findings'])} findings ({took})")
        return "completed"
    finally:
        stop.set()


def ask(system, user, tokens):
    """One request to Mistral: (answer or None, why not, what it took)."""
    t0 = time.time()
    body = {"model": MODEL, "max_tokens": tokens, "reasoning_effort": EFFORT,
            "temperature": 1.0, "top_p": 1.0, "min_p": 0.005,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "review", "schema": SCHEMA, "strict": True}}}
    try:
        resp, err = call("POST", MISTRAL + "/v1/chat/completions", body, timeout=REQUEST_SECONDS), None
    except urllib.error.HTTPError as e:
        resp, err = {}, f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}"
    except (OSError, ValueError) as e:
        resp, err = {}, clip(e, 300)
    choice = ((resp or {}).get("choices") or [{}])[0]
    usage = (resp or {}).get("usage") or {}
    obj = parse((choice.get("message") or {}).get("content") or "")
    took = f"{time.time() - t0:.0f} s, {usage.get('prompt_tokens')}+{usage.get('completion_tokens')} tokens"
    if err or not valid(obj):
        return None, err or f"no usable answer (finish {choice.get('finish_reason')})", took
    return obj, None, took


# ---- published articles ------------------------------------------------------------------


def article_record(change=None):
    """What the reviews of articles found, by technology code; ``change`` edits it."""
    path = os.path.join(STATE_DIR, "articles.json")
    with ARTICLE_LOCK:
        try:
            with open(path, encoding="utf-8") as f:
                rec = json.load(f)
        except FileNotFoundError:
            rec = {}
        if change:
            change(rec)
            with open(path + ".new", "w", encoding="utf-8") as f:
                json.dump(rec, f, indent=1, ensure_ascii=False)
            os.replace(path + ".new", path)
        return rec


def read_article(code):
    with open(os.path.join(ARTICLES, code + ".md"), encoding="utf-8", newline="") as f:
        text = f.read()
    return text, hashlib.sha256(text.encode("utf-8")).hexdigest()


def articles_waiting():
    """The codes of the articles whose present text has no review, safety-critical ones first."""
    if not os.path.isdir(ARTICLES):
        return []
    rec, out = article_record(), []
    for name in sorted(os.listdir(ARTICLES)):
        if not name.endswith(".md") or name == "README.md":
            continue
        code = name[:-3]
        r = rec.get(code) or {}
        if r.get("sha256") == read_article(code)[1] and (r.get("verdict") or r.get("tries", 0) >= ARTICLE_TRIES):
            continue
        out.append(code)
    if out:
        critical = {i["code"] for i in (api("GET", "/graph/export?candidates=true") or {}).get("implementations") or []
                    if i.get("safety_critical")}
        out.sort(key=lambda c: (c not in critical, c))
    return out


def article_request(code, text, material):
    return "\n".join([
        f"Review request: the published article on {code}.", "",
        f"Answer with one JSON object: {SHAPE}", "", "===== article =====", text.rstrip(), "",
        "===== material (JSON) =====", json.dumps(material, ensure_ascii=False)])


def review_article(code, brief, log):
    text, sha = read_article(code)
    obj, err, took = ask(brief, article_request(code, text, api("GET", f"/articles/{code}/material")), ARTICLE_TOKENS)
    at = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    if obj is None:
        def failed(rec):
            r = rec.get(code) or {}
            tries = r.get("tries", 0) + 1 if r.get("sha256") == sha else 1
            rec[code] = {"sha256": sha, "tries": tries, "error": clip(err, 300), "at": at}
        article_record(failed)
        log(f"article {code}: {err} ({took})")
        return "article_unanswered"
    findings = [{"severity": f["severity"], "location": clip(f["location"], 400), "defect": clip(f["defect"], 1500),
                 "correction": clip(f["correction"], 1500), "evidence": clip(f["evidence"], 1500)}
                for f in obj["findings"][:40] if len(f["defect"].strip()) >= 5]
    result = {"sha256": sha, "verdict": obj["verdict"], "findings": findings, "at": at, "reviewer": ARTICLE_REVIEWER}
    change = findings and obj["verdict"] != "escalate" and (
        obj["verdict"] != "pass" or any(f["severity"] != "minor" for f in findings))
    if change:
        got = api("POST", f"/articles/{code}/corrections",
                  {"reviewer": ARTICLE_REVIEWER, "article": text, "findings": findings})
        result["correction"] = (got.get("job") or {}).get("id")
        if got.get("reason"):
            result["note"] = got["reason"]
    article_record(lambda rec: rec.update({code: result}))
    log(f"article {code}: {obj['verdict']}, {len(findings)} findings ({took})"
        + (f"; correction {result.get('correction') or result.get('note')}" if change else ""))
    return "article_reviewed"


def load_state():
    try:
        with open(os.path.join(STATE_DIR, "state.json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_state(state):
    with open(os.path.join(STATE_DIR, "state.json"), "w") as f:
        json.dump(state, f)


def seen_serving(state, now):
    """Note that Mistral answers; returns since when it has (a gap over 15 minutes starts a new window)."""
    if now - state.get("seen", 0) > 900:
        state["since"] = now
    state["seen"] = now
    save_state(state)
    return state["since"]


def run(dry=False, log=print, brief=None, sleep=time.sleep, clock=time.time):
    state = load_state()
    jobs = waiting()
    serving = mistral_serves()
    since = seen_serving(state, clock()) if serving else None
    if not jobs and not serving:
        return {"waiting": 0}
    if not serving:
        late = [j for j in jobs if hours_queued(j, clock()) > HAND_BACK_HOURS]
        for j in late:
            log(f"{j['id']}: queued {hours_queued(j, clock()):.0f} h with no review window; "
                + ("would hand it to AC's worker" if dry else "handed to AC's worker"))
            if not dry and claim(j["id"]) is not None:
                fail(j["id"], f"mistral-review: no Mistral review window in {HAND_BACK_HOURS} hours; "
                              "handed to AC's worker")
        return {"waiting": len(jobs), "handed_back": len(late)}
    # The articles left of today's: a new window starts the count again.
    if (state.get("articles") or {}).get("since") != since:
        state["articles"] = {"since": since, "n": 0}
    try:
        texts = articles_waiting()[:max(0, ARTICLES_A_DAY - state["articles"]["n"])]
    except (OSError, ValueError) as exc:  # articles never hold up the pack reviews
        texts = []
        log(f"articles not listed: {exc}")
    if dry:
        for j in jobs:
            log(f"{j['id']}: would be reviewed by Mistral")
        for code in texts:
            log(f"article {code}: would be reviewed by Mistral")
        return {"waiting": len(jobs), "articles": len(texts)}
    if not jobs and not texts:
        return {"waiting": 0}
    if brief is None:
        with open(BRIEF) as f:
            brief = f.read()
    with open(ARTICLE_BRIEF) as f:
        article_brief = f.read()
    started, futures, begun = set(), [], 0
    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        while True:
            running = [f for f in futures if not f.done()]
            may_start = serving and clock() - since < LAST_START
            if may_start:
                for j in waiting():
                    if len(running) >= PARALLEL:
                        break
                    if j["id"] not in started:
                        started.add(j["id"])
                        fut = pool.submit(review_one, j["id"], brief, log)
                        futures.append(fut)
                        running.append(fut)
                while texts and len(running) < PARALLEL:
                    fut = pool.submit(review_article, texts.pop(0), article_brief, log)
                    futures.append(fut)
                    running.append(fut)
                    begun += 1
                    state["articles"]["n"] += 1
                    save_state(state)
            if not running:
                break
            sleep(POLL_SECONDS)
            serving = mistral_serves()
            if serving:
                since = seen_serving(state, clock())
    outcomes = [f.result() for f in futures if f.exception() is None]
    for f in futures:
        if f.exception() is not None:
            log(f"a review stopped: {f.exception()!r}")
    return {"waiting": len(jobs), "started": len(started),
            **{k: outcomes.count(k) for k in ("completed", "handed_back", "skipped")},
            **({"articles": begun, "reviewed": outcomes.count("article_reviewed")} if begun else {})}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, "lock"), "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # a run is still reviewing
        report = run(dry=a.dry_run, log=lambda m: print(m, flush=True))
        if report.get("waiting") or report.get("articles"):
            print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
