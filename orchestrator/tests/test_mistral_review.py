"""The daily Mistral review window's worker (ops/packs/mistral_review.py), against a fake AC API and
a fake Mistral: no database or network."""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ops" / "packs"))
import mistral_review as mr  # noqa: E402

NOW = 1_800_000_000.0
FILES = {"manifest.json": "{}", "design-basis.md": "# Basis\nfoot force 400 N",
         "design/parameters.json": "{\"a\": 1}", "engineering/review.md": "an earlier review"}
FOCUS = ["this is a draft in progress, reviewed stage by stage. The basis stage has just been drafted "
         "(draft job 2440): review its files (design-basis.md) and whether they agree",
         "check the geometry and the arithmetic yourself"]
ANSWER = {"verdict": "revise", "findings": [
    {"severity": "critical", "location": "design-basis.md, clamp check", "defect": "The clamp cannot close.",
     "correction": "Lengthen the link to 760 mm.", "evidence": "|TK| = 752.7 at both states"},
    {"severity": "minor", "location": "sources", "defect": "Key S3 unused.", "correction": "Drop it.",
     "evidence": ""}]}


def iso(t):
    import datetime
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).isoformat()


class FakeAC:
    def __init__(self, jobs):
        self.jobs = {j["id"]: j for j in jobs}
        self.calls = []
        self.correction = {"queued": True, "job": {"id": 900, "status": "queued"}}

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if path == "/jobs?brief=true":
            return [{k: v for k, v in j.items() if k != "input"} for j in self.jobs.values()]
        if path == "/jobs/claim":
            j = self.jobs.get(body["job_id"])
            if j is None or j["status"] != "queued" or j["worker"] not in (body["worker"], "unassigned"):
                return {"job": None}
            j.update(status="running", worker=body["worker"])
            return {"job": j}
        if path.startswith("/graph/export"):
            return {"implementations": [{"code": "t-saw", "safety_critical": True}, {"code": "t-ws"}]}
        if path.startswith("/articles/"):
            if path.endswith("/material"):
                return {"claims": [{"text": "It cuts.", "source": "s1"}]}
            return dict(self.correction)
        jid = int(path.split("/")[2])
        if path.endswith("/fail"):
            self.jobs[jid].update(status="queued", worker="unassigned", error=body["error"])
        elif path.endswith("/complete"):
            self.jobs[jid].update(status="completed", output=body["output"])
        return {}


def job(jid, hours=1.0, worker=mr.WORKER):
    return {"id": jid, "job_type": "pack-review", "status": "queued", "worker": worker,
            "created_at": iso(NOW - hours * 3600),
            "input": {"pack_id": "AC-BP-HS", "revision": "A", "files": dict(FILES), "focus": list(FOCUS),
                      "check_report": "A draft in progress. Stages drafted: basis."}}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(mr, "STATE_DIR", str(tmp_path))
    monkeypatch.setattr(mr, "HEARTBEAT_SECONDS", 3600)
    monkeypatch.setattr(mr, "ARTICLES", str(tmp_path / "articles"))
    answers = []

    def setup(jobs, serving=True, answer=ANSWER):
        ac = FakeAC(jobs)
        monkeypatch.setattr(mr, "api", ac)
        monkeypatch.setattr(mr, "mistral_serves", lambda: serving)

        def mistral(method, url, body=None, timeout=30):
            answers.append(body)
            content = answer if isinstance(answer, str) else json.dumps(answer)
            return {"choices": [{"message": {"content": content}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 20000, "completion_tokens": 30000}}
        monkeypatch.setattr(mr, "call", mistral)
        return ac
    setup.answers = answers
    return setup


def run(**kw):
    log = []
    report = mr.run(log=log.append, brief="brief", sleep=lambda s: None, clock=lambda: NOW, **kw)
    return report, log


def test_a_queued_review_is_reviewed_by_mistral_and_completed_as_a_pack_review(world):
    ac = world([job(1), job(2, worker="unassigned")])
    report, log = run()
    assert report["completed"] == 1 and report["started"] == 1
    assert ac.jobs[2]["status"] == "queued"  # AC's worker's job is left to it
    out = ac.jobs[1]["output"]
    assert out["reviewer"].startswith("Mistral 5 Nano")
    review = out["review"]
    assert review["recommendation"] == "revise"
    first = review["findings"][0]
    assert first["severity"] == "blocker" and first["file"] == "design-basis.md"
    assert first["area"] == "design-basis" and "Evidence: |TK| = 752.7" in first["issue"]
    assert review["findings"][1]["severity"] == "minor" and review["findings"][1]["area"] == "other"
    assert "1 critical, 0 major, 1 minor" in review["summary"] and "cannot close" in review["summary"]
    [body] = world.answers
    assert body["reasoning_effort"] == "low" and body["max_tokens"] == 65_000
    request = body["messages"][1]["content"]
    assert request.startswith("Review request: pack AC-BP-HS revision A, stage basis.")
    assert "===== design-basis.md =====" in request and "an earlier review" not in request
    assert "deterministic check report" in request


def test_no_usable_answer_hands_the_review_to_acs_worker(world):
    ac = world([job(1)], answer="I ran out of room")
    report, log = run()
    assert report["handed_back"] == 1
    assert ac.jobs[1]["worker"] == "unassigned" and "handed to AC's worker" in ac.jobs[1]["error"]


def test_a_pass_is_an_approval(world):
    ac = world([job(1)], answer={"verdict": "pass", "findings": []})
    run()
    assert ac.jobs[1]["output"]["review"]["recommendation"] == "approve"


def test_outside_the_window_only_a_late_review_is_handed_back(world):
    ac = world([job(1, hours=31), job(2, hours=5)], serving=False)
    report, _ = run()
    assert report == {"waiting": 2, "handed_back": 1}
    assert ac.jobs[1]["worker"] == "unassigned" and "no Mistral review window" in ac.jobs[1]["error"]
    assert ac.jobs[2]["status"] == "queued" and ac.jobs[2]["worker"] == mr.WORKER
    assert world.answers == []


def test_a_dry_run_changes_nothing(world):
    ac = world([job(1), job(2, hours=40)])
    _, log = run(dry=True)
    assert all(j["status"] == "queued" for j in ac.jobs.values())
    assert not [c for c in ac.calls if c[0] == "POST"]


def test_no_review_starts_late_in_a_window(world, tmp_path):
    ac = world([job(1)])
    mr.save_state({"since": NOW - mr.LAST_START - 60, "seen": NOW - 120})
    report, _ = run()
    assert report["started"] == 0 and ac.jobs[1]["status"] == "queued"


def test_a_malformed_finding_is_not_a_valid_answer():
    bad = {"verdict": "revise", "findings": [{"severity": "huge", "location": "", "defect": "",
                                              "correction": "", "evidence": ""}]}
    assert not mr.valid(bad) and not mr.valid({"verdict": "maybe", "findings": []})
    assert mr.valid(ANSWER)


# ---- published articles (maintainer 2026-12-29) ---------------------------------------------


@pytest.fixture
def shelf(tmp_path):
    d = tmp_path / "articles"
    d.mkdir()
    (d / "README.md").write_text("not an article")
    for code in ("t-saw", "t-ws", "t-ax"):
        (d / f"{code}.md").write_text(f"# {code}\ntext\n", encoding="utf-8")
    return d


def corrections(ac):
    return [(p, b) for m, p, b in ac.calls if m == "POST" and p.endswith("/corrections")]


def test_articles_are_reviewed_once_a_text_and_their_findings_sent_for_correction(world, shelf):
    ac = world([])
    assert mr.articles_waiting() == ["t-saw", "t-ax", "t-ws"]  # safety-critical first
    report, _ = run()
    assert report["articles"] == 3 and report["reviewed"] == 3
    sent = dict(corrections(ac))
    assert set(sent) == {f"/articles/{c}/corrections" for c in ("t-saw", "t-ws", "t-ax")}
    body = sent["/articles/t-saw/corrections"]
    assert body["article"] == "# t-saw\ntext\n" and [x["severity"] for x in body["findings"]] == ["critical", "minor"]
    assert "calculation" not in body["findings"][0]
    request = world.answers[0]["messages"][1]["content"]
    assert "===== article =====" in request and "It cuts." in request
    rec = mr.article_record()["t-saw"]
    assert rec["verdict"] == "revise" and rec["correction"] == 900
    ac.calls.clear()
    assert run()[0] == {"waiting": 0} and corrections(ac) == []  # each text once
    (shelf / "t-ws.md").write_text("# t-ws\ncorrected\n", encoding="utf-8")
    assert mr.articles_waiting() == ["t-ws"]


def test_a_passed_article_is_recorded_and_left_alone(world, shelf):
    minor = dict(ANSWER["findings"][1])
    ac = world([], answer={"verdict": "pass", "findings": [minor]})
    run()
    assert corrections(ac) == [] and mr.article_record()["t-ws"]["verdict"] == "pass"


def test_pack_reviews_go_before_articles_and_a_day_has_its_limit(world, shelf, monkeypatch):
    monkeypatch.setattr(mr, "ARTICLES_A_DAY", 2)
    monkeypatch.setattr(mr, "PARALLEL", 1)
    ac = world([job(1)])
    report, _ = run()
    assert report["completed"] == 1 and report["articles"] == 2
    assert world.answers[0]["messages"][1]["content"].startswith("Review request: pack")
    assert run()[0] == {"waiting": 0}  # the day's articles are done
    assert len(corrections(ac)) == 2


def test_an_unanswered_article_is_tried_in_one_more_window_and_never_fails_the_rest(world, shelf):
    world([job(1)], answer="nothing")
    report, _ = run()
    assert report["handed_back"] == 1 and report["articles"] == 3 and report["reviewed"] == 0
    assert mr.article_record()["t-ws"]["tries"] == 1 and "t-ws" in mr.articles_waiting()
    st = mr.load_state()
    st["articles"]["n"] = 0
    mr.save_state(st)
    run()
    assert mr.articles_waiting() == []


def test_articles_wait_for_the_window_and_a_dry_run_sends_nothing(world, shelf):
    ac = world([], serving=False)
    assert run()[0] == {"waiting": 0} and world.answers == []
    ac = world([])
    assert run(dry=True)[0] == {"waiting": 0, "articles": 3}
    assert world.answers == [] and not [c for c in ac.calls if c[0] == "POST"]
