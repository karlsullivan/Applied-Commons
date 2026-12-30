"""API tests against a real PostgreSQL database.

Set TEST_DATABASE_URL to an empty, disposable database; the schema and
migrations are applied to it and every table is truncated between tests.
Run from the repository root:

    TEST_DATABASE_URL=postgresql://... pytest orchestrator/tests
"""

import json
import os
import pathlib
import sys

import psycopg
import pytest

DB_URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not DB_URL, reason="TEST_DATABASE_URL not set")

ROOT = pathlib.Path(__file__).resolve().parents[1]
APOLLO = "apollo-hermes"
NUC = "nuc-worker-01"
#: The maintainer token the test server reads (main.require_maintainer).
TOKEN = "test-maintainer-token-0123456789abcdef"
AS_MAINTAINER = {"X-AC-Maintainer": TOKEN}


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    token_file = tmp_path_factory.mktemp("secrets") / "maintainer-token"
    token_file.write_text(TOKEN + "\n")
    os.environ["AC_MAINTAINER_TOKEN_FILE"] = str(token_file)
    os.environ["DATABASE_URL"] = DB_URL
    os.environ.pop("JOB_TYPE_OWNERS", None)
    os.environ["PAUSED_JOB_TYPES"] = ""  # the Rev 2 pause has its own tests
    os.environ["ADMIT_OFF_MAP"] = "1"  # admission's map requirement has its own test
    os.environ["RANK_TARGET"] = "0"  # the capability ranking step has its own tests
    os.environ["APPLY_REVIEWS"] = "0"  # applying technology reviews has its own tests
    with psycopg.connect(DB_URL) as conn:
        conn.execute((ROOT / "database" / "schema.sql").read_text())
        for migration in sorted((ROOT / "database" / "migrations").glob("*.sql")):
            conn.execute(migration.read_text())
    sys.path.insert(0, str(ROOT / "app"))
    import main
    from fastapi.testclient import TestClient

    return TestClient(main.app, headers=AS_MAINTAINER)


@pytest.fixture(autouse=True)
def clean(client):
    with psycopg.connect(DB_URL) as conn:
        conn.execute(
            "TRUNCATE jobs, findings, evidence, questions, projects, sites, modules, "
            "systems, standards, roadmaps, graph_updates, graph_sources, needs, "
            "capabilities, graph_assessments, design_preservation, library_imports, "
            "library_records, library_tasks, library_research, pack_reviews RESTART IDENTITY CASCADE"
        )
        conn.execute("UPDATE need_categories SET solved_at = NULL, solved_note = NULL")
    yield


def sql(query, *params):
    with psycopg.connect(DB_URL) as conn:
        cur = conn.execute(query, params)
        return cur.fetchall() if cur.description else None


def project(client, status="active", code="WATER-1", level=1):
    created = client.post("/projects", json={
        "code": code, "name": f"Project {code}", "maslow_level": level,
        "domain": "water"}).json()
    assert created["status"] == "candidate"
    if status != "candidate":
        client.post(f"/projects/{created['id']}/status", json={"status": status})
    return created["id"]


def give_subject(project_id):
    """A plain test project gets a technical subject, so research on it can
    be stored (migration 035): a capability it is linked to."""
    sql("INSERT INTO capabilities (code, name, proposed_by) VALUES "
        "('test-subject', 'Test subject', 'test') ON CONFLICT (code) DO NOTHING")
    sql("UPDATE projects SET capability_id = (SELECT id FROM capabilities "
        "WHERE code = 'test-subject') WHERE id = %s AND capability_id IS NULL", project_id)


def question(client, project_id, text, priority=None, status="open"):
    give_subject(project_id)
    q = client.post("/questions", json={
        "project_id": project_id, "question": text, "priority": priority}).json()
    if status != "candidate":
        r = client.post(f"/questions/{q['id']}/status", json={"status": status})
        assert r.status_code == 200, r.text
    return q["id"]


def job(client, job_type="literature-collection", project_id=None):
    return client.post("/jobs", json={
        "project_id": project_id, "job_type": job_type}).json()["id"]


def claim(client, worker, types):
    return client.post("/jobs/claim", json={"worker": worker, "job_types": types})


# ---------------------------------------------------------------------------
# Lease heartbeat
# ---------------------------------------------------------------------------


def test_heartbeat_renews_only_the_owners_lease(client):
    pid = project(client)
    jid = job(client, project_id=pid)
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == jid
    sql("UPDATE jobs SET lease_until = NOW() + INTERVAL '1 minute' WHERE id = %s", jid)

    r = client.post(f"/jobs/{jid}/heartbeat", json={"worker": APOLLO})
    assert r.status_code == 200
    [(remaining,)] = sql(
        "SELECT EXTRACT(EPOCH FROM lease_until - NOW()) FROM jobs WHERE id = %s", jid)
    assert remaining > 14 * 60

    assert client.post(f"/jobs/{jid}/heartbeat", json={"worker": NUC}).status_code == 409
    client.post(f"/jobs/{jid}/complete", json={"worker": APOLLO, "output": {}})
    assert client.post(f"/jobs/{jid}/heartbeat", json={"worker": APOLLO}).status_code == 409


def test_expired_lease_is_reclaimable_and_heartbeat_prevents_it(client):
    pid = project(client)
    jid = job(client, project_id=pid)
    claim(client, APOLLO, ["literature-collection"])
    sql("UPDATE jobs SET lease_until = NOW() - INTERVAL '1 second' WHERE id = %s", jid)
    again = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert again["id"] == jid and again["attempts"] == 2
    client.post(f"/jobs/{jid}/heartbeat", json={"worker": APOLLO})
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"] is None


# ---------------------------------------------------------------------------
# Job-type ownership (partition between Apollo and the NUC worker)
# ---------------------------------------------------------------------------


def test_reserved_job_types_cannot_be_claimed_by_another_worker(client):
    pid = project(client)
    jid = job(client, project_id=pid)
    for types in (["literature-collection"], ["summarise", "literature-collection"]):
        r = claim(client, NUC, types)
        assert r.status_code == 403, types
    sql("UPDATE jobs SET status = 'running', worker = %s, "
        "lease_until = NOW() - INTERVAL '1 second' WHERE id = %s", APOLLO, jid)
    assert claim(client, NUC, ["literature-collection"]).status_code == 403
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == jid


def test_nuc_worker_types_are_unaffected(client):
    pid = project(client)
    jid = job(client, job_type="summarise", project_id=pid)
    r = claim(client, NUC, ["smoke_test", "classify", "organise", "summarise",
                            "question_generate", "deduplicate"])
    assert r.status_code == 200 and r.json()["job"]["id"] == jid


# ---------------------------------------------------------------------------
# Completion with structured results
# ---------------------------------------------------------------------------

RESULT = {
    "summary": "s",
    "findings": [{"finding": "Flow is 2 L/min at 1 bar.", "confidence": 0.6}],
    "evidence": [{"source_uri": "https://example.org/a", "title": "Spec",
                  "source_type": "datasheet"}],
}


def test_complete_stores_findings_and_evidence_atomically(client):
    pid = project(client)
    qid = question(client, pid, "What flow rate?")
    jid = client.post("/jobs", json={
        "project_id": pid, "question_id": qid,
        "job_type": "literature-collection"}).json()["id"]
    claim(client, APOLLO, ["literature-collection"])

    r = client.post(f"/jobs/{jid}/complete", json={"worker": APOLLO, "output": RESULT})
    assert r.status_code == 200 and r.json()["findings"] == 1
    assert sql("SELECT project_id, question_id, finding, confidence, status FROM findings") == [
        (pid, qid, "Flow is 2 L/min at 1 bar.", 0.6, "draft")]
    [(uri, meta)] = sql("SELECT source_uri, metadata FROM evidence")
    assert uri == "https://example.org/a" and meta["job_id"] == jid
    assert sql("SELECT status FROM jobs WHERE id = %s", jid) == [("completed",)]


def test_rereading_a_source_adds_the_job_to_its_evidence_row(client):
    pid = project(client)
    qid = question(client, pid, "What flow rate?")
    jids = []
    for output in (RESULT,
                   {"evidence": [{"source_uri": "https://example.org/a"},
                                 {"source_uri": "https://example.org/a"},
                                 {"source_uri": "https://example.org/b"}]}):
        jid = client.post("/jobs", json={
            "project_id": pid, "question_id": qid,
            "job_type": "literature-collection"}).json()["id"]
        claim(client, APOLLO, ["literature-collection"])
        assert client.post(f"/jobs/{jid}/complete",
                           json={"worker": APOLLO, "output": output}).status_code == 200
        jids.append(jid)
    rows = sql("SELECT source_uri, title, metadata FROM evidence ORDER BY id")
    assert [(u, t) for u, t, _ in rows] == [
        ("https://example.org/a", "Spec"), ("https://example.org/b", None)]
    assert rows[0][2] == {"job_id": jids[0], "worker": APOLLO,
                          "jobs": [{"job_id": jids[1], "worker": APOLLO}]}
    # Another project citing the same source keeps its own row.
    other = project(client, code="WATER-2")
    jid = client.post("/jobs", json={"project_id": other,
                                     "job_type": "literature-collection"}).json()["id"]
    claim(client, APOLLO, ["literature-collection"])
    client.post(f"/jobs/{jid}/complete", json={"worker": APOLLO, "output": RESULT})
    assert sql("SELECT count(*) FROM evidence WHERE source_uri = 'https://example.org/a'") == [(2,)]


@pytest.mark.parametrize("output", [
    {"findings": [{"finding": "f", "confidence": 1.5}]},
    {"evidence": [{"source_uri": "file:///etc/passwd"}]},
    {"findings": ["not an object"]},
])
def test_invalid_results_are_rejected_before_any_write(client, output):
    pid = project(client)
    jid = job(client, project_id=pid)
    claim(client, APOLLO, ["literature-collection"])
    r = client.post(f"/jobs/{jid}/complete", json={"worker": APOLLO, "output": output})
    assert r.status_code == 422
    assert sql("SELECT status FROM jobs WHERE id = %s", jid) == [("running",)]
    assert sql("SELECT count(*) FROM findings") == [(0,)]
    assert sql("SELECT count(*) FROM evidence") == [(0,)]


def test_non_owner_completion_writes_nothing(client):
    pid = project(client)
    jid = job(client, project_id=pid)
    claim(client, APOLLO, ["literature-collection"])
    r = client.post(f"/jobs/{jid}/complete", json={"worker": NUC, "output": RESULT})
    assert r.status_code == 409
    assert sql("SELECT count(*) FROM findings") == [(0,)]


def test_fail_requeues_until_three_attempts(client):
    pid = project(client)
    jid = job(client, project_id=pid)
    for attempt in (1, 2, 3):
        claimed = claim(client, APOLLO, ["literature-collection"]).json()["job"]
        assert claimed["attempts"] == attempt
        client.post(f"/jobs/{jid}/fail", json={"worker": APOLLO, "error": "x"})
    assert sql("SELECT status FROM jobs WHERE id = %s", jid) == [("failed",)]


# ---------------------------------------------------------------------------
# Backlog discovery
# ---------------------------------------------------------------------------


def test_discovery_enqueues_open_questions_in_active_projects_only(client):
    active = project(client, code="A")
    candidate = project(client, status="candidate", code="B")
    q_open = question(client, active, "open q", priority=0.9)
    question(client, active, "candidate q", status="candidate")
    question(client, active, "parked q", status="parked")
    question(client, candidate, "open q in candidate project")

    created = client.post("/backlog/discover", json={}).json()["created"]
    assert [(c["question_id"], c["unit_key"]) for c in created] == [
        (q_open, f"literature-collection:question:{q_open}")]
    [(priority, payload)] = sql(
        "SELECT priority, input FROM jobs WHERE job_type = 'literature-collection'")
    assert priority == 0.9
    assert payload["question"] == "open q" and payload["project_code"] == "A"
    assert "instructions" in payload and "output_format" in payload


def test_discovery_is_idempotent_bounded_and_progresses(client):
    pid = project(client)
    ids = [question(client, pid, f"q{i}", priority=p)
           for i, p in enumerate([0.2, 0.8, 0.5])]
    first = client.post("/backlog/discover", json={"limit": 2}).json()["created"]
    assert [c["question_id"] for c in first] == [ids[1], ids[2]]
    second = client.post("/backlog/discover", json={"limit": 2}).json()["created"]
    assert [c["question_id"] for c in second] == [ids[0]]
    assert client.post("/backlog/discover", json={}).json()["created"] == []
    assert sql("SELECT count(*) FROM jobs WHERE job_type = 'literature-collection'") == [(3,)]


def test_completed_or_failed_units_are_not_rediscovered(client):
    pid = project(client)
    question(client, pid, "q")
    [created] = client.post("/backlog/discover", json={}).json()["created"]
    sql("UPDATE jobs SET status = 'failed' WHERE id = %s", created["id"])
    assert client.post("/backlog/discover", json={}).json()["created"] == []


def test_discovered_jobs_are_claimable(client):
    pid = project(client)
    question(client, pid, "q")
    [created] = client.post("/backlog/discover", json={}).json()["created"]
    claimed = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert claimed["id"] == created["id"]


def test_status_endpoints_validate(client):
    pid = project(client)
    qid = question(client, pid, "q", status="candidate")
    assert client.post(f"/questions/{qid}/status", json={"status": "bogus"}).status_code == 422
    assert client.post("/questions/999/status", json={"status": "open"}).status_code == 404
    assert client.post(f"/projects/{pid}/status", json={"status": "bogus"}).status_code == 422


# ---------------------------------------------------------------------------
# Autonomous research pipeline (rubric v1)
# ---------------------------------------------------------------------------

FOCUS_CATEGORIES = 10  # layers 1 and 2 of the 13 needs; technical domains generate none


def discover(client, limit=200):
    return client.post("/backlog/discover", json={"limit": limit}).json()


def run_job(client, job_type, output):
    """Claim the next job of a type as Apollo and complete it."""
    job = claim(client, APOLLO, [job_type]).json()["job"]
    assert job is not None, job_type
    response = client.post(f"/jobs/{job['id']}/complete",
                           json={"worker": APOLLO, "output": output})
    return job, response


def strong_assessment(**overrides):
    scores = {"need_severity_reach": 0.9, "effectiveness": 0.8, "ease": 0.8,
              "cost": 0.9, "practicality": 0.8, "evidence": 0.6}
    scores.update(overrides)
    return {
        "summary": "s",
        "assessment": {
            "scores": scores,
            "requirements": {
                "need": "Households lack safe water.",
                "baseline": "Boiling, costly chlorine.",
                "improvement": "Removes 99% of bacteria at low cost.",
                "demonstration": "unknown", "burden_removed": "unknown",
                "practical_independence": "unknown",
            },
            "rationale": "Field reports show sustained use in several regions.",
            "questions": ["What flow rate does the filter sustain over a year?"],
        },
        "evidence": [{"source_uri": "https://example.org/field-report"}],
    }


def candidates(*names):
    return {"summary": "s", "candidates": [
        {"name": n, "summary": f"{n} is an open design.",
         "source_uris": [f"https://example.org/{research_slug(n)}"]}
        for n in names]}


def research_slug(name):
    return name.lower().replace(" ", "-")


BRIEF = {
    "users": "Rural households without piped water, about 2 billion people.",
    "severity": "Unsafe water causes about 500,000 diarrhoeal deaths a year.",
    "current_practice": "Boiling with firewood or buying bottled water.",
    "requirements": ["Removes 99% of E. coli", "Treats 20 L per day"],
    "constraints": ["Under US$50 in materials"],
    "gaps": "Filters clog and spare parts are hard to find.",
}


def seed_gap():
    """A capability gap, so discovery can start (research is keyed to
    capabilities, maintainer architecture 2026-12-17): the approved water map
    requires pumping, which has no approved implementation yet. Returns the
    pumping capability's id."""
    import main
    from fastapi.testclient import TestClient

    c = TestClient(main.app, headers=AS_MAINTAINER)
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    post_graph(c, update)
    for code in ("precision-turning", "pumping"):
        assert approve(c, "capabilities", graph_id("capabilities", code)).status_code == 200
    assert approve(c, "needs", graph_id("needs", "safe-drinking-water")).status_code == 200
    return graph_id("capabilities", "pumping")


def test_discovery_waits_for_a_capability_gap_not_a_brief(client):
    first = discover(client)
    assert len(first["briefs"]) == FOCUS_CATEGORIES and first["discovery"] == []
    assert discover(client)["briefs"] == []  # one brief job per category per period
    job, r = run_job(client, "need-brief", {"summary": "s", "brief": BRIEF,
                                            "evidence": [{"source_uri": "https://who.int/x"}]})
    assert r.status_code == 200, r.text
    assert job["input"]["category"] == "Air and breathing"
    [(stored,)] = sql("SELECT brief FROM need_briefs")
    assert stored["requirements"] == BRIEF["requirements"]
    assert discover(client)["discovery"] == []  # a brief no longer starts discovery

    cap = seed_gap()
    [discovery] = discover(client)["discovery"]
    assert discovery["unit_key"].startswith(f"candidate-discovery:capability:{cap}:")
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-discovery'")
    assert "need_brief" not in payload and "Pumping water" in payload["instructions"]
    assert payload["capability"]["code"] == "pumping"
    assert payload["capability"]["maps"][0]["need"] == "safe-drinking-water"
    assert payload["capability"]["maps"][0]["levels"]["minimum"]["outcome"] == (
        "Volume metered over a week")
    assert [t["code"] for t in payload["technologies"]] == ["hand-pump-afridev"]
    assert payload["category_id"] == category_id()
    assert '"technology"' in payload["output_format"]


def test_invalid_brief_writes_nothing(client):
    discover(client)
    _, r = run_job(client, "need-brief", {"summary": "s", "brief": {**BRIEF, "requirements": []}})
    assert r.status_code == 422
    assert sql("SELECT count(*) FROM need_briefs") == [(0,)]


def test_discovery_scans_each_capability_gap_once_per_period(client):
    cap = seed_gap()
    # Required by the need but on no approved map: no scan.
    post_graph(client, {"origin": "maintainer", "proposed_by": "test", "summary": "off map",
                        "links": [{"capability": "metal-casting", "need": "safe-drinking-water"}]})
    assert approve(client, "capabilities", graph_id("capabilities", "metal-casting")).status_code == 200
    assert "metal-casting" in [g["capability"] for g in client.get(
        f"/graph/needs/{graph_id('needs', 'safe-drinking-water')}").json()["gaps"]]
    assert len(discover(client)["discovery"]) == 1  # pumping; precision turning is not required
    assert discover(client)["discovery"] == []
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-discovery'")
    assert payload["capability_id"] == cap and payload["already_known"] == ["Afridev hand pump"]
    # A capability that is no longer approved is no gap to research.
    sql("DELETE FROM jobs")
    sql("UPDATE capabilities SET status = 'candidate' WHERE id = %s", cap)
    assert discover(client)["discovery"] == []


def test_a_capability_discovery_files_designs_under_the_named_technology(client):
    seed_gap()
    discover(client, limit=1)
    found = candidates("Rope Pump Kit", "Mystery Pump")
    found["candidates"][0]["technology"] = "hand-pump-afridev"
    found["candidates"][1]["technology"] = "a-pump-nobody-listed"
    job, r = run_job(client, "candidate-discovery", found)
    assert r.status_code == 200, r.text
    assert r.json()["candidates"] == 2 and r.json()["designs"] == 1
    assert r.json()["unplaced"] == ["Mystery Pump"]  # listed for the maintainer, not linked
    assert sql("SELECT d.name, t.code, d.status, p.name FROM implementations d "
               "JOIN implementations t ON t.id = d.technology_id "
               "JOIN projects p ON p.id = d.project_id") == [
        ("Rope Pump Kit", "hand-pump-afridev", "candidate", "Rope Pump Kit")]
    assert sql("SELECT origin FROM graph_updates WHERE job_id = %s", job["id"]) == [
        ("applied-commons",)]


def test_discovery_results_become_deduplicated_candidates(client):
    seed_gap()
    discover(client, limit=1)
    job, r = run_job(client, "candidate-discovery",
                     candidates("Slow Sand Filter", "slow sand filter", "Ceramic Pot Filter"))
    assert r.status_code == 200 and r.json()["candidates"] == 2
    rows = sql("SELECT name, status, maslow_level, category_id, discovered_by_job "
               "FROM projects ORDER BY id")
    assert [(n, s) for n, s, *_ in rows] == [
        ("Slow Sand Filter", "candidate"), ("Ceramic Pot Filter", "candidate")]
    assert all(row[3] == job["input"]["category_id"] and row[4] == job["id"] for row in rows)


def test_a_discovered_candidate_keeps_its_form_when_it_names_a_known_one(client):
    seed_gap()
    discover(client, limit=1)
    found = candidates("Water Tank Logger", "Plan Archive", "Odd Thing")
    for c, form in zip(found["candidates"], ("Software", "knowledge", "gadget")):
        c["form"] = form
    run_job(client, "candidate-discovery", found)
    assert sql("SELECT name, form FROM projects ORDER BY id") == [
        ("Water Tank Logger", "software"), ("Plan Archive", "knowledge"), ("Odd Thing", None)]


def test_assessment_admission_and_research_run_autonomously(client):
    seed_gap()
    discover(client, limit=1)
    found = candidates("Slow Sand Filter")
    found["candidates"][0]["technology"] = "hand-pump-afridev"  # its questions need a subject
    run_job(client, "candidate-discovery", found)
    assert len(discover(client)["assessment"]) == 1
    _, r = run_job(client, "candidate-assessment", strong_assessment())
    assert r.status_code == 200 and r.json()["questions"] == 1
    composite = r.json()["composite"]
    assert composite >= 0.55

    step = discover(client)
    [admitted] = step["admitted"]
    assert admitted["composite"] == composite
    [(status, score)] = sql("SELECT status, score FROM projects")
    assert status == "active" and score == composite
    [(decision, author, revision)] = sql(
        "SELECT decision, author, policy_revision FROM decisions")
    assert decision == "admit" and "rubric v1" in author and "rubric v1" in revision
    # The admitted project's question was opened and its research queued.
    [created] = step["created"]
    assert sql("SELECT status FROM questions") == [("open",)]
    assert created["unit_key"].startswith("literature-collection:question:")


@pytest.mark.parametrize("change", [
    {"scores": {"cost": 0.1, "ease": 0.1, "practicality": 0.1, "effectiveness": 0.1}},
    {"scores": {"evidence": 0.1}},
    {"requirement": "need"},
])
def test_weak_cases_are_not_admitted(client, change):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    discover(client)
    output = strong_assessment(**change.get("scores", {}))
    if "requirement" in change:
        output["assessment"]["requirements"][change["requirement"]] = "unknown"
    run_job(client, "candidate-assessment", output)
    assert discover(client)["admitted"] == []
    assert sql("SELECT status FROM projects") == [("candidate",)]


def test_admission_respects_the_active_project_limit(client, monkeypatch):
    monkeypatch.setenv("MAX_ACTIVE_PROJECTS", "1")
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Filter A", "Filter B"))
    discover(client)
    run_job(client, "candidate-assessment", strong_assessment(cost=0.6))
    run_job(client, "candidate-assessment", strong_assessment(cost=1.0))
    [admitted] = discover(client)["admitted"]
    assert sql("SELECT name FROM projects WHERE status = 'active'") == [("Filter B",)]
    assert discover(client)["admitted"] == []


@pytest.mark.parametrize("job_type, output", [
    ("candidate-discovery", {"candidates": [{"name": "X", "summary": "s",
                                             "source_uris": []}]}),
    ("candidate-discovery", {"candidates": [{"name": "Valid name", "summary": "long enough",
                                             "source_uris": ["ftp://x"]}]}),
    ("candidate-assessment", {"assessment": {"scores": {"cost": 2}, "requirements": {},
                                             "rationale": "r"}}),
])
def test_invalid_pipeline_results_write_nothing(client, job_type, output):
    seed_gap()
    discover(client, limit=1)
    if job_type == "candidate-assessment":
        run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
        discover(client)
    before = sql("SELECT count(*) FROM projects")
    job, r = run_job(client, job_type, output)
    assert r.status_code == 422
    assert sql("SELECT count(*) FROM projects") == before
    assert sql("SELECT count(*) FROM assessments") == [(0,)]
    assert sql("SELECT status FROM jobs WHERE id = %s", job["id"]) == [("running",)]


def test_composite_scoring():
    import research

    top = {d: 1.0 for d in research.ASSESSED_DIMENSIONS}
    assert research.composite_score(1, top) == 1.0
    assert research.composite_score(1, {**top, "evidence": 0.0}) == 0.5
    assert research.composite_score(5, top) < research.composite_score(1, top)


def test_portfolio_ranks_projects(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Filter A", "Filter B"))
    discover(client)
    run_job(client, "candidate-assessment", strong_assessment(evidence=0.1))
    run_job(client, "candidate-assessment", strong_assessment())
    discover(client)
    body = client.get("/portfolio").json()
    assert [p["name"] for p in body["projects"]][:1] == ["Filter B"]
    assert body["projects"][0]["status"] == "active"
    assert body["decisions"][0]["decision"] == "admit"


def test_summary_counts_the_pipeline_and_the_queue(client):
    empty = client.get("/summary").json()
    assert empty["pipeline"]["candidates"] == 0
    assert empty["pipeline"]["need_categories"] == 35

    seed_gap()
    discover(client, limit=1)
    found = candidates("Filter A", "Filter B")
    found["candidates"][0]["technology"] = "hand-pump-afridev"  # its questions need a subject
    run_job(client, "candidate-discovery", found)
    discover(client)
    run_job(client, "candidate-assessment", strong_assessment())
    discover(client)
    body = client.get("/summary").json()
    pipeline = body["pipeline"]
    assert pipeline["categories_with_candidates"] == 1
    assert pipeline["candidates"] == 2
    assert pipeline["assessed"] == 1
    assert pipeline["admitted"] == 1
    assert pipeline["questions"] >= 1
    assert body["projects_by_status"]["active"] == 1
    assert body["decisions"]["admit"] == 1
    assert body["jobs"]["candidate-discovery"]["completed"] == 1
    assert body["jobs_completed_24h"] == 2
    assert body["jobs_failed_24h"] == 0


# ---------------------------------------------------------------------------
# Go/no-go review, build packs, steering and design archives
# ---------------------------------------------------------------------------

FINDINGS = {"summary": "s",
            "findings": [{"finding": "Sustains 50 L/h for a year", "confidence": 0.7}],
            "evidence": [{"source_uri": "https://example.org/flow-study"}]}

BUILD = {
    "bom": {"items": [{"part": "Washed sand", "quantity": "50 kg", "unit_cost": 0.2,
                       "currency": "USD", "source_uri": "https://example.org/sand"}],
            "total_cost": 10, "currency": "USD", "cost_basis": "US retail, 2026"},
    "design": {"repositories": [{"url": "https://github.com/example/filter",
                                 "commit": "abc123", "licence": "CERN-OHL-S-2.0"}],
               "files": [{"name": "Drawing", "kind": "drawing",
                          "uri": "https://example.org/drawing.pdf", "format": "PDF",
                          "licence": "CC-BY-4.0"}]},
    "assembly": {"tools": ["Shovel"], "steps": [{"step": "Wash the sand"}]},
    "test": {"acceptance": [{"criterion": "Flow", "method": "Timed fill",
                             "target": ">= 40 L/h"}]},
}


def admitted_project(client, questions=("What flow rate does the filter sustain?",)):
    """Run the pipeline up to an admitted project with open questions."""
    seed_gap()
    discover(client, limit=1)
    found = candidates("Slow Sand Filter")
    found["candidates"][0]["technology"] = "hand-pump-afridev"  # filed as a design of pumping
    run_job(client, "candidate-discovery", found)
    discover(client)
    output = strong_assessment()
    output["assessment"]["questions"] = list(questions)
    run_job(client, "candidate-assessment", output)
    assert len(discover(client)["admitted"]) == 1
    [(pid,)] = sql("SELECT id FROM projects")
    return pid


def review_output(decision="build", questions=(), **scores):
    values = {"need_severity_reach": 0.9, "effectiveness": 0.8, "ease": 0.8,
              "cost": 0.9, "practicality": 0.8, "evidence": 0.7}
    values.update(scores)
    return {"summary": "s", "review": {
        "decision": decision, "scores": values, "fit": "Meets the flow requirement.",
        "rationale": "Field data supports documenting a full build.",
        "gaps": ["No enclosure drawing"], "questions": list(questions)}}


def run_build_section(client):
    job = claim(client, APOLLO, ["build-pack"]).json()["job"]
    section = job["input"]["section"]
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "build": {**BUILD[section], "gaps": [f"{section} gap"]}}})
    assert r.status_code == 200, r.text
    return section


def test_research_answers_questions_then_a_review_is_queued(client):
    pid = admitted_project(client, questions=("Question one about flow?", "Question two on cost?"))
    run_job(client, "literature-collection", FINDINGS)
    assert sorted(s for (s,) in sql("SELECT status FROM questions")) == ["answered", "open"]
    assert discover(client)["reviews"] == []  # one question still open
    run_job(client, "literature-collection", FINDINGS)
    [review] = discover(client)["reviews"]
    assert review["unit_key"] == f"project-review:project:{pid}:1"
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'project-review'")
    assert payload["review_number"] == 1 and "need_brief" not in payload
    assert payload["capability"]["technology"]["code"] == "hand-pump-afridev"
    assert "criteria of the capability maps" in payload["instructions"]
    assert payload["findings"][0]["finding"] == "Sustains 50 L/h for a year"
    assert "https://example.org/flow-study" in payload["sources"]
    assert discover(client)["reviews"] == []  # idempotent


def test_failed_research_does_not_block_the_review(client):
    admitted_project(client)
    sql("UPDATE jobs SET status = 'failed' WHERE job_type = 'literature-collection'")
    assert len(discover(client)["reviews"]) == 1


def test_build_decision_runs_a_build_pack_to_completion(client):
    pid = admitted_project(client)
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    _, r = run_job(client, "project-review", review_output("build"))
    assert r.json()["outcome"] == "build", r.text
    builds = discover(client)["builds"]
    assert sorted(b["unit_key"].rsplit(":", 1)[1] for b in builds) == sorted(BUILD)
    assert client.get("/catalogue").json()["projects"][0]["stage"] == "build pack"
    for _ in BUILD:
        run_build_section(client)
    [done] = discover(client)["completed"]
    assert done == {"project_id": pid, "failed_sections": 0}
    record = client.get(f"/projects/{pid}/record").json()
    assert record["project"]["stage"] == "built" and record["project"]["status"] == "completed"
    assert record["build"]["bom"]["items"][0]["part"] == "Washed sand"
    assert record["build"]["test"]["gaps"] == ["test gap"]
    assert [d["decision"] for d in record["decisions"]] == ["admit", "build", "complete"]
    assert record["reviews"][0]["outcome"] == "build"
    assert record["questions"][0]["status"] == "answered"
    assert record["questions"][0]["findings"][0]["confidence"] == 0.7
    assert record["brief"] is None  # need briefs are history; none was written here


def test_a_build_recommendation_stands_whatever_the_score(client):
    admitted_project(client)
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    _, r = run_job(client, "project-review", review_output("build", evidence=0.2))
    assert r.json()["outcome"] == "build"


def test_park_decision_parks_the_project(client):
    pid = admitted_project(client)
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    _, r = run_job(client, "project-review", review_output("park"))
    assert r.json()["outcome"] == "park"
    assert sql("SELECT status FROM projects WHERE id = %s", pid) == [("parked",)]
    assert client.get("/catalogue").json()["projects"][0]["stage"] == "parked"


def test_review_outcome_rules():
    import research

    review = research.Review(**review_output("build")["review"])
    assert research.review_outcome(1, review, 1)[0] == "build"
    weak = research.Review(**review_output("build", evidence=0.2)["review"])
    assert research.review_outcome(1, weak, 1)[0] == "build"  # the score decides nothing
    empty = research.Review(**review_output("continue")["review"])
    assert research.review_outcome(1, empty, 1)[0] == "park"  # nothing left to ask
    asking = research.Review(**review_output("continue", questions=["Is the flow stable?"])["review"])
    assert research.review_outcome(1, asking, 1)[0] == "continue"
    assert research.review_outcome(1, asking, research.MAX_REVIEWS)[0] == "park"
    parked = research.Review(**review_output("park")["review"])
    assert research.review_outcome(1, parked, 1)[0] == "park"


@pytest.mark.parametrize("section, body", [
    ("bom", {"items": []}),
    ("design", {"repositories": [{"url": "http://insecure.example/repo"}]}),
    ("assembly", {"tools": ["x"]}),
])
def test_invalid_build_sections_write_nothing(client, section, body):
    pid = project(client)
    job_id = client.post("/jobs", json={"project_id": pid, "job_type": "build-pack",
                                        "input": {"section": section}}).json()["id"]
    claim(client, APOLLO, ["build-pack"])
    r = client.post(f"/jobs/{job_id}/complete", json={
        "worker": APOLLO, "output": {"summary": "s", "build": body}})
    assert r.status_code == 422
    assert sql("SELECT count(*) FROM build_packs") == [(0,)]


def build_job(client, section):
    pid = project(client)
    job_id = client.post("/jobs", json={"project_id": pid, "job_type": "build-pack",
                                        "input": {"section": section}}).json()["id"]
    return pid, job_id


def test_long_descriptive_fields_are_shortened_not_refused(client):
    pid, job_id = build_job(client, "assembly")
    claim(client, APOLLO, ["build-pack"])
    long_estimate = "DIY: 2-6 hours. " + "x" * 1200
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "build": {"time_estimate": long_estimate,
                                  "steps": [{"step": "Wash the sand"}],
                                  "gaps": ["g" * 700]}}})
    assert r.status_code == 200, r.text
    [(content,)] = sql("SELECT content FROM build_packs WHERE project_id = %s", pid)
    assert len(content["time_estimate"]) == 1000
    assert content["time_estimate"].startswith("DIY: 2-6 hours.")
    assert content["time_estimate"].endswith("…")
    assert len(content["gaps"][0]) == 600


def test_long_design_lists_keep_their_first_entries_and_say_so(client):
    import research

    pid, job_id = build_job(client, "design")
    claim(client, APOLLO, ["build-pack"])
    repos = [{"url": f"https://github.com/example/r{i}", "licence": "GPL-3.0"}
             for i in range(35)]
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "build": {"repositories": repos, "files": [],
                                  "gaps": [f"gap {i}" for i in range(25)]}}})
    assert r.status_code == 200, r.text
    [(content,)] = sql("SELECT content FROM build_packs WHERE project_id = %s", pid)
    assert [x["url"] for x in content["repositories"]] == [x["url"] for x in repos[:30]]
    assert len(content["gaps"]) == research.BUILD_GAPS
    assert content["gaps"][-1] == ("5 further repositories listed by the researcher "
                                   "were left out (limit 30)")
    assert content["gaps"][-2].startswith("... and 7 more gaps")
    # 16 repositories (job 716's case) are simply accepted.
    assert len(research.validate_build("design", {"build": {"repositories": repos[:16]}})
               ["repositories"]) == 16


def test_a_review_with_many_gaps_is_accepted():
    import research

    review = research.Review(**{**review_output("park")["review"],
                                "gaps": [f"Missing drawing {i}" for i in range(13)]})
    assert len(review.gaps) == 13
    many = research.Review(**{**review_output("park")["review"],
                              "gaps": [f"Missing drawing {i}" for i in range(30)]})
    assert len(many.gaps) == 20 and many.gaps[-1].startswith("... and 11 more gaps")


def test_any_long_text_in_a_build_pack_is_shortened_not_refused():
    """2026-12: job 1061 was refused for three design file names over 300
    characters."""
    import research

    design = research.validate_build("design", {"build": {"files": [
        {"name": "n" * 536, "kind": "cad", "uri": "https://example.org/a.step",
         "format": "STEP" * 20, "licence": "CERN-OHL-S-2.0"}]}})
    [f] = design["files"]
    assert len(f["name"]) == 300 and f["name"].endswith("…")
    assert len(f["format"]) == 40
    assert f["uri"] == "https://example.org/a.step"
    assembly = research.validate_build("assembly", {"build": {"steps": [
        {"step": "s" * 400, "detail": "d" * 3500, "safety": "x" * 1200}]}})
    [step] = assembly["steps"]
    assert (len(step["step"]), len(step["detail"]), len(step["safety"])) == (300, 3000, 1000)
    bom = research.validate_build("bom", {"build": {"items": [
        {"part": "p" * 400, "currency": "EUR", "spec": "s" * 2000}]}})
    assert len(bom["items"][0]["part"]) == 300 and len(bom["items"][0]["spec"]) == 1500
    # Links are never cut, and other checks still apply.
    with pytest.raises(ValueError):
        research.validate_build("design", {"build": {"files": [
            {"name": "n", "uri": "https://example.org/" + "x" * 2100}]}})
    with pytest.raises(ValueError):
        research.validate_build("assembly", {"build": {"steps": [{"step": ""}]}})


def fail_for_good(client, job_id, error="invalid result for build-pack: too long"):
    for _ in range(3):
        assert claim(client, APOLLO, ["build-pack"]).json()["job"]["id"] == job_id
        client.post(f"/jobs/{job_id}/fail", json={"worker": APOLLO, "error": error})
    [(status,)] = sql("SELECT status FROM jobs WHERE id = %s", job_id)
    assert status == "failed"


def test_a_failed_job_is_recovered_from_its_workers_result(client):
    pid, job_id = build_job(client, "assembly")
    fail_for_good(client, job_id)
    r = client.post(f"/jobs/{job_id}/recover", json={
        "recovered_by": "maintainer (test)", "source": "hermes t_abc",
        "output": {"summary": "s", "build": {**BUILD["assembly"],
                                             "time_estimate": "y" * 400}}})
    assert r.status_code == 200, r.text
    [(status, worker, error, output)] = sql(
        "SELECT status, worker, error, output FROM jobs WHERE id = %s", job_id)
    assert (status, worker, error) == ("completed", "maintainer-recovery", None)
    assert output["recovered"] == {"by": "maintainer (test)", "source": "hermes t_abc",
                                   "failed_with": "invalid result for build-pack: too long"}
    assert sql("SELECT section FROM build_packs WHERE project_id = %s", pid) == [("assembly",)]
    # Only a failed job can be recovered.
    assert client.post(f"/jobs/{job_id}/recover", json={
        "recovered_by": "maintainer (test)", "output": {}}).status_code == 409
    assert client.post("/jobs/999/recover", json={
        "recovered_by": "maintainer (test)", "output": {}}).status_code == 404


def test_a_refused_recovery_leaves_the_job_failed_as_it_was(client):
    pid, job_id = build_job(client, "assembly")
    fail_for_good(client, job_id)
    before = sql("SELECT status, worker, error, completed_at FROM jobs WHERE id = %s", job_id)
    r = client.post(f"/jobs/{job_id}/recover", json={
        "recovered_by": "maintainer (test)",
        "output": {"summary": "s", "build": {"tools": ["x"]}}})  # no steps
    assert r.status_code == 422
    assert sql("SELECT status, worker, error, completed_at FROM jobs WHERE id = %s",
               job_id) == before
    assert sql("SELECT count(*) FROM build_packs") == [(0,)]


def test_steer_build_and_park(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Filter A", "Filter B"))
    [(a,), (b,)] = sql("SELECT id FROM projects ORDER BY id")
    r = client.post(f"/projects/{a}/steer", json={"steer": "build", "note": "I want this"})
    assert r.status_code == 200 and r.json()["steer"] == "build"
    client.post(f"/projects/{b}/steer", json={"steer": "park"})
    step = discover(client)
    assert sorted(s["steer"] for s in step["steered"]) == ["build", "park"]
    assert len(step["builds"]) == len(BUILD)  # straight to the build pack
    assert sql("SELECT id, status FROM projects ORDER BY id") == [(a, "active"), (b, "parked")]
    [(author, rationale)] = sql(
        "SELECT author, rationale FROM decisions WHERE project_id = %s", a)
    assert author == "maintainer (steer)" and "I want this" in rationale
    assert discover(client)["steered"] == []  # applied once
    assert client.post("/projects/999/steer", json={"steer": "park"}).status_code == 404
    assert client.post(f"/projects/{a}/steer", json={"steer": "maybe"}).status_code == 422


def test_a_release_reassesses_a_parked_project_and_restarts_its_reviews(client):
    pid = admitted_project(client)
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    run_job(client, "project-review", review_output("park"))
    assert sql("SELECT status FROM projects") == [("parked",)]
    r = client.post(f"/projects/{pid}/steer", json={"steer": "release", "note": "section 9"})
    assert r.status_code == 200
    step = discover(client)
    assert [s["steer"] for s in step["steered"]] == ["release"]
    assert step["admitted"] == []  # the old assessment no longer counts
    [(rid, rationale)] = sql("SELECT id, rationale FROM decisions WHERE decision = 'release'")
    assert "section 9" in rationale
    key = f"candidate-assessment:project:{pid}:release:{rid}"
    assert [j["unit_key"] for j in step["assessment"]] == [key]
    [(payload,)] = sql("SELECT input FROM jobs WHERE unit_key = %s", key)
    assert payload["capability"]["code"] == "pumping"
    assert sql("SELECT status, steer, steer_note FROM projects") == [("candidate", None, None)]
    output = strong_assessment()
    output["assessment"]["questions"] = ["Does it meet the pumping criteria?"]
    run_job(client, "candidate-assessment", output)
    assert len(discover(client)["admitted"]) == 1
    run_job(client, "literature-collection", FINDINGS)
    [review] = discover(client)["reviews"]
    assert review["unit_key"] == f"project-review:project:{pid}:1:release:{rid}"
    assert sql("SELECT input->'review_number' FROM jobs WHERE id = %s", review["id"]) == [(1,)]
    # One-shot: parked again, it stays parked.
    run_job(client, "project-review", review_output("park"))
    assert discover(client)["steered"] == []
    assert sql("SELECT status FROM projects") == [("parked",)]


def category_id(name="Water"):
    [(cid,)] = sql("SELECT id FROM need_categories WHERE name = %s", name)
    return cid


def test_a_priority_is_admitted_once_assessed_and_its_jobs_come_first(client, monkeypatch):
    monkeypatch.setenv("MAX_ACTIVE_PROJECTS", "0")  # no free slots
    seed_gap()
    r = client.post("/projects/suggest", json={
        "name": "Ceramic Pot Filter", "category_id": category_id(),
        "summary": "A fired clay filter pot with colloidal silver.",
        "source_uris": ["https://example.org/pot-filter"], "note": "I want this first"})
    assert r.status_code == 200 and r.json()["added"] and r.json()["priority"]
    pid = r.json()["id"]
    give_subject(pid)  # its questions need a technical subject
    discover(client)
    # Its assessment is claimed ahead of older, higher-priority work.
    sql("UPDATE jobs SET created_at = NOW() - INTERVAL '30 days'")
    other = job(client, "literature-collection", project(client, code="OTHER-1"))
    sql("UPDATE jobs SET priority = 1.0 WHERE id = %s", other)
    first = claim(client, APOLLO, ["candidate-assessment", "literature-collection"]).json()["job"]
    assert first["project_id"] == pid and first["job_type"] == "candidate-assessment"
    weak = strong_assessment(cost=0.1, ease=0.1, practicality=0.1, effectiveness=0.1)
    client.post(f"/jobs/{first['id']}/complete", json={"worker": APOLLO, "output": weak})
    step = discover(client)  # below the threshold and no slots, but admitted
    assert {"project_id": pid, "admitted": True} in step["prioritised"]
    assert sql("SELECT status FROM projects WHERE id = %s", pid) == [("active",)]
    [(author, rationale)] = sql(
        "SELECT author, rationale FROM decisions WHERE project_id = %s", pid)
    assert author == "maintainer (priority)" and "I want this first" in rationale
    [created] = step["created"]  # its research is queued
    assert created["unit_key"].startswith("literature-collection:question:")
    assert discover(client)["prioritised"] == []  # admitted once
    row = next(p for p in client.get("/catalogue").json()["projects"] if p["id"] == pid)
    assert row["priority"] is True
    # Clearing it keeps the admission.
    r = client.post(f"/projects/{pid}/priority", json={"priority": False})
    assert r.status_code == 200 and r.json()["priority"] is False
    assert sql("SELECT status FROM projects WHERE id = %s", pid) == [("active",)]
    assert client.post("/projects/999/priority", json={"priority": True}).status_code == 404


def test_suggesting_a_known_project_prioritises_it_instead_of_adding_it(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    [(cid,)] = sql("SELECT category_id FROM projects")
    body = {"name": "slow sand filter", "category_id": cid,
            "summary": "Biological sand filtration.", "source_uris": ["https://example.org/x"]}
    r = client.post("/projects/suggest", json=body)
    assert r.status_code == 200 and not r.json()["added"] and r.json()["priority"]
    assert sql("SELECT count(*), bool_and(priority) FROM projects") == [(1, True)]
    assert client.post("/projects/suggest", json={**body, "category_id": 9999}).status_code == 404
    assert client.post("/projects/suggest", json={
        **body, "source_uris": ["ftp://x"]}).status_code == 422


def test_a_focused_discovery_comes_first_and_picks_its_best_candidate_once(client, monkeypatch):
    monkeypatch.setenv("MAX_ACTIVE_PROJECTS", "0")
    seed_gap()
    discover(client)  # the periodic scans are queued
    r = client.post(f"/categories/{category_id()}/discover",
                    json={"focus": "household rainwater harvesting"})
    assert r.status_code == 200, r.text
    again = client.post(f"/categories/{category_id()}/discover",
                        json={"focus": "household rainwater harvesting"}).json()
    assert again["id"] == r.json()["id"]
    first, _ = run_job(client, "candidate-discovery", candidates("Gutter Tank", "Roof Cistern"))
    assert first["id"] == r.json()["id"]
    assert "household rainwater harvesting" in first["input"]["instructions"]
    discover(client)
    run_job(client, "candidate-assessment", strong_assessment(cost=0.6))
    assert discover(client)["prioritised"] == []  # waits for every assessment
    run_job(client, "candidate-assessment", strong_assessment(cost=1.0))
    step = discover(client)
    [(best,)] = sql("SELECT project_id FROM assessments ORDER BY composite DESC LIMIT 1")
    assert {"project_id": best, "picked_by_job": first["id"]} in step["prioritised"]
    assert {"project_id": best, "admitted": True} in step["prioritised"]
    assert sql("SELECT id FROM projects WHERE status = 'active'") == [(best,)]
    client.post(f"/projects/{best}/priority", json={"priority": False})
    assert discover(client)["prioritised"] == []  # picked once
    assert client.post("/categories/9999/discover", json={"focus": "x" * 5}).status_code == 404


def test_design_sources_are_listed_for_archiving_once(client):
    from psycopg.types.json import Jsonb

    pid = project(client)
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'design', %s)",
        pid, Jsonb(BUILD["design"]))
    pending = client.get("/archives/pending").json()
    assert [(p["kind"], p["source_uri"], p["revision"]) for p in pending] == [
        ("git", "https://github.com/example/filter", "abc123"),
        ("file", "https://example.org/drawing.pdf", "")]
    r = client.post("/archives", json={
        "project_id": pid, "source_uri": "https://github.com/example/filter", "kind": "git",
        "revision": "abc123", "resolved_revision": "abc123" + "0" * 34,
        "licence": "CERN-OHL", "status": "archived", "path": "/x.tar.gz", "bytes": 10,
        "sha256": "a" * 64})
    assert r.status_code == 200, r.text
    client.post("/archives", json={
        "project_id": pid, "source_uri": "https://example.org/drawing.pdf", "kind": "file",
        "status": "failed", "note": "timeout"})
    assert client.get("/archives/pending").json() == []
    sql("UPDATE design_archives SET created_at = NOW() - INTERVAL '2 days' "
        "WHERE status = 'failed'")
    assert [p["kind"] for p in client.get("/archives/pending").json()] == ["file"]  # retried
    record = client.get(f"/projects/{pid}/record").json()
    assert {a["status"] for a in record["archives"]} == {"archived", "failed"}


def test_unlicensed_design_files_get_one_more_try_under_the_project_licence(client):
    from psycopg.types.json import Jsonb

    pid = project(client)
    design = {"files": [{"name": "Drawing", "uri": "https://example.org/drawing.pdf",
                         "licence": "unknown"}]}
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'design', %s)",
        pid, Jsonb(design))
    skipped = "no open or non-commercial licence reported; kept as a link"
    client.post("/archives", json={
        "project_id": pid, "source_uri": "https://example.org/drawing.pdf", "kind": "file",
        "licence": "unknown", "status": "skipped",
        "note": skipped + " (non-commercial weighed)"})
    assert client.get("/archives/pending").json() == []  # no open project licence: settled

    sql("INSERT INTO source_checks (project_id, licence, licence_class, repository) "
        "VALUES (%s, 'CC-BY-SA-4.0', 'share-alike', 'https://github.com/example/filter')", pid)
    [item] = client.get("/archives/pending").json()
    assert item["project_licence"] == "CC-BY-SA-4.0"
    assert item["project_origins"][0] == "https://github.com/example/filter"

    client.post("/archives", json={
        "project_id": pid, "source_uri": "https://example.org/drawing.pdf", "kind": "file",
        "licence": "unknown", "status": "skipped",
        "note": skipped + " (project licence weighed) (non-commercial weighed)"})
    assert client.get("/archives/pending").json() == []  # weighed once: settled


def test_licence_skips_from_before_non_commercial_copies_get_one_more_try(client):
    from psycopg.types.json import Jsonb

    pid = project(client)
    design = {"files": [{"name": "Drawing", "uri": "https://example.org/drawing.pdf",
                         "licence": "CC BY-NC-SA 4.0"}]}
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'design', %s)",
        pid, Jsonb(design))
    record = {"project_id": pid, "source_uri": "https://example.org/drawing.pdf",
              "kind": "file", "licence": "CC BY-NC-SA 4.0", "status": "skipped",
              "note": "no open licence reported; kept as a link"}
    client.post("/archives", json=record)
    [item] = client.get("/archives/pending").json()
    assert item["licence"] == "CC BY-NC-SA 4.0"
    client.post("/archives", json={**record, "note": "no open or non-commercial licence "
                                   "reported; kept as a link (non-commercial weighed)"})
    assert client.get("/archives/pending").json() == []
    # A non-commercial project licence covers the project's own files too.
    sql("INSERT INTO source_checks (project_id, licence, licence_class, repository) "
        "VALUES (%s, 'CC-BY-NC-4.0', 'non-commercial', 'https://github.com/example/filter')",
        pid)
    sql("UPDATE design_archives SET licence = 'unknown'")
    [item] = client.get("/archives/pending").json()
    assert item["project_licence"] == "CC-BY-NC-4.0"


def test_a_non_commercial_source_check_is_accepted(client):
    pid = project(client)
    r = client.post(f"/projects/{pid}/check", json={
        "licence": "CC BY-NC-SA 4.0", "licence_class": "non-commercial"})
    assert r.status_code == 200, r.text


def test_build_instructions_cover_software_projects():
    import research

    project = {"name": "Open Food Facts", "code": "c3-off", "category": "Food",
               "summary": "An open food database.", "sources": []}
    for section in research.BUILD_SECTIONS:
        assert "software or data" in research.build_input(project, section)["instructions"]


# ---------------------------------------------------------------------------
# Taxonomy: 13 needs and nine technical domains (directive 2026-12-14; three added 2026-12-27)
# ---------------------------------------------------------------------------


def complete(client, job, output):
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": output})
    assert r.status_code == 200, r.text
    return r


def domain_candidate(name="Solar Water Pump", category="Energy"):
    """A candidate filed under a technical domain (no research generates one)."""
    slug = research_slug(name)
    [(pid,)] = sql("INSERT INTO projects (code, name, domain, summary, status, category_id, "
                   "source_uris) VALUES (%s, %s, 'energy', %s, 'candidate', %s, %s) RETURNING id",
                   slug, name, f"{name} is an open design.", category_id(category),
                   json.dumps([f"https://example.org/{slug}"]))
    return pid


def test_the_taxonomy_has_13_needs_and_nine_technical_domains(client):
    assert dict(sql("SELECT track, count(*) FROM need_categories GROUP BY 1")) == {
        "need": 13, "domain": 9, "retired": 13}
    # Needs consolidation 2026-12-22 (migration 037): the layers and their needs.
    assert sql("SELECT layer, name FROM need_categories WHERE track = 'need' AND layer <> 2 "
               "ORDER BY layer, name") == [
        (1, "Air and breathing"), (1, "Clothing and bodily protection"), (1, "Food and nutrition"),
        (1, "Sanitation and hygiene"), (1, "Shelter, comfort and rest"), (1, "Water"),
        (3, "Communication and social connection"), (4, "Productive autonomy"),
        (5, "Learning, knowledge and creativity")]
    assert sorted(n for (n,) in sql("SELECT name FROM need_categories WHERE track = 'domain'")) == [
        "Agriculture and food", "Buildings and construction", "Energy",
        "Information, computing and communications", "Manufacturing and fabrication",
        "Materials and resource processing", "Measurement, instrumentation and control",
        "Transport and logistics", "Water and sanitation"]
    assert sql("SELECT layer, name FROM need_categories WHERE track = 'need' AND layer = 2 "
               "ORDER BY id") == [
        (2, "Physical and mental health"), (2, "Personal safety and protection"),
        (2, "Mobility and accessibility"), (2, "Environmental integrity")]
    successors = dict(sql("SELECT c.name, s.name FROM need_categories c LEFT JOIN "
                          "need_categories s ON s.id = c.successor_id WHERE c.track = 'retired'"))
    assert successors["Reproductive and early-life needs"] == "Physical and mental health"
    assert successors["Computing and open data"] == "Information, computing and communications"
    assert successors["Sleep and rest"] == "Shelter, comfort and rest"
    assert successors["Community and participation"] == "Communication and social connection"
    assert successors["Creativity and discovery"] == "Learning, knowledge and creativity"
    assert successors["Economic and livelihood security"] is None
    assert successors["Meaning and purposeful contribution"] is None
    assert successors["Cold chain and storage"] is None
    assert successors["Continuity of essential services"] is None


def test_technical_domains_generate_no_research(client):
    from psycopg.types.json import Jsonb

    # Every category briefed, technical domains and retired ones included:
    # a brief starts no discovery; a capability gap does, filed under a need.
    sql("INSERT INTO need_briefs (category_id, brief) SELECT id, %s FROM need_categories",
        Jsonb(BRIEF))
    assert discover(client)["discovery"] == []
    seed_gap()
    out = discover(client)
    assert out["discovery"]
    tracks = sql("SELECT DISTINCT c.track FROM jobs j JOIN need_categories c "
                 "ON j.input->>'category_id' = c.id::text WHERE j.status = 'queued'")
    assert tracks == [("need",)]


def test_domain_projects_are_screened_on_the_needs_they_serve(client):
    import research

    domain_candidate()
    discover(client)
    job = claim(client, APOLLO, ["candidate-assessment"]).json()["job"]
    assert job["priority"] == research.DOMAIN_ASSESSMENT_PRIORITY
    assert job["input"]["track"] == "domain" and len(job["input"]["serves_options"]) == 10
    assert '"serves"' in job["input"]["output_format"]
    output = strong_assessment()
    # An old name counts as its successor; an unknown name is dropped.
    output["assessment"]["serves"] = ["Physical and mental health", "Water", "Not a category",
                                      "Environmental stability and resource security"]
    r = complete(client, job, output)
    [(level, serves, score)] = sql("SELECT maslow_level, serves, score FROM projects")
    assert level == 1  # Water is layer 1, the most basic it serves
    assert serves == ["Physical and mental health", "Water", "Environmental integrity"]
    assert score == r.json()["composite"] == research.composite_score(
        1, output["assessment"]["scores"])
    row = client.get("/catalogue").json()["projects"][0]
    assert (row["track"], row["layer"], row["serves"]) == ("domain", 1, serves)


@pytest.mark.parametrize("serves", [[], ["Not a category"], ["Continuity of essential services"]])
def test_a_domain_screening_must_say_what_it_serves(client, serves):
    domain_candidate()
    discover(client)
    output = strong_assessment()
    output["assessment"]["serves"] = serves
    job = claim(client, APOLLO, ["candidate-assessment"]).json()["job"]
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": output})
    assert r.status_code == 422
    assert sql("SELECT count(*) FROM assessments") == [(0,)]


def test_a_graph_project_serving_only_a_domain_keeps_its_stored_layer(client, monkeypatch):
    """A project whose capability serves only a technical domain has no
    layer from the graph: its assessment uses the stored one, and fails
    cleanly (422) when there is none (AC job 1802, 2026-12-20)."""
    import main
    import research

    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    discover(client)
    job = claim(client, APOLLO, ["candidate-assessment"]).json()["job"]
    [(pid,)] = sql("SELECT id FROM projects")
    monkeypatch.setattr(main, "_served",
                        lambda cur, project_id: {"serves": [], "layer": None, "graph": True})
    sql("UPDATE projects SET maslow_level = 2 WHERE id = %s", pid)
    output = strong_assessment()
    r = complete(client, job, output)
    assert r.json()["composite"] == research.composite_score(2, output["assessment"]["scores"])
    assert sql("SELECT maslow_level FROM projects") == [(2,)]


def test_jobs_brief_leaves_out_payloads(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    discover(client)
    full = client.get("/jobs").json()
    brief = client.get("/jobs", params={"brief": "true"}).json()
    assert full and len(brief) == len(full)
    assert "input" in full[0] and "output" in full[0]
    assert not {"input", "output", "error"} & set(brief[0])
    assert brief[0]["id"] == full[0]["id"] and brief[0]["status"] == full[0]["status"]
    pid = next(j["project_id"] for j in full if j["project_id"] is not None)
    one = client.get("/jobs", params={"project_id": pid}).json()
    assert one and all(j["project_id"] == pid for j in one) and "output" in one[0]
    assert client.get("/jobs", params={"project_id": 999999}).json() == []


def test_a_need_screening_ignores_serves(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    discover(client)
    output = strong_assessment()
    output["assessment"]["serves"] = ["Water"]
    jobs = [claim(client, APOLLO, ["candidate-assessment"]).json()["job"]]
    assert "track" not in jobs[0]["input"]
    complete(client, jobs[0], output)
    assert sql("SELECT maslow_level, serves FROM projects") == [(1, [])]


def test_the_graph_uses_the_current_taxonomy(client):
    result = post_graph(client, {
        "origin": "maintainer", "proposed_by": "maintainer",
        "capabilities": [{"code": "keep-food-cool", "name": "Keep food cool"}],
        "links": [{"capability": "keep-food-cool", "category": "Cold chain and storage"},
                  {"capability": "keep-food-cool", "category": "Fabrication and tools"}]})
    assert any("Cold chain and storage" in s for s in result["skipped"])
    assert sql("SELECT c.name FROM capability_links l JOIN need_categories c "
               "ON c.id = l.category_id") == [("Manufacturing and fabrication",)]


def test_software_categories_are_claimed_and_admitted_last(client):
    import research
    computing = category_id("Computing and open data")  # retired 2026-12-14
    soft = project(client, code="SOFT-1")
    hard = project(client, code="HARD-1")
    # Filed under its successor; the earlier primary category is a listing.
    sql("UPDATE projects SET category_id = %s WHERE id = %s",
        category_id("Information, computing and communications"), soft)
    sql("INSERT INTO project_categories (project_id, category_id, reason) VALUES (%s, %s, %s)",
        soft, computing, research.FORMER_PRIMARY)
    sql("INSERT INTO project_categories (project_id, category_id, reason) VALUES (%s, %s, %s)",
        hard, computing, "found again by discovery job 1")
    sql("UPDATE projects SET category_id = %s WHERE id = %s", category_id(), hard)
    soft_job = job(client, "literature-collection", soft)
    hard_job = job(client, "literature-collection", hard)
    [(by_category,)] = sql(
        "INSERT INTO jobs (job_type, worker, priority, input) "
        "VALUES ('literature-collection', 'unassigned', 0.5, %s) RETURNING id",
        json.dumps({"category_id": category_id("Finance and payments")}))
    # The software jobs are older and a little higher, but still go last.
    sql("UPDATE jobs SET priority = 0.6, created_at = NOW() - INTERVAL '1 day' "
        "WHERE id IN (%s, %s)", soft_job, by_category)
    sql("UPDATE jobs SET priority = 0.5 WHERE id = %s", hard_job)
    order = [claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"]
             for _ in range(3)]
    assert order[0] == hard_job and set(order[1:]) == {soft_job, by_category}
    # A maintainer priority still comes first.
    sql("UPDATE jobs SET status = 'queued', worker = 'unassigned'")
    sql("UPDATE projects SET priority = TRUE WHERE id = %s", soft)
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == soft_job
    # Knowledge capture in a software category is not put behind.
    sql("UPDATE jobs SET status = 'queued', worker = 'unassigned'")
    sql("UPDATE projects SET priority = FALSE")
    kiwix = project(client, code="c151-kiwix")
    sql("UPDATE projects SET category_id = %s, form = 'knowledge' WHERE id = %s", computing, kiwix)
    kiwix_job = job(client, "literature-collection", kiwix)
    sql("UPDATE jobs SET priority = 0.55, created_at = NOW() - INTERVAL '2 days' "
        "WHERE id = %s", kiwix_job)
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == kiwix_job
    # The form decides once it is set: software anywhere goes behind, a
    # hardware design in a former software category does not.
    sql("UPDATE jobs SET status = 'queued', worker = 'unassigned'")
    sql("UPDATE projects SET form = 'hardware' WHERE id = %s", soft)
    sql("UPDATE projects SET form = 'software' WHERE id = %s", hard)
    order = [claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"]
             for _ in range(4)]
    assert set(order[:2]) == {soft_job, kiwix_job} and order[3] == hard_job
    # Admission: behind other candidates; a technical domain gets no bump.
    assert research.admission_attention(True) < 0
    assert research.admission_attention(False) == 0.0


def test_the_briefly_deployed_sensing_category_is_removed(client):
    sql("INSERT INTO need_categories (layer, name, scope, track) "
        "VALUES (2, 'Sensing and monitoring', 'x', 'need')")
    discover(client)  # queues its brief
    assert sql("SELECT count(*) FROM jobs j JOIN need_categories c "
               "ON j.input->>'category_id' = c.id::text "
               "WHERE c.name = 'Sensing and monitoring'") == [(1,)]
    sql((ROOT / "database" / "migrations" / "008_drop_sensing.sql").read_text())
    assert sql("SELECT count(*) FROM need_categories "
               "WHERE name = 'Sensing and monitoring'") == [(0,)]
    assert sql("SELECT count(*) FROM jobs WHERE job_type = 'need-brief'") == [(FOCUS_CATEGORIES,)]


def test_a_technology_may_serve_capabilities_beside_its_own(client):
    """Secondary capabilities (migration 038): the maintainer's are stored and
    exported, an agent's is held, and one is rejected as a relation is."""
    pump_graph(client)
    own = {i["code"]: i["capability"]
           for i in client.get("/graph/export?candidates=true").json()["implementations"]}
    assert own["centrifugal-pump"] == "pumping" and own["sand-casting"] != "precision-turning"
    r = post_graph(client, {**MAINTAINER, "secondary": [
        {"technology": "sand-casting", "capability": "precision-turning", "note": "castings are turned"},
        {"technology": "centrifugal-pump", "capability": "pumping"},
        {"technology": "no-such", "capability": "pumping"},
        {"technology": "centrifugal-pump", "capability": "no-such"}]})
    assert r["counts"]["technology_capabilities_created"] == 1
    why = " | ".join(r["skipped"])
    assert "it is the capability the technology is filed under" in why
    assert "no-such is not a live technology" in why and "no-such is not a live capability" in why
    rows = client.get("/graph/export?candidates=true").json()["secondary"]
    assert [(x["technology"], x["capability"], x["note"]) for x in rows] == [
        ("sand-casting", "precision-turning", "castings are turned")]
    # A design names a technology; it has no secondary capabilities of its own.
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pump-design", "capability": "pumping", "name": "A pump design",
         "technology": "centrifugal-pump"}]})
    r = post_graph(client, {**MAINTAINER, "secondary": [
        {"technology": "pump-design", "capability": "precision-turning"}]})
    assert "pump-design is not a live technology" in " | ".join(r["skipped"])
    # An agent's is held for the maintainer, never applied.
    r = post_graph(client, {**AGENT, "secondary": [
        {"technology": "centrifugal-pump", "capability": "precision-turning"}]})
    assert r["quarantined"] == ["secondary capability centrifugal-pump -> precision-turning"]
    assert sql("SELECT count(*) FROM technology_capabilities")[0][0] == 1
    # Posted again it is updated, not repeated; rejected, it leaves the export.
    r = post_graph(client, {**MAINTAINER, "secondary": [
        {"technology": "sand-casting", "capability": "precision-turning", "note": "castings are machined"}]})
    assert r["counts"]["technology_capabilities_updated"] == 1
    one = client.get("/graph/export?candidates=true").json()["secondary"][0]
    assert one["note"] == "castings are machined"
    decide = {"decision": "rejected", "note": "not so"}
    assert client.post(f"/graph/secondary/{one['id']}/decision", json=decide,
                       headers={"X-AC-Maintainer": ""}).status_code == 403
    assert client.post(f"/graph/secondary/{one['id']}/decision", json=decide).json()["status"] == "rejected"
    assert client.get("/graph/export?candidates=true").json()["secondary"] == []
    # The migration may run again.
    with psycopg.connect(DB_URL) as conn:
        conn.execute((ROOT / "database" / "migrations" / "038_secondary_capabilities.sql").read_text())
    assert sql("SELECT count(*) FROM technology_capabilities")[0][0] == 1


def test_seed_migrations_do_not_bring_old_categories_back(client):
    before = sql("SELECT id, name, track FROM need_categories ORDER BY id")
    for name in ("004_research_pipeline.sql", "006_enablers.sql", "007_more_enablers.sql",
                 "031_taxonomy.sql", "037_needs_consolidation.sql"):
        with psycopg.connect(DB_URL) as conn:
            conn.execute((ROOT / "database" / "migrations" / name).read_text())
    assert sql("SELECT id, name, track FROM need_categories ORDER BY id") == before


# ---------------------------------------------------------------------------
# Climates (policy section 2b)
# ---------------------------------------------------------------------------


def test_cold_climates_are_asked_for_and_recorded(client):
    discover(client)
    [(brief,)] = sql("SELECT input FROM jobs WHERE job_type = 'need-brief' ORDER BY id LIMIT 1")
    assert "Scandinavia" in brief["instructions"]
    sql("DELETE FROM jobs")
    pid = admitted_project(client)
    [(discovery,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-discovery' "
                         "ORDER BY id LIMIT 1")
    assert "at least 2 that work year-round in cold climates" in discovery["instructions"]
    # The screening's climates: unknown groups dropped, CLIMATES order.
    assert sql("SELECT climates FROM projects") == [([],)]
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    output = review_output("build")
    output["review"]["climates"] = ["Cold", "temperate", "lunar"]
    run_job(client, "project-review", output)
    assert client.get("/catalogue").json()["projects"][0]["climates"] == ["temperate", "cold"]
    assert client.get(f"/projects/{pid}/record").json()["project"]["climates"] == [
        "temperate", "cold"]


def test_screening_records_climates(client):
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))
    discover(client)
    job = claim(client, APOLLO, ["candidate-assessment"]).json()["job"]
    assert "Alaska" in job["input"]["instructions"] and '"climates"' in job["input"]["output_format"]
    output = strong_assessment()
    output["assessment"]["climates"] = ["polar", "tropical"]
    complete(client, job, output)
    assert sql("SELECT climates FROM projects") == [(["tropical", "polar"],)]


# ---------------------------------------------------------------------------
# Stage 2: the modular set (policy section 4e)
# ---------------------------------------------------------------------------


def screened(n, category="Water", prefix="P"):
    """n assessed projects in a category, inserted directly."""
    from psycopg.types.json import Jsonb

    [(cid,)] = sql("SELECT id FROM need_categories WHERE name = %s", category)
    for i in range(n):
        [(pid,)] = sql(
            "INSERT INTO projects (code, name, maslow_level, domain, status, category_id, "
            "summary, score) VALUES (%s, %s, 1, %s, 'candidate', %s, 'An open design.', 0.6) "
            "RETURNING id", f"{prefix.lower()}-{category[:5].lower()}-{i}",
            f"{prefix} {category} {i}", category, cid)
        sql("INSERT INTO assessments (project_id, rubric_version, scores, composite, "
            "requirements, rationale) VALUES (%s, 'rubric-v1', %s, 0.6, %s, 'ok')",
            pid, Jsonb({"evidence": 0.5}), Jsonb({}))
    return cid


STANDARD = {"code": "DC Bus 24V", "name": "24 V DC bus", "kind": "Electrical",
            "spec": "24 V nominal DC, XT60 connectors, 20 A fuse per branch.",
            "rationale": "Cheap, safe extra-low voltage; parts sold worldwide."}


def module_out(code="solar-pump", standard="dc-bus-24v", projects=("P Water 0",)):
    return {"summary": "s", "modules": [{
        "code": code, "name": "Solar pump stage", "kind": "Hardware",
        "purpose": "Lifts water from a well using DC power.",
        "interfaces": [{"standard": standard, "role": "consumes"}],
        "bom": [{"part": "DC pump", "quantity": 1, "unit_cost_eu": 80,
                 "unit_cost_low_income": 45}],
        "cost_eu": 120, "cost_low_income": 70, "maturity": "tested",
        "source_projects": list(projects),
        "new_standards": [{"code": "pipe-32", "name": "32 mm pipe", "kind": "fluid",
                           "spec": "32 mm OD HDPE, compression fittings.",
                           "rationale": "Common worldwide."}]}]}


def system_out():
    return {"summary": "s", "systems": [{
        "code": "water", "name": "Household water", "purpose": "Safe water for a family.",
        "modules": [{"module": "solar-pump", "quantity": 1}],
        "calculations": [{"name": "Daily demand", "result": "120 L/day",
                          "code": "print(6 * 20)", "label": "calculated"}],
        "cost_eu": 300, "cost_low_income": 150, "missing_modules": ["chlorine doser"]}]}


def roadmap_out():
    return {"summary": "s", "roadmap": {
        "summary": "Start with power, then water, then trials.",
        "steps": [{"title": "Settle the DC bus", "kind": "standard", "refs": ["dc-bus-24v"]},
                  {"title": "Trial the pump in summer", "kind": "trial",
                   "refs": ["solar-pump"], "depends_on": [1], "season": "summer",
                   "target_climates": ["Temperate", "moon"], "cost_eu": 200}]}}


def verify_standards():
    """Mark every standard's current spec verified (as a verification would)."""
    sql("UPDATE standards SET verified_at = NOW(), verified_hash = "
        "left(encode(sha256(convert_to(spec, 'UTF8')), 'hex'), 16)")
    sql("UPDATE jobs SET status = 'completed' WHERE job_type = 'standard-verification'")


def approve_first_standard(client):
    verify_standards()
    sid = client.get("/standards").json()[0]["id"]
    r = client.post(f"/standards/{sid}/decision", json={"decision": "approved", "note": "ok"})
    assert r.json()["status"] == "approved"


def test_standards_start_once_enough_projects_are_screened(client):
    import modular

    screened(9)
    assert discover(client)["modular"] == []
    screened(1, prefix="Q")
    [job] = discover(client)["modular"]
    assert job["unit_key"] == f"standards-synthesis:{modular.month()}"
    assert discover(client)["modular"] == []  # once a month
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'standards-synthesis'")
    assert len(payload["projects"]) == 10 and "Global Village" in payload["instructions"]


def test_modules_wait_for_an_approved_standard(client):
    screened(10)
    discover(client)
    _, r = run_job(client, "standards-synthesis", {"summary": "s", "standards": [
        STANDARD, {**STANDARD, "code": "lora-node", "name": "LoRa sensor node"}]})
    assert r.status_code == 200, r.text
    step = discover(client)["modular"]  # verifications only: nothing approved yet
    assert {j["job_type"] for j in step} == {"standard-verification"} and len(step) == 2
    standards = client.get("/standards").json()
    assert {s["code"]: s["status"] for s in standards} == {
        "dc-bus-24v": "proposed", "lora-node": "proposed"}
    assert standards[0]["kind"] == "electrical"
    approve_first_standard(client)
    [job] = discover(client)["modular"]
    assert job["unit_key"].startswith("module-synthesis:category:")
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'module-synthesis'")
    assert [s["code"] for s in payload["approved_standards"]] == ["dc-bus-24v"]
    assert payload["domain"] == "Water" and len(payload["projects"]) == 10


def test_a_decided_standard_is_not_overwritten(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    approve_first_standard(client)
    job_id = client.post("/jobs", json={"project_id": project(client, code="JOB-HOLDER"), "job_type": "standards-synthesis",
                                        "input": {}}).json()["id"]
    claim(client, APOLLO, ["standards-synthesis"])
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "standards": [{**STANDARD, "spec": "48 V instead, a new idea."}]}})
    assert r.status_code == 200, r.text
    [standard] = client.get("/standards").json()
    assert standard["status"] == "approved" and standard["spec"].startswith("24 V")


def test_modules_are_upserted_and_keep_trial_maturity(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    approve_first_standard(client)
    discover(client)
    _, r = run_job(client, "module-synthesis", module_out())
    assert r.status_code == 200, r.text
    [module] = client.get("/modules").json()
    assert module["maturity"] == "concept"  # a model cannot claim "tested"
    assert module["standards"] == ["dc-bus-24v"] and len(module["projects"]) == 1
    assert module["cost_low_income"] == 70 and module["spec"]["domains"] == ["Water"]
    assert {s["code"] for s in client.get("/standards").json()} == {"dc-bus-24v", "pipe-32"}
    # Trials later mark it tested; a re-synthesis keeps that and merges projects.
    sql("UPDATE modules SET maturity = 'tested'")
    [(cid,)] = sql("SELECT id FROM need_categories WHERE name = 'Water'")
    job_id = client.post("/jobs", json={
        "project_id": project(client, code="JOB-HOLDER"), "job_type": "module-synthesis",
        "input": {"category_id": cid, "domain": "Water"}}).json()["id"]
    claim(client, APOLLO, ["module-synthesis"])
    r = client.post(f"/jobs/{job_id}/complete", json={
        "worker": APOLLO, "output": module_out(projects=("P Water 1",))})
    assert r.status_code == 200, r.text
    [module] = client.get("/modules").json()
    assert module["maturity"] == "tested" and len(module["projects"]) == 2


def test_modules_on_non_commercial_designs_keep_the_licence_and_say_so(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    approve_first_standard(client)
    discover(client)
    for name, licence, cls in (("P Water 0", "CC-BY-NC-SA-4.0", "non-commercial"),
                               ("P Water 1", "GPL-3.0", "share-alike"),
                               ("P Water 2", "MIT", "open")):
        sql("INSERT INTO source_checks (project_id, licence, licence_class) "
            "SELECT id, %s, %s FROM projects WHERE name = %s", licence, cls, name)
    [base] = module_out()["modules"]
    note = "No open design of a ram pump this size is documented."
    out = {"summary": "s", "modules": [
        {**base, "code": "nc-pump", "source_projects": ["P Water 0"], "licence_note": note},
        {**base, "code": "nc-unexplained", "source_projects": ["P Water 0"]},
        {**base, "code": "nc-with-gpl", "source_projects": ["P Water 0", "P Water 1"],
         "licence_note": note},
        {**base, "code": "open-pump", "source_projects": ["P Water 2"], "licence": None}]}
    _, r = run_job(client, "module-synthesis", out)
    assert r.status_code == 200, r.text
    modules = {m["code"]: m for m in client.get("/modules").json()}
    assert set(modules) == {"nc-pump", "open-pump"}
    nc = modules["nc-pump"]["spec"]
    assert (nc["licence"], nc["non_commercial"], nc["non_commercial_sources"]) == (
        "CC-BY-NC-SA-4.0", True, ["P Water 0"])
    assert (modules["open-pump"]["spec"]["licence"],
            modules["open-pump"]["spec"]["non_commercial"]) == ("CERN-OHL-S-2.0", False)
    assert r.json()["modules"] == 2
    assert {x["code"] for x in r.json()["refused"]} == {"nc-unexplained", "nc-with-gpl"}

    # Built from a non-commercial module, a system is non-commercial too.
    job_id = client.post("/jobs", json={
        "project_id": project(client, code="JOB-HOLDER"), "job_type": "system-design",
        "input": {"scenario": "household"}}).json()["id"]
    claim(client, APOLLO, ["system-design"])
    system = system_out()
    system["systems"][0]["modules"] = [{"module": "nc-pump"}, {"module": "open-pump"}]
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": system})
    assert r.status_code == 200, r.text
    [stored] = client.get("/systems").json()
    assert stored["spec"]["non_commercial"] is True
    assert stored["spec"]["non_commercial_modules"] == ["nc-pump"]
    assert stored["spec"]["licences"] == ["CC-BY-NC-SA-4.0"]


def test_module_terms():
    import modular

    nc = {"name": "A", "licence": "CC BY-NC 4.0", "licence_class": "non-commercial"}
    ncsa = {"name": "B", "licence": "CC-BY-NC-SA-4.0", "licence_class": "non-commercial"}
    sa = {"name": "C", "licence": "CC-BY-SA-4.0", "licence_class": "share-alike"}
    assert modular.module_terms("", "", []) == {"licence": "CERN-OHL-S-2.0",
                                                "non_commercial": False}
    assert modular.module_terms("CC-BY-SA-4.0", "", [sa])["licence"] == "CC-BY-SA-4.0"
    assert modular.module_terms("", "why", [nc, ncsa])["licence"] == "CC-BY-NC-SA-4.0"
    assert "share-alike C" in modular.module_terms("", "why", [nc, sa])["refused"]
    assert "licence_note" in modular.module_terms("CC BY-NC 4.0", " ", [nc])["refused"]
    # A model naming a non-commercial licence itself is labelled so.
    assert modular.module_terms("CC BY-NC 4.0", "", [])["non_commercial"] is True


def test_systems_follow_the_module_wave_then_the_roadmap(client):
    from psycopg.types.json import Jsonb

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    approve_first_standard(client)
    discover(client)  # the module wave
    for i in range(5):
        sql("INSERT INTO modules (code, name, kind, domain, spec) VALUES (%s, %s, 'hardware', "
            "'Water', %s)", f"m{i}", f"Module {i}", Jsonb({"purpose": "x", "interfaces": []}))
    assert discover(client)["modular"] == []  # the month's module job is still queued
    run_job(client, "module-synthesis", module_out())
    systems = [j for j in discover(client)["modular"] if j["job_type"] == "system-design"]
    assert sorted(j["unit_key"].split(":")[1] for j in systems) == sorted(
        ["household", "homestead", "small-farm", "community-facility", "village"])
    _, r = run_job(client, "system-design", system_out())
    assert r.status_code == 200, r.text
    [system] = client.get("/systems").json()
    assert system["code"].endswith("-water") and system["spec"]["calculations"][0]["code"]
    assert discover(client)["modular"] == []  # four system jobs still queued
    sql("UPDATE jobs SET status = 'failed' WHERE job_type = 'system-design' AND status = 'queued'")
    client.post("/sites", json={"code": "proving-ground", "profile": {"well": "not potable"}})
    [roadmap_job] = discover(client)["modular"]
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'roadmap-revision'")
    assert payload["proving_ground"] == [{"code": "proving-ground", "well": "not potable"}]
    assert payload["systems"][0]["missing_modules"] == ["chlorine doser"]
    _, r = run_job(client, "roadmap-revision", roadmap_out())
    assert r.status_code == 200, r.text
    [road] = client.get("/roadmaps").json()
    assert road["status"] == "proposed" and road["steps"][1]["target_climates"] == ["temperate"]
    assert road["steps"][1]["depends_on"] == [1]


def test_one_approved_roadmap_at_a_time(client):
    from psycopg.types.json import Jsonb

    for v in ("202610", "202611"):
        sql("INSERT INTO roadmaps (version, summary, steps) VALUES (%s, 'plan', %s)",
            v, Jsonb([]))
    first, second = sorted(client.get("/roadmaps").json(), key=lambda r: r["version"])
    client.post(f"/roadmaps/{first['id']}/decision", json={"decision": "approved"})
    client.post(f"/roadmaps/{second['id']}/decision", json={"decision": "approved"})
    assert {r["version"]: r["status"] for r in client.get("/roadmaps").json()} == {
        "202610": "superseded", "202611": "approved"}
    assert client.post("/roadmaps/999/decision", json={"decision": "approved"}).status_code == 404


@pytest.mark.parametrize("job_type, output", [
    ("standards-synthesis", {"standards": [{**STANDARD, "spec": "short"}]}),
    ("module-synthesis", {"modules": [{"code": "x", "name": "Pump", "purpose": "Pumps water."}]}),
    ("system-design", {"systems": [{**system_out()["systems"][0], "modules": []}]}),
    ("roadmap-revision", {"roadmap": {"summary": "too short", "steps": []}}),
])
def test_invalid_stage2_results_write_nothing(client, job_type, output):
    job_id = client.post("/jobs", json={"project_id": project(client, code="JOB-HOLDER"), "job_type": job_type,
                                        "input": {}}).json()["id"]
    claim(client, APOLLO, [job_type])
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO,
                                                      "output": {"summary": "s", **output}})
    assert r.status_code == 422, r.text
    for table in ("standards", "modules", "systems", "roadmaps"):
        assert sql(f"SELECT count(*) FROM {table}") == [(0,)]


VERIFIED = {"summary": "s", "verification": {
    "outcome": "deviates", "safety_critical": False,
    "references": [{"body": "IEC", "number": "IEC 60364-4-41", "title": "Protection for safety",
                    "url": "https://webstore.iec.ch/publication/1878"}],
    "deviations": [{"reference": "IEC 60364-4-41", "deviation": "No RCD on the DC bus.",
                    "risk": "Low", "justification": "Extra-low voltage."}],
    "required_controls": ["Fuse each branch."], "recommendation": "Approve",
    "rationale": "Extra-low voltage DC; consistent apart from the listed deviation."}}


def test_standards_are_verified_before_they_can_be_approved(client):
    import modular

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    [job] = discover(client)["modular"]
    [standard] = client.get("/standards").json()
    assert job["unit_key"] == (f"standard-verification:{standard['id']}:"
                               f"{modular.spec_hash(standard['spec'])}")
    assert job["priority"] == modular.VERIFY_PRIORITY and standard["verified"] is False
    r = client.post(f"/standards/{standard['id']}/decision", json={"decision": "approved"})
    assert r.status_code == 409
    claimed, r = run_job(client, "standard-verification", VERIFIED)
    assert r.status_code == 200 and r.json()["outcome"] == "deviates", r.text
    assert "AS/NZS" in claimed["input"]["instructions"]
    [standard] = client.get("/standards").json()
    assert standard["verified"] is True
    verification = standard["verification"]
    assert verification["deviations"][0]["risk"] == "low"
    assert verification["recommendation"] == "approve"
    assert discover(client)["modular"] == [] or all(
        j["job_type"] != "standard-verification" for j in discover(client)["modular"])
    r = client.post(f"/standards/{standard['id']}/decision", json={"decision": "approved"})
    assert r.status_code == 200 and r.json()["status"] == "approved"


REVISE = {**VERIFIED, "verification": {
    **VERIFIED["verification"], "recommendation": "revise",
    "required_controls": ["Name the connector standard."]}}


def test_a_revised_proposal_is_verified_again(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    discover(client)
    run_job(client, "standard-verification", REVISE)
    # A later proposal revises the still-proposed standard's spec.
    job_id = client.post("/jobs", json={"project_id": project(client, code="JOB-HOLDER"),
                                        "job_type": "standards-synthesis", "input": {}}).json()["id"]
    claim(client, APOLLO, ["standards-synthesis"])
    client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "standards": [{**STANDARD, "spec": "48 V nominal DC, Anderson SB50."}]}})
    [standard] = client.get("/standards").json()
    assert standard["verified"] is False  # the earlier verification was of the old spec
    jobs = [j for j in discover(client)["modular"] if j["job_type"] == "standard-verification"]
    assert len(jobs) == 1
    # Rejecting needs no verification.
    r = client.post(f"/standards/{standard['id']}/decision", json={"decision": "rejected"})
    assert r.status_code == 200


def rerun_synthesis(client, standards):
    """Complete a later standards-synthesis job with these standards."""
    job_id = client.post("/jobs", json={"project_id": project(client, code="JOB-HOLDER"),
                                        "job_type": "standards-synthesis", "input": {}}).json()["id"]
    claim(client, APOLLO, ["standards-synthesis"])
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": {
        "summary": "s", "standards": standards}})
    assert r.status_code == 200, r.text


def test_synthesis_gets_the_findings_of_a_revise_verification(client):
    import modular

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [
        STANDARD, {**STANDARD, "code": "lora-node", "name": "LoRa sensor node"}]})
    discover(client)
    run_job(client, "standard-verification", REVISE)
    run_job(client, "standard-verification", VERIFIED)
    sql("UPDATE jobs SET unit_key = 'last-month' WHERE job_type = 'standards-synthesis'")
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'standards-synthesis' "
                       "AND status = 'queued'")
    entries = {s["code"]: s for s in payload["existing_standards"]}
    revise = [e for e in entries.values() if "verification" in e]
    held = [e for e in entries.values() if e.get("held")]
    assert len(revise) == 1 and len(held) == 1
    assert revise[0]["verification"]["required_controls"] == ["Name the connector standard."]
    assert revise[0]["verification"]["deviations"][0]["risk"] == "low"
    # The one verified for approval is held: a synthesis does not rewrite it.
    _, r = run_job(client, "standards-synthesis", {"summary": "s", "standards": [
        {**STANDARD, "code": held[0]["code"], "spec": "48 V nominal DC."},
        {**STANDARD, "code": revise[0]["code"], "spec": "24 V nominal DC, XT60 (IEC 61984)."}]})
    assert r.status_code == 200, r.text
    after = {s["code"]: s for s in client.get("/standards").json()}
    assert after[held[0]["code"]]["spec"] == held[0]["spec"]
    assert after[held[0]["code"]]["verified"] is True
    assert after[revise[0]["code"]]["spec"].endswith("(IEC 61984).")
    assert modular.spec_hash(after[revise[0]["code"]]["spec"]) != modular.spec_hash(STANDARD["spec"])


def test_the_maintainer_revises_a_proposed_standard(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    discover(client)
    run_job(client, "standard-verification", REVISE)
    [standard] = client.get("/standards").json()
    r = client.post(f"/standards/{standard['id']}/revision", json={
        "spec": "24 V nominal DC, XT60 to IEC 61984, 20 A fuse per branch.",
        "note": "Meets the verification's controls."})
    assert r.status_code == 200, r.text
    [revised] = client.get("/standards").json()
    assert revised["spec"].startswith("24 V nominal DC, XT60 to")
    assert revised["name"] == standard["name"] and revised["rationale"] == standard["rationale"]
    assert revised["verification"] is None and revised["verified"] is False
    assert revised["revised_at"] and revised["revision_note"] == "Meets the verification's controls."
    [earlier] = revised["history"]
    assert earlier["spec"] == standard["spec"]
    assert earlier["verification"]["recommendation"] == "revise"
    # Verified again before it can be approved; a synthesis leaves it alone.
    assert client.post(f"/standards/{standard['id']}/decision",
                       json={"decision": "approved"}).status_code == 409
    jobs = [j for j in discover(client)["modular"] if j["job_type"] == "standard-verification"]
    assert len(jobs) == 1
    rerun_synthesis(client, [{**STANDARD, "spec": "12 V nominal DC instead."}])
    assert client.get("/standards").json()[0]["spec"].startswith("24 V nominal DC, XT60 to")
    run_job(client, "standard-verification", VERIFIED)
    assert client.post(f"/standards/{standard['id']}/decision",
                       json={"decision": "approved"}).status_code == 200
    # A decided standard is not revised in place.
    r = client.post(f"/standards/{standard['id']}/revision", json={"spec": "48 V nominal DC."})
    assert r.status_code == 409 and "supersedes" in r.json()["detail"]
    assert client.post("/standards/999/revision", json={"spec": "48 V nominal DC."}).status_code == 404


def test_the_maintainer_proposes_a_standard(client):
    r = client.post("/standards", json={**STANDARD, "note": "No DC bus proposed yet."})
    assert r.status_code == 201, r.text
    assert r.json()["code"] == "dc-bus-24v" and r.json()["status"] == "proposed"
    assert client.post("/standards", json=STANDARD).status_code == 409  # code taken
    r = client.post("/standards", json={**STANDARD, "code": "dc-bus-48v", "supersedes": "dc-bus-24v"})
    assert r.status_code == 409  # supersedes only an approved standard
    [standard] = client.get("/standards").json()
    assert standard["revised_at"] and standard["revision_note"] == "No DC bus proposed yet."
    # Verified like any other, then a maintainer revision under a new code
    # supersedes it once approved.
    verify_standards()
    client.post(f"/standards/{standard['id']}/decision", json={"decision": "approved"})
    r = client.post("/standards", json={**STANDARD, "code": "dc-bus-48v", "name": "48 V DC bus",
                                        "spec": "48 V nominal DC, XT90.", "supersedes": "dc-bus-24v"})
    assert r.status_code == 201, r.text
    verify_standards()
    client.post(f"/standards/{r.json()['id']}/decision", json={"decision": "approved"})
    assert {s["code"]: s["status"] for s in client.get("/standards").json()} == {
        "dc-bus-24v": "superseded", "dc-bus-48v": "approved"}


def test_modules_get_an_approved_standards_whole_text(client):
    screened(10)
    spec = "24 V nominal DC. " + "Each branch fused to its cable. " * 60
    r = client.post("/standards", json={**STANDARD, "spec": spec})
    assert r.status_code == 201, r.text
    verify_standards()
    client.post(f"/standards/{r.json()['id']}/decision", json={"decision": "approved"})
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'module-synthesis' LIMIT 1")
    assert payload["approved_standards"][0]["spec"] == spec and len(spec) > 1200


def test_modules_see_pending_and_rejected_standards(client):
    screened(10)
    for code in ("dc-bus-24v", "pipe-32", "rf-433"):
        client.post("/standards", json={**STANDARD, "code": code})
    ids = {s["code"]: s["id"] for s in client.get("/standards").json()}
    verify_standards()
    client.post(f"/standards/{ids['dc-bus-24v']}/decision", json={"decision": "approved"})
    client.post(f"/standards/{ids['rf-433']}/decision",
                json={"decision": "rejected", "note": "Product-specific radio."})
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'module-synthesis' LIMIT 1")
    assert [s["code"] for s in payload["approved_standards"]] == ["dc-bus-24v"]
    assert [s["code"] for s in payload["pending_standards"]] == ["pipe-32"]
    assert payload["rejected_standards"] == [
        {"code": "rf-433", "name": STANDARD["name"], "why": "Product-specific radio."}]
    assert "pending_standards" in payload["instructions"]


def test_the_maintainer_supplies_a_verification(client):
    import modular

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    discover(client)  # a verification job is queued
    [standard] = client.get("/standards").json()
    body = {"verification": VERIFIED["verification"], "verified_by": "Claude Code for the maintainer",
            "spec_hash": modular.spec_hash(standard["spec"])}
    r = client.post(f"/standards/{standard['id']}/verification", json=body)
    assert r.status_code == 200, r.text
    assert r.json()["removed_jobs"] == 1
    assert sql("SELECT count(*) FROM jobs WHERE job_type = 'standard-verification'") == [(0,)]
    [standard] = client.get("/standards").json()
    assert standard["verified"] is True
    assert standard["verification"]["verified_by"] == "Claude Code for the maintainer"
    assert standard["verification"]["deviations"][0]["risk"] == "low"
    assert discover(client)["modular"] == [] or all(
        j["job_type"] != "standard-verification" for j in discover(client)["modular"])
    assert client.post(f"/standards/{standard['id']}/decision",
                       json={"decision": "approved"}).status_code == 200
    # Refused for a spec that has changed, or while a verification job runs.
    assert client.post(f"/standards/{standard['id']}/verification",
                       json={**body, "spec_hash": "0" * 16}).status_code == 409
    client.post("/standards", json={**STANDARD, "code": "pipe-32"})
    discover(client)
    claimed = claim(client, APOLLO, ["standard-verification"]).json()["job"]
    pipe = next(s for s in client.get("/standards").json() if s["code"] == "pipe-32")
    assert claimed["input"]["standard_id"] == pipe["id"]
    r = client.post(f"/standards/{pipe['id']}/verification",
                    json={**body, "spec_hash": modular.spec_hash(pipe["spec"])})
    assert r.status_code == 409 and "running" in r.json()["detail"]
    assert client.post("/standards/999/verification", json=body).status_code == 404


def test_one_waiting_discovery_scan_per_capability(client):
    from psycopg.types.json import Jsonb

    cap = seed_gap()
    [first] = discover(client)["discovery"]
    # A duplicate from an earlier period, then a new period while it waits.
    sql("INSERT INTO jobs (job_type, worker, status, priority, unit_key, input, created_at) "
        "VALUES ('candidate-discovery', 'unassigned', 'queued', 0.6, %s, %s, "
        "NOW() + INTERVAL '1 second')", f"candidate-discovery:capability:{cap}:0",
        Jsonb({"capability_id": cap}))
    sql("UPDATE jobs SET unit_key = %s WHERE id = %s",
        f"candidate-discovery:capability:{cap}:-1", first["id"])
    assert discover(client)["discovery"] == []
    rows = sql("SELECT id FROM jobs WHERE job_type = 'candidate-discovery' AND status = 'queued' "
               "AND input->>'capability_id' = %s", str(cap))
    assert rows == [(first["id"],)]


AUDIT_OUT = {"summary": "Water is well covered; cooking is missing.", "gaps": [
    {"title": "No clean cooking projects", "kind": "missing-need", "category": "Water",
     "reference": "Sphere: food security", "detail": "No project addresses cooking smoke.",
     "severity": "High", "action": "discover", "focus": "improved biomass cookstoves"},
    {"title": "No pump standard", "kind": "missing-standard", "category": "Proposed: Pumps",
     "reference": "GVCS", "detail": "Pumps need a shared interface.", "severity": "low",
     "action": "standard"}], "closed": []}


def test_a_monthly_audit_lists_gaps_for_the_maintainer(client):
    import modular

    screened(10)
    [job] = discover(client)["audit"]
    assert job["unit_key"] == f"catalogue-audit:{modular.month()}"
    assert discover(client)["audit"] == []  # once a month
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'catalogue-audit'")
    water = next(c for c in payload["categories"] if c["name"] == "Water")
    assert water["projects"] and "Sphere Handbook" in " ".join(payload["references"])
    assert len(payload["projects"]) == 10 and payload["previous_gaps"] == []
    _, r = run_job(client, "catalogue-audit", AUDIT_OUT)
    assert r.status_code == 200, r.text
    gaps = {g["title"]: g for g in client.get("/gaps").json()}
    cooking, pump = gaps["No clean cooking projects"], gaps["No pump standard"]
    assert cooking["severity"] == "high" and cooking["category_id"] and cooking["status"] == "proposed"
    assert pump["category_id"] is None and pump["category"] == "Proposed: Pumps"
    [audit_row] = client.get("/audits").json()
    assert audit_row["gaps"] == {"proposed": 2} and audit_row["summary"].startswith("Water")
    # Acting on a discover gap queues a discovery focused on it; ignoring
    # a standard gap records the decision only.
    r = client.post(f"/gaps/{cooking['id']}/decision", json={"decision": "approved"})
    assert r.status_code == 200 and r.json()["discovery_job"]
    [(focus_input, key)] = sql("SELECT input, unit_key FROM jobs WHERE id = %s",
                               r.json()["discovery_job"])
    assert key == f"candidate-discovery:gap:{cooking['id']}"
    assert focus_input["instructions"].startswith("Focus this search")
    assert "improved biomass cookstoves" in focus_input["instructions"]
    r = client.post(f"/gaps/{pump['id']}/decision", json={"decision": "rejected", "note": "later"})
    assert r.json()["discovery_job"] is None
    assert client.get("/gaps").json()[0]["discovery"] in ("queued", None)
    # The next audit sees the gaps and closes the one now covered.
    sql("UPDATE jobs SET unit_key = 'last-month' WHERE job_type = 'catalogue-audit'")
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'catalogue-audit' "
                       "AND status = 'queued'")
    assert {g["status"] for g in payload["previous_gaps"]} == {"approved", "rejected"}
    _, r = run_job(client, "catalogue-audit", {"summary": "Cooking found.", "gaps": [],
                                               "closed": [cooking["id"], pump["id"]]})
    assert r.json()["closed"] == 1  # an ignored gap is not closed
    statuses = {g["title"]: g["status"] for g in client.get("/gaps").json()}
    assert statuses == {"No clean cooking projects": "closed", "No pump standard": "rejected"}
    assert client.post(f"/gaps/{cooking['id']}/decision",
                       json={"decision": "approved"}).status_code == 409
    assert client.post("/gaps/999/decision", json={"decision": "approved"}).status_code == 404


def test_a_gap_discovery_is_not_folded_into_a_regular_scan(client):
    seed_gap()
    cid = category_id()
    discover(client)  # the regular scan of the pumping gap, filed under Water, is queued
    sql("INSERT INTO catalogue_audits (month, summary) VALUES ('202610', 's')")
    sql("INSERT INTO audit_gaps (audit_id, title, kind, category_id, category_name, detail, "
        "severity, action, focus) SELECT id, 'Gap', 'thin-coverage', %s, 'Water', "
        "'Too few filters.', 'high', 'discover', 'ceramic filters' FROM catalogue_audits",
        cid)
    [(gid,)] = sql("SELECT id FROM audit_gaps")
    client.post(f"/gaps/{gid}/decision", json={"decision": "approved"})
    discover(client)
    keys = [k for (k,) in sql("SELECT unit_key FROM jobs WHERE job_type = 'candidate-discovery' "
                              "AND status = 'queued' AND input->>'category_id' = %s", str(cid))]
    assert f"candidate-discovery:gap:{gid}" in keys and len(keys) == 2


def test_over_long_verification_text_is_clipped_not_rejected(client):
    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    discover(client)
    long = {**VERIFIED["verification"]}
    long["references"] = [{**long["references"][0], "relevance": "x" * 900}] * 20
    long["deviations"] = [{**long["deviations"][0], "justification": "y" * 2000}]
    _, r = run_job(client, "standard-verification", {"summary": "s", "verification": long})
    assert r.status_code == 200, r.text
    [standard] = client.get("/standards").json()
    references = standard["verification"]["references"]
    assert len(references) == 15 and len(references[0]["relevance"]) == 600
    assert len(standard["verification"]["deviations"][0]["justification"]) == 1500


@pytest.mark.parametrize("change", [
    {"outcome": "deviates", "deviations": []},
    {"outcome": "unsafe", "deviations": []},
    {"outcome": "maybe"},
    {"recommendation": "shrug"},
])
def test_verifications_must_call_out_deviations(client, change):
    job_id = client.post("/jobs", json={"project_id": project(client, code="JOB-HOLDER"),
                                        "job_type": "standard-verification",
                                        "input": {"standard_id": 1, "spec_hash": "x"}}).json()["id"]
    claim(client, APOLLO, ["standard-verification"])
    output = {"summary": "s", "verification": {**VERIFIED["verification"], **change}}
    r = client.post(f"/jobs/{job_id}/complete", json={"worker": APOLLO, "output": output})
    assert r.status_code == 422, r.text


def test_listed_deviations_make_an_aligned_verification_deviate():
    import modular

    v = modular.Verification(**{**VERIFIED["verification"], "outcome": "aligned"})
    assert v.outcome == "deviates"


def test_relations_run_monthly_and_as_the_catalogue_grows(client):
    import modular

    screened(9)
    assert discover(client)["relations"] == []
    screened(1, prefix="Q")
    [job] = discover(client)["relations"]
    assert job["unit_key"] == f"project-relations:{modular.month()}:0"
    assert discover(client)["relations"] == []
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'project-relations'")
    assert len(payload["projects"]) == 10
    assert {"code", "name", "category", "summary"} <= set(payload["projects"][0])
    screened(15, prefix="R")  # 25 assessed: the next step
    [job] = discover(client)["relations"]
    assert job["unit_key"].endswith(":1")


def test_relations_are_stored_between_known_projects(client):
    screened(10)
    discover(client)
    out = {"summary": "s", "relations": [
        {"a": "p-water-1", "b": "p-water-0", "kind": "Uses", "why": "Cut on the router."},
        {"a": "p-water-3", "b": "p-water-2", "kind": "alternative", "why": "Same need."},
        {"a": "p-water-2", "b": "nope", "kind": "enables", "why": "Unknown project."},
        {"a": "p-water-4", "b": "p-water-4", "kind": "part-of", "why": "Itself."},
    ]}
    job, r = run_job(client, "project-relations", out)
    assert r.status_code == 200, r.text
    assert r.json()["relations"] == 2 and r.json()["skipped"] == 2
    rels = client.get("/relations").json()
    assert [(x["a_code"], x["b_code"], x["kind"]) for x in rels] == [
        ("p-water-1", "p-water-0", "uses"), ("p-water-2", "p-water-3", "alternative")]
    assert rels[0]["a_name"] == "P Water 1"
    # Found again: one row, the newer reason; the next job lists it as known.
    sql("UPDATE jobs SET unit_key = 'old' WHERE id = %s", job["id"])
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'project-relations' "
                       "AND status = 'queued'")
    assert {"a": "p-water-1", "b": "p-water-0", "kind": "uses"} in payload["existing_relations"]
    _, r = run_job(client, "project-relations", {"summary": "s", "relations": [
        {"a": "p-water-1", "b": "p-water-0", "kind": "uses", "why": "A newer reason."}]})
    rels = client.get("/relations").json()
    assert len(rels) == 2 and rels[0]["why"] == "A newer reason."


@pytest.mark.parametrize("relation", [
    {"a": "x", "b": "y", "kind": "loves", "why": "Not a kind."},
    {"a": "x", "b": "y", "kind": "uses", "why": ""},
])
def test_invalid_relations_write_nothing(client, relation):
    screened(10)
    discover(client)
    job, r = run_job(client, "project-relations", {"summary": "s", "relations": [relation]})
    assert r.status_code == 422
    assert sql("SELECT status FROM jobs WHERE id = %s", job["id"]) == [("running",)]


def test_categories_list_every_category_with_its_brief(client):
    from psycopg.types.json import Jsonb

    [(cid,)] = sql("SELECT id FROM need_categories WHERE name = 'Water'")
    sql("INSERT INTO need_briefs (category_id, brief) VALUES (%s, %s)", cid, Jsonb(BRIEF))
    cats = client.get("/categories").json()  # retired categories are not listed
    assert len(cats) == 22 == sql("SELECT count(*) FROM need_categories "
                                  "WHERE track <> 'retired'")[0][0]
    water = next(c for c in cats if c["name"] == "Water")
    assert water["focus"] and water["brief"]["users"] == BRIEF["users"]
    assert all(c["brief"] is None for c in cats if c["name"] != "Water")
    assert {c["focus"] for c in cats if c["layer"] and c["layer"] > 2} == {False}
    tracks = [c["track"] for c in cats]
    assert tracks == ["need"] * 13 + ["domain"] * 9  # needs first
    assert not any(c["focus"] for c in cats if c["track"] != "need")


def test_a_licence_the_maintainer_set_survives_automatic_checks(client):
    screened(1)
    [(pid,)] = sql("SELECT id FROM projects WHERE code = 'p-water-0'")
    auto = {"links": [], "licence": "MIT", "licence_class": "open",
            "licence_source": "GitHub (verified)", "repository": "https://github.com/acme/sensor"}
    assert client.post(f"/projects/{pid}/check", json=auto).status_code == 200
    hand = {"links": [], "licence": "public domain (RWSN specification)", "licence_class": "open",
            "licence_source": "maintainer 2026-12-17: RWSN Afridev page"}
    assert client.post(f"/projects/{pid}/check", json=hand).status_code == 200
    assert client.post(f"/projects/{pid}/check", json={**auto, "archived": True}).status_code == 200
    [(licence, source, repo, archived)] = sql(
        "SELECT licence, licence_source, repository, archived FROM source_checks "
        "WHERE project_id = %s ORDER BY id DESC LIMIT 1", pid)
    assert (licence, source) == (hand["licence"], hand["licence_source"])
    assert repo == auto["repository"] and archived is True


def test_source_checks_are_due_recorded_and_shown(client):
    from psycopg.types.json import Jsonb

    screened(2)
    [(pid,)] = sql("SELECT id FROM projects WHERE code = 'p-water-0'")
    sql("UPDATE projects SET source_uris = %s WHERE id = %s",
        Jsonb(["https://github.com/o/r", "https://x.org"]), pid)
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'design', %s)",
        pid, Jsonb({"repositories": [{"url": "https://gitlab.com/g/r", "licence": "MIT"}]}))
    due = client.get("/checks/pending").json()
    assert len(due) == 2
    first = next(d for d in due if d["id"] == pid)
    assert first["urls"] == ["https://github.com/o/r", "https://x.org", "https://gitlab.com/g/r"]
    assert first["reported"] == [{"url": "https://gitlab.com/g/r", "licence": "MIT"}]

    r = client.post(f"/projects/{pid}/check", json={
        "links": [{"url": "https://x.org", "state": "broken", "status": 404}],
        "licence": "CERN-OHL-S-2.0", "licence_class": "share-alike",
        "licence_source": "GitHub (verified)", "repository": "https://github.com/o/r",
        "last_activity": "2026-05-01T00:00:00Z", "archived": False})
    assert r.status_code == 200, r.text
    assert pid not in [d["id"] for d in client.get("/checks/pending").json()]

    row = next(p for p in client.get("/catalogue").json()["projects"] if p["id"] == pid)
    assert (row["licence"], row["licence_class"], row["broken_links"]) == (
        "CERN-OHL-S-2.0", "share-alike", 1)
    other = next(p for p in client.get("/catalogue").json()["projects"] if p["id"] != pid)
    assert other["licence_class"] == "unchecked"
    record = client.get(f"/projects/{pid}/record").json()
    assert record["check"]["licence_source"] == "GitHub (verified)"
    # Module synthesis sees the class.
    import main
    with main.db() as conn, conn.cursor() as cur:
        digest = {d["name"]: d for d in main._projects_digest(cur)}
    assert digest["P Water 0"]["licence_class"] == "share-alike"
    # Due again after the period.
    sql("UPDATE source_checks SET checked_at = NOW() - INTERVAL '15 days'")
    assert pid in [d["id"] for d in client.get("/checks/pending").json()]


@pytest.mark.parametrize("body", [
    {"licence_class": "maybe"},
    {"licence_class": "open", "links": [{"url": "https://x.org", "state": "fine"}]},
])
def test_invalid_checks_are_refused(client, body):
    pid = project(client, code="CHK-1")
    assert client.post(f"/projects/{pid}/check", json=body).status_code == 422
    assert client.post("/projects/999999/check",
                       json={"licence_class": "open"}).status_code == 404


def water_progress_setup():
    """Water briefed, two screened projects: one with a complete build pack
    and an open licence, one without."""
    from psycopg.types.json import Jsonb

    cid = screened(2)
    sql("INSERT INTO need_briefs (category_id, brief) VALUES (%s, %s)", cid, Jsonb(BRIEF))
    sql("UPDATE projects SET status = 'completed' WHERE code = 'p-water-0'")
    [(pid,)] = sql("SELECT id FROM projects WHERE code = 'p-water-0'")
    sql("INSERT INTO source_checks (project_id, licence, licence_class) VALUES (%s, 'MIT', 'open')",
        pid)
    return cid


def progress_out(*items):
    return {"summary": "Close on filtration, far on volume.", "progress": list(items)}


def test_progress_is_tracked_when_what_meets_a_need_changes(client):
    cid = water_progress_setup()
    [job] = discover(client)["progress"]
    assert job["unit_key"].startswith(f"need-progress:{cid}:")
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'need-progress'")
    assert [r["text"] for r in payload["requirements"]] == BRIEF["requirements"]
    complete_project = next(p for p in payload["projects"] if p["code"] == "p-water-0")
    assert complete_project["build_pack_complete"] and complete_project["licence_class"] == "open"
    assert discover(client)["progress"] == []  # unchanged
    sql("UPDATE jobs SET status = 'completed' WHERE job_type = 'need-progress'")
    screened(1, prefix="Q")  # changed, but within the week
    assert discover(client)["progress"] == []
    sql("UPDATE jobs SET created_at = NOW() - INTERVAL '8 days' WHERE job_type = 'need-progress'")
    assert len(discover(client)["progress"]) == 1


def test_one_waiting_progress_job_per_need_is_refreshed(client):
    cid = water_progress_setup()
    [job] = discover(client)["progress"]
    # Duplicates queued before this rule, behind the first one.
    for n in (1, 2):
        sql("INSERT INTO jobs (job_type, worker, status, priority, unit_key, input, created_at) "
            "SELECT job_type, worker, status, priority, unit_key || ':dup' || %s, input, "
            "created_at + make_interval(secs => %s) FROM jobs WHERE id = %s", str(n), n, job["id"])
    screened(1, prefix="Q")  # what could meet the need changed
    assert discover(client)["progress"] == []  # refreshed, not added
    [(jid, key, payload)] = sql("SELECT id, unit_key, input FROM jobs "
                                "WHERE job_type = 'need-progress'")
    assert jid == job["id"] and key != job["unit_key"] and key.startswith(f"need-progress:{cid}:")
    assert len(payload["projects"]) == 3
    assert discover(client)["progress"] == []  # unchanged now


def test_waiting_jobs_gain_priority_with_age(client):
    import main
    import packs
    from psycopg.types.json import Jsonb
    pid = project(client)
    old, new, urgent = (job(client, project_id=pid) for _ in range(3))
    sql("UPDATE jobs SET priority = 0.53, created_at = NOW() - INTERVAL '2 days' WHERE id = %s", old)
    sql("UPDATE jobs SET priority = 0.54 WHERE id = %s", new)
    sql("UPDATE jobs SET priority = 0.90 WHERE id = %s", urgent)
    order = [claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] for _ in range(3)]
    assert order == [urgent, old, new]
    # Nothing eligible starves (maintainer 2026-12-27): past STARVE_AFTER_DAYS a
    # waiting job gains steeply, and within about a week it overtakes fresh focused work.
    requeue = lambda: sql("UPDATE jobs SET status = 'queued', worker = 'unassigned'")
    requeue()
    sql("UPDATE jobs SET input = input || %s WHERE id = %s", Jsonb({"maintainer_focus": {"focus": "now"}}), urgent)
    sql("UPDATE jobs SET created_at = NOW() - INTERVAL '6 days' WHERE id = %s", old)
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == urgent
    requeue()
    sql("UPDATE jobs SET created_at = NOW() - INTERVAL '10 days' WHERE id = %s", old)
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == old
    # Engineering first: a fresh pack review goes ahead of the most a waiting,
    # focused, top-priority job can reach.
    requeue()
    sql("UPDATE jobs SET priority = 1.0, input = input || %s, created_at = NOW() - INTERVAL '90 days' "
        "WHERE id = %s", Jsonb({"maintainer_focus": {"focus": "long ago"}}), old)
    [(review,)] = sql("INSERT INTO jobs (job_type, worker, priority, input) "
                      "VALUES ('pack-review', 'unassigned', 0.9, '{}') RETURNING id")
    assert claim(client, APOLLO, ["literature-collection", "pack-review"]).json()["job"]["id"] == review
    assert claim(client, APOLLO, ["literature-collection", "pack-review"]).json()["job"]["id"] == old
    assert main.TIER_ENGINEERING > main.TIER_ARTICLE > main.TIER_OTHER


def test_articles_go_ahead_of_research_and_behind_engineering(client):
    """Maintainer 2026-12-28: an article is claimed before any research job, however
    old, focused or urgent, and after any pack draft or pack review."""
    from psycopg.types.json import Jsonb
    pid = project(client)
    old = job(client, project_id=pid)
    sql("UPDATE jobs SET priority = 1.0, input = input || %s, created_at = NOW() - INTERVAL '90 days' "
        "WHERE id = %s", Jsonb({"maintainer_focus": {"focus": "long ago"}}), old)
    [(article,), (draft,)] = sql(
        "INSERT INTO jobs (job_type, worker, priority, input) VALUES "
        "('build-pack', 'unassigned', 0.5, '{\"format\": \"ac-article/1\", \"maintainer_focus\": {\"focus\": \"article pilot: x\"}}'), "
        "('build-pack', 'unassigned', 0.5, '{\"format\": \"ac-pack-draft/1\", \"maintainer_focus\": {\"focus\": \"pack draft x\"}}') RETURNING id")
    take = lambda: claim(client, APOLLO, ["literature-collection", "build-pack"]).json()["job"]["id"]
    assert [take(), take(), take()] == [draft, article, old]


def test_positions_are_kept_for_graph_reviews(client):
    """RESERVED_MAX positions go to capability and technology reviews at their normal priority or above, and to jobs
    marked reserved, ahead of engineering and articles (maintainer 2026-12-27, 2026-12-30); beyond that they wait
    behind engineering. Low-priority graph reviews hold no position."""
    import graph
    import main
    from psycopg.types.json import Jsonb
    marked = job(client, project_id=project(client))
    sql("UPDATE jobs SET priority = 0.95, input = input || %s WHERE id = %s",
        Jsonb({"maintainer_focus": {"focus": "phase 1 closure", "reserved": True}}), marked)
    add = lambda kind, priority, n: [sql("INSERT INTO jobs (job_type, worker, priority, input) VALUES (%s, 'unassigned', %s, %s) "
                                         "RETURNING id", kind, priority, Jsonb({"maintainer_focus": {"focus": "x"}}))[0][0]
                                     for _ in range(n)]
    low = add(graph.REVIEW, 0.5, 1)
    reviews = add(graph.REVIEW, graph.REVIEW_PRIORITY, main.RESERVED_MAX)
    packs_ = add("pack-review", 0.9, 3)
    take = lambda: claim(client, APOLLO, ["literature-collection", "pack-review", graph.REVIEW]).json()["job"]["id"]
    first = [take() for _ in range(main.RESERVED_MAX)]
    assert marked in first and set(first) - {marked} == set(reviews[:-1])
    assert take() in packs_  # every kept position is taken: the last review does not jump engineering
    sql("UPDATE jobs SET status = 'completed' WHERE id = %s", first[0])
    assert take() == reviews[-1]  # one is free again
    sql("UPDATE jobs SET status = 'completed' WHERE id = ANY(%s)", first[1:])
    assert {take(), take()} | {low[0]} == set(packs_[1:]) | set(low)  # positions free, none waiting for them
    assert take() == low[0]
    assert main.TIER_RESERVED > main.TIER_ENGINEERING


def test_progress_levels_are_capped_by_the_records(client):
    cid = water_progress_setup()
    discover(client)
    _, r = run_job(client, "need-progress", progress_out(
        {"requirement": 1, "level": "field-tested",
         "met_by": [{"code": "p-water-0", "how": "Lab test shows 99.9%."}]},
        {"requirement": 2, "level": "documented",
         "met_by": [{"code": "p-water-1", "how": "Claims 20 L/day."},
                    {"code": "made-up", "how": "?"}]},
        {"requirement": 9, "level": "designed", "met_by": []}))
    assert r.status_code == 200, r.text
    assert r.json()["requirements"] == 2 and r.json()["lowered"] == 2
    water = next(c for c in client.get("/categories").json() if c["id"] == cid)
    first, second = water["progress"]
    assert (first["level"], first["claimed"]) == ("documented", "field-tested")
    assert (second["level"], [m["code"] for m in second["met_by"]]) == ("candidate", ["p-water-1"])
    assert water["status"] == "candidates found"
    assert water["progress_summary"].startswith("Close on filtration")
    others = [c for c in client.get("/categories").json() if c["id"] != cid]
    assert {c["status"] for c in others} == {"researching"}


def test_only_the_maintainer_marks_a_need_solved_and_only_once_field_tested(client):
    from psycopg.types.json import Jsonb

    cid = water_progress_setup()
    discover(client)
    run_job(client, "need-progress", progress_out(
        {"requirement": 1, "level": "documented", "met_by": [{"code": "p-water-0"}]},
        {"requirement": 2, "level": "none"}))
    r = client.post(f"/categories/{cid}/solved", json={"solved": True})
    assert r.status_code == 409 and "field-tested" in r.json()["detail"]
    sql("INSERT INTO modules (code, name, kind, domain, maturity, spec) "
        "VALUES ('solar-filter', 'Solar filter', 'hardware', 'Water', 'tested', %s)",
        Jsonb({"purpose": "Filters water.", "domains": ["Water"]}))
    sql("UPDATE jobs SET created_at = NOW() - INTERVAL '8 days' WHERE job_type = 'need-progress'")
    discover(client)
    run_job(client, "need-progress", progress_out(
        {"requirement": 1, "level": "field-tested", "met_by": [{"code": "solar-filter"}]},
        {"requirement": 2, "level": "field-tested", "met_by": [{"code": "solar-filter"}]}))
    water = next(c for c in client.get("/categories").json() if c["id"] == cid)
    assert water["status"] == "field-tested"
    assert client.post(f"/categories/{cid}/solved",
                       json={"solved": True, "note": "Works all winter."}).status_code == 200
    water = next(c for c in client.get("/categories").json() if c["id"] == cid)
    assert water["status"] == "substantially solved" and water["solved_note"] == "Works all winter."
    client.post(f"/categories/{cid}/solved", json={"solved": False})
    water = next(c for c in client.get("/categories").json() if c["id"] == cid)
    assert water["status"] == "field-tested" and water["solved_at"] is None


def test_invalid_progress_writes_nothing(client):
    water_progress_setup()
    discover(client)
    job, r = run_job(client, "need-progress", progress_out(
        {"requirement": 1, "level": "nearly", "met_by": []}))
    assert r.status_code == 422
    assert sql("SELECT count(*) FROM need_progress") == [(0,)]


def approved_standard(client):
    """dc-bus-24v approved over a week ago, used by one module."""
    from psycopg.types.json import Jsonb

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [STANDARD]})
    approve_first_standard(client)
    sql("UPDATE standards SET decided_at = NOW() - INTERVAL '8 days'")
    sql("INSERT INTO modules (code, name, kind, domain, maturity, standards, spec) "
        "VALUES ('solar-pump', 'Solar pump', 'hardware', 'Water', 'concept', %s, %s)",
        Jsonb(["dc-bus-24v"]), Jsonb({"purpose": "Pumps.", "domains": ["Water"]}))
    sql("UPDATE jobs SET status = 'completed' WHERE status = 'queued'")
    [(sid,)] = sql("SELECT id FROM standards WHERE code = 'dc-bus-24v'")
    return sid


def test_approved_standards_get_a_monthly_fit_review(client):
    import modular

    approved_standard(client)
    sql("DELETE FROM jobs WHERE job_type = 'standards-review'")
    step = discover(client)["modular"]
    [job] = [j for j in step if j["job_type"] == "standards-review"]
    assert job["unit_key"] == f"standards-review:{modular.month()}"
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'standards-review'")
    [std] = payload["approved_standards"]
    assert std["code"] == "dc-bus-24v"
    assert std["adoption"] == {"modules": 1, "module_codes": ["solar-pump"], "systems": 0}
    assert "every module" in payload["instructions"]
    assert not [j for j in discover(client)["modular"] if j["job_type"] == "standards-review"]


def test_a_revision_supersedes_the_standard_once_approved(client):
    approved_standard(client)
    sql("DELETE FROM jobs WHERE job_type = 'standards-review'")
    discover(client)
    _, r = run_job(client, "standards-review", {"summary": "s", "reviews": [{
        "code": "dc-bus-24v", "recommendation": "revise",
        "rationale": "Most new designs use 48 V for pumps over 500 W.",
        "conflicts": [{"finding": "Three new pump projects use 48 V.", "source": "P Water 3"}],
        "revision": {**STANDARD, "code": "dc-bus-24v", "name": "24/48 V DC bus",
                     "spec": "24 V or 48 V nominal DC, XT90 above 30 A."}}]})
    assert r.status_code == 200, r.text
    assert r.json()["reviews"] == 1 and r.json()["revisions"] == 1
    standards = {s["code"]: s for s in client.get("/standards").json()}
    old = standards["dc-bus-24v"]
    [new_code] = [c for c in standards if c != "dc-bus-24v"]
    new = standards[new_code]
    assert new_code.startswith("dc-bus-24v-rev-") and new["status"] == "proposed"
    assert new["supersedes"] == "dc-bus-24v" and old["superseded_by"] == new_code
    assert old["review"]["recommendation"] == "revise"
    assert old["review"]["conflicts"][0]["source"] == "P Water 3"
    assert old["adoption"]["modules"] == 1
    # Verified, then approved: the old standard is superseded, and modules
    # are told to move over.
    verify_standards()
    r = client.post(f"/standards/{new['id']}/decision", json={"decision": "approved"})
    assert r.status_code == 200
    statuses = {s["code"]: s["status"] for s in client.get("/standards").json()}
    assert statuses == {"dc-bus-24v": "superseded", new_code: "approved"}
    sql("DELETE FROM jobs WHERE job_type = 'module-synthesis'")
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'module-synthesis' LIMIT 1")
    assert payload["superseded_standards"] == {"dc-bus-24v": new_code}
    assert [s["code"] for s in payload["approved_standards"]] == [new_code]


def test_keep_and_retire_need_no_revision(client):
    approved_standard(client)
    sql("DELETE FROM jobs WHERE job_type = 'standards-review'")
    discover(client)
    _, r = run_job(client, "standards-review", {"summary": "s", "reviews": [{
        "code": "dc-bus-24v", "recommendation": "retire", "rationale": "Nothing uses it now.",
        "revision": {**STANDARD, "code": "ignored"}}]})
    assert r.json()["revisions"] == 0
    assert [s["code"] for s in client.get("/standards").json()] == ["dc-bus-24v"]
    assert client.get("/standards").json()[0]["review"]["recommendation"] == "retire"


def test_a_revise_without_the_revision_is_refused(client):
    approved_standard(client)
    sql("DELETE FROM jobs WHERE job_type = 'standards-review'")
    discover(client)
    _, r = run_job(client, "standards-review", {"summary": "s", "reviews": [{
        "code": "dc-bus-24v", "recommendation": "revise", "rationale": "Should change."}]})
    assert r.status_code == 422


def test_approved_standards_are_not_reverified_on_a_schedule(client):
    approved_standard(client)
    sql("UPDATE standards SET verified_at = NOW() - INTERVAL '366 days'")
    assert not [j for j in discover(client)["modular"]
                if j["job_type"] == "standard-verification"]


def safety_out(verdict="ok", *hazards):
    return {"summary": "s", "safety": {"verdict": verdict,
                                       "summary": "A low-voltage solar cooker with few hazards.",
                                       "hazards": list(hazards)}}


def test_completed_build_packs_get_a_safety_review(client):
    from psycopg.types.json import Jsonb

    pid = project(client, code="SAFE-1")
    sql("UPDATE projects SET status = 'completed', summary = 'A box cooker.' WHERE id = %s", pid)
    for section in ("bom", "assembly"):
        sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, %s, %s)",
            pid, section, Jsonb({"items": [], "steps": [{"step": "Cut glass"}]}))
    [job] = discover(client)["safety"]
    assert job["unit_key"].startswith(f"safety-review:{pid}:")
    [(payload,)] = sql("SELECT input FROM jobs WHERE id = %s", job["id"])
    assert set(payload["build_pack"]) == {"bom", "assembly"}
    assert discover(client)["safety"] == []
    # The verdict is never milder than the hazards listed.
    _, r = run_job(client, "safety-review", safety_out("ok", {
        "kind": "electrical", "hazard": "Mains-powered backup heater.", "severity": "high",
        "standards": ["IEC 60335-1"], "controls": ["RCD protection"], "covered": False}))
    assert r.status_code == 200, r.text
    assert r.json()["verdict"] == "qualified-person"
    row = next(p for p in client.get("/catalogue").json()["projects"] if p["id"] == pid)
    assert row["safety"] == "qualified-person"
    record = client.get(f"/projects/{pid}/record").json()
    assert record["safety"]["hazards"][0]["standards"] == ["IEC 60335-1"]
    # A rewritten section brings a new review.
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'test', %s)",
        pid, Jsonb({"criteria": []}))
    assert len(discover(client)["safety"]) == 1


@pytest.mark.parametrize("hazard, verdict", [
    ({"kind": "heat-fire", "hazard": "Hot glass lid.", "severity": "medium", "covered": True},
     "ok"),
    ({"kind": "heat-fire", "hazard": "Hot glass lid.", "severity": "medium"}, "controls-needed"),
    ({"kind": "mechanical", "hazard": "Sharp edges.", "severity": "low"}, "ok"),
    ({"kind": "gas-combustion", "hazard": "Biogas leak.", "severity": "high", "covered": True},
     "qualified-person"),
])
def test_safety_verdict_floor(hazard, verdict):
    import research

    review = research.SafetyResult(**safety_out("ok", hazard)).safety
    assert review.verdict == verdict
    strict = research.SafetyResult(**safety_out("do-not-build", hazard)).safety
    assert strict.verdict == "do-not-build"  # never made milder


# ---------------------------------------------------------------------------
# Civilisation Capability Graph (policy section 4k)
# ---------------------------------------------------------------------------

GINGERY = {"key": "gingery-shop-from-scrap", "family": "book_manual",
           "source_type": "book_manual", "title": "Build Your Own Metal Working Shop From Scrap",
           "bibliographic": {"author": "David J. Gingery", "volumes": 7},
           "source_quality": "high", "source_authority": "established-reference"}
AC_WIKI = {"key": "ac-wiki:Precision_turning", "family": "ac-wiki", "source_type": "mediawiki",
           "title": "Precision turning", "source_authority": "established-reference"}


def turning_update(**extra):
    update = {
        "origin": "maintainer", "proposed_by": "Claude Code (claude-opus-5-5)",
        "summary": "Metalworking acceptance problem, first pass",
        "sources": [GINGERY, AC_WIKI],
        "needs": [{"code": "safe-drinking-water", "category": "water",
                   "name": "Reliable access to safe drinking water",
                   "baseline_threshold": "Microbiologically safe water, 15 l/person/day",
                   "improvements": ["lower energy", "lower labour"]}],
        "capabilities": [
            {"code": "metal-casting", "name": "Metal casting", "bootstrap_level": "B1-B2"},
            {"code": "precision-turning", "name": "Precision turning",
             "bootstrap_level": "B2", "requires": {"tools": ["cutting tools"]},
             "resilience": {"grid_dependency": "Medium", "bogus": "high"}},
            {"code": "pumping", "name": "Pumping water", "bootstrap_level": "B1"},
        ],
        "links": [
            {"capability": "pumping", "need": "safe-drinking-water"},
            {"capability": "precision-turning", "category": "Autonomy and productive capability"},
            {"capability": "precision-turning", "category": "Energy", "relevance": "supporting"},
        ],
        "dependencies": [{"capability": "precision-turning", "requires": "metal-casting",
                          "state": "SUPPORTED", "source": "gingery-shop-from-scrap",
                          "locator": "Book 2, The Metal Lathe"}],
        "implementations": [
            {"code": "gingery-lathe", "kind": "technology", "capability": "precision-turning",
             "name": "Gingery-style cast lathe", "pathway": "bootstrap",
             "bootstrap_level": "B2", "evidence_maturity": "E2-E3",
             "validation": {"built": {"answer": "Many builds documented", "state": "SUPPORTED",
                                      "source": "gingery-shop-from-scrap"},
                            "operating_duration": "unknown", "not-a-question": "x"}},
            {"code": "hand-pump-afridev", "kind": "technology", "capability": "pumping", "name": "Afridev hand pump",
             "pathway": "purchase", "bootstrap_level": "B3", "evidence_maturity": "E4"},
        ],
    }
    update.update(extra)
    return update


def post_graph(client, update):
    r = client.post("/graph/updates", json=update)
    assert r.status_code == 200, r.text
    return r.json()


def graph_id(table, code):
    return sql(f"SELECT id FROM {table} WHERE code = %s", code)[0][0]


def approve(client, kind, item_id, **extra):
    return client.post(f"/graph/{kind}/{item_id}/decision",
                       json={"decision": "approved", "decided_by": "maintainer", **extra})


def test_a_graph_update_adds_candidates_under_the_existing_taxonomy(client):
    result = post_graph(client, turning_update())
    counts = result["counts"]
    assert counts["sources_created"] == 2
    assert counts["needs_created"] == 1 and counts["capabilities_created"] == 3
    assert counts["capability_links_created"] == 3
    assert counts["capability_dependencies_created"] == 1
    assert counts["implementations_created"] == 2
    assert result["skipped"] == []
    # Everything arrives as a candidate, linked to the existing categories.
    assert {r[0] for r in sql("SELECT status FROM capabilities")} == {"candidate"}
    caps = {c["code"]: c for c in client.get("/graph/capabilities").json()}
    assert caps["precision-turning"]["serves"] == ["Energy", "Productive autonomy"]  # an old name stands for its successor
    assert caps["precision-turning"]["bootstrap"] == "B2"
    detail = client.get(f"/graph/capabilities/{caps['precision-turning']['id']}").json()
    assert detail["capability"]["resilience"]["grid_dependency"] == "medium"
    assert "bogus" not in detail["capability"]["resilience"]
    assert detail["requires"][0]["requires"] == "metal-casting"
    assert detail["requires"][0]["state"] == "SUPPORTED"
    lathe = detail["implementations"][0]
    # Claimed E2-E3, but nothing independent supports it yet: E0.
    assert lathe["evidence_maturity"]["claimed"] == "E2-E3"
    assert lathe["evidence_maturity"]["level"] == 0
    assert lathe["evidence_maturity"]["state"] == "unverified"
    assert lathe["validation"]["built"]["state"] == "SUPPORTED"
    assert lathe["validation"]["operating_duration"]["answer"] == "unknown"
    assert lathe["validation"]["independently_reproduced"]["state"] == "UNKNOWN"
    assert "not-a-question" not in lathe["validation"]
    caster = client.get(f"/graph/capabilities/{caps['metal-casting']['id']}").json()
    assert caster["required_by"][0]["capability"] == "precision-turning"


def test_the_graph_never_adds_a_category_of_its_own(client):
    before = sql("SELECT count(*) FROM need_categories")[0][0]
    result = post_graph(client, {
        "origin": "applied-commons", "proposed_by": "ac-research worker",
        "needs": [{"code": "workshop-access", "category": "Workshops", "name": "Workshop access"}],
        "capabilities": [{"code": "forging", "name": "Forging"}],
        "links": [{"capability": "forging", "category": "Metalworking"},
                  {"capability": "nothing", "category": "Water"}]})
    assert sql("SELECT count(*) FROM need_categories")[0][0] == before
    assert sql("SELECT count(*) FROM needs")[0][0] == 0
    assert len(result["skipped"]) == 3
    assert any("Workshops" in s for s in result["skipped"])


def test_an_inference_never_becomes_fact(client):
    post_graph(client, turning_update())
    result = post_graph(client, {
        "origin": "applied-commons", "proposed_by": "ac-research worker",
        "assessments": [
            # No source: kept, as INFERRED.
            {"subject_type": "implementation", "subject": "gingery-lathe",
             "attribute": "evidence_maturity", "value": "E3", "state": "SUPPORTED"},
            # Applied Commons' own wiki is not independent evidence.
            {"subject_type": "implementation", "subject": "gingery-lathe",
             "attribute": "evidence_maturity", "value": "E4", "state": "supported",
             "source": "ac-wiki:Precision_turning"},
        ]})
    assert result["counts"]["downgraded"] == 2
    states = sql("SELECT state FROM graph_assessments ORDER BY id")
    assert [s[0] for s in states] == ["INFERRED", "INFERRED"]
    assert sql("SELECT origin FROM graph_sources WHERE key = 'ac-wiki:Precision_turning'") == [
        ("applied-commons",)]
    lathe = client.get(f"/graph/capabilities/{graph_id('capabilities', 'precision-turning')}"
                       ).json()["implementations"][0]
    assert lathe["evidence_maturity"]["level"] == 0
    # An independent source does count; the lower end of a range is what it supports.
    post_graph(client, {
        "origin": "maintainer", "proposed_by": "maintainer",
        "assessments": [{"subject_type": "implementation", "subject": "gingery-lathe",
                         "attribute": "evidence_maturity", "value": "E2-E3",
                         "state": "SUPPORTED", "source": "gingery-shop-from-scrap",
                         "locator": "Book 2, foreword"}]})
    lathe = client.get(f"/graph/capabilities/{graph_id('capabilities', 'precision-turning')}"
                       ).json()["implementations"][0]
    assert lathe["evidence_maturity"]["supported"] == "E2"
    assert lathe["evidence_maturity"]["level"] == 2
    # The claim (E2-E3) is kept; above E2 it is marked as exceeding its support.
    assert lathe["evidence_maturity"]["claimed"] == "E2-E3"
    assert lathe["evidence_maturity"]["state"] == "claim exceeds support"
    # Disagreement is kept: three claims about the same attribute.
    claims = lathe["assessments"]
    assert len(claims) == 3 and all(c["conflicted"] for c in claims)


def test_decided_records_are_kept_and_gain_only_assessments(client):
    post_graph(client, turning_update())
    cap = graph_id("capabilities", "precision-turning")
    r = approve(client, "capabilities", cap)
    assert r.status_code == 200, r.text
    again = turning_update()
    again["capabilities"][1]["name"] = "Turning, renamed by a later proposal"
    again["assessments"] = [{"subject_type": "capability", "subject": "precision-turning",
                             "attribute": "bootstrap_level", "value": "B3",
                             "basis": "Needs a reasonably equipped shop for the bed."}]
    result = post_graph(client, again)
    assert result["counts"]["capabilities_kept"] == 1
    assert result["counts"]["capabilities_updated"] == 2  # the other two are still candidates
    assert sql("SELECT name FROM capabilities WHERE id = %s", cap) == [("Precision turning",)]
    assert sql("SELECT value FROM graph_assessments") == [({"min": 3, "max": 3},)]
    # A rejected link stays rejected when proposed again.
    link = sql("SELECT id FROM capability_links WHERE capability_id = %s AND relevance = "
               "'supporting'", cap)[0][0]
    r = client.post(f"/graph/links/{link}/decision", json={"decision": "rejected"})
    assert r.json()["status"] == "rejected"
    result = post_graph(client, turning_update())
    assert result["counts"]["capability_links_kept"] == 1
    assert sql("SELECT status FROM capability_links WHERE id = %s", link) == [("rejected",)]


def test_a_claim_citing_an_alias_is_stored_against_its_source(client):
    post_graph(client, turning_update())
    post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer", "sources": [
        {**GINGERY, "key": "https://example.org/gingery-shop",
         "bibliographic": {"alias_of": GINGERY["key"]}}],
        "assessments": [{"subject_type": "capability", "subject": "precision-turning",
                         "attribute": "bootstrap_level", "value": "B2", "state": "SUPPORTED",
                         "source": "https://example.org/gingery-shop"}]})
    assert sql("SELECT s.key, a.state FROM graph_assessments a "
               "JOIN graph_sources s ON s.id = a.source_id ORDER BY a.id DESC LIMIT 1") == [
        (GINGERY["key"], "SUPPORTED")]


def test_approval_follows_the_graph_and_needs_independent_checks(client):
    post_graph(client, turning_update(), )
    post_graph(client, {
        "origin": "maintainer", "proposed_by": "maintainer",
        "capabilities": [{"code": "wound-care", "name": "Wound care"},
                         {"code": "unlinked", "name": "Not linked to any need"}],
        "links": [{"capability": "wound-care", "category": "Physical and mental health"}],
        "implementations": [{"code": "pressure-dressing", "kind": "technology", "capability": "wound-care",
                             "name": "Pressure dressing", "pathway": "practice"}]})
    r = approve(client, "capabilities", graph_id("capabilities", "unlinked"))
    assert r.status_code == 409 and "link" in r.json()["detail"]
    r = approve(client, "implementations", graph_id("implementations", "gingery-lathe"))
    assert r.status_code == 409 and "capability first" in r.json()["detail"]
    # Medical: the approval names the independent check behind it.
    wound = graph_id("capabilities", "wound-care")
    assert approve(client, "capabilities", wound).status_code == 409
    r = approve(client, "capabilities", wound,
                independent_check="Hesperian, Where There Is No Doctor ch. 7, checked by a nurse")
    assert r.status_code == 200, r.text
    dressing = graph_id("implementations", "pressure-dressing")
    assert approve(client, "implementations", dressing).status_code == 409
    assert approve(client, "implementations", dressing,
                   independent_check="AC research worker").status_code == 200
    row = sql("SELECT decided_by, independent_check FROM implementations WHERE id = %s",
              dressing)
    assert row == [("maintainer", "AC research worker")]
    # Safety-critical anywhere needs the same.
    post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                        "implementations": [{"code": "lathe-3ph", "kind": "technology", "capability": "precision-turning",
                                             "name": "Three-phase lathe", "pathway": "purchase",
                                             "safety_critical": True}]})
    approve(client, "capabilities", graph_id("capabilities", "precision-turning"))
    assert approve(client, "implementations",
                   graph_id("implementations", "lathe-3ph")).status_code == 409
    assert client.post("/graph/widgets/1/decision", json={"decision": "approved"}
                       ).status_code == 404


def test_a_design_names_the_technology_it_realises(client):
    """Capability -> technology -> engineering design (semantic consolidation
    2026-12-14; kinds stated, migration 035). A design whose technology is
    unusable is not stored: it is never kept as a technology."""
    post_graph(client, turning_update())
    result = post_graph(client, {
        "origin": "maintainer", "proposed_by": "maintainer",
        "implementations": [
            {"code": "manual-turning", "kind": "technology", "capability": "precision-turning",
             "name": "Manual turning on a lathe", "pathway": "practice"},
            {"code": "open-lathe", "capability": "precision-turning", "name": "Open lathe design",
             "pathway": "fabricate", "technology": "manual-turning"},
            {"code": "chained", "capability": "precision-turning", "name": "Chained design",
             "technology": "open-lathe"},
            {"code": "itself", "capability": "precision-turning", "name": "Itself",
             "technology": "itself"},
            {"code": "nowhere", "capability": "precision-turning", "name": "Nowhere",
             "technology": "no-such-technology"},
            {"code": "unstated", "capability": "precision-turning", "name": "Unstated"}]})
    why = " | ".join(result["skipped"])
    assert len(result["skipped"]) == 4, result["skipped"]
    assert "implementation chained: a design needs the live technology it realises" in why
    assert "implementation unstated: state its kind" in why

    def kinds():
        out = client.get("/graph/export?candidates=true").json()["implementations"]
        return {i["code"]: (i["kind"], i["technology"]) for i in out}

    def technologies():
        return {code: tech for code, (_, tech) in kinds().items()}

    assert kinds() == {"gingery-lathe": ("technology", None),
                       "hand-pump-afridev": ("technology", None),
                       "manual-turning": ("technology", None),
                       "open-lathe": ("design", "manual-turning")}
    # A candidate technology can become a design of another technology.
    lathe = turning_update()["implementations"][0]
    post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                        "implementations": [{**lathe, "kind": "design",
                                             "technology": "manual-turning"}]})
    # A technology with realisations does not become a design.
    result = post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                                 "implementations": [{
                                     "code": "manual-turning", "capability": "precision-turning",
                                     "name": "Manual turning on a lathe", "pathway": "practice",
                                     "technology": "hand-pump-afridev"}]})
    assert "stays a technology" in result["skipped"][0]
    assert kinds()["manual-turning"] == ("technology", None)
    assert kinds()["gingery-lathe"] == ("design", "manual-turning")
    turning = graph_id("capabilities", "precision-turning")
    detail = client.get(f"/graph/capabilities/{turning}").json()
    assert {i["code"]: i["technology"] for i in detail["implementations"]}["open-lathe"] \
        == "manual-turning"
    # Approving the capability and the technology leaves the design a candidate.
    assert approve(client, "capabilities", turning).status_code == 200
    assert approve(client, "implementations",
                   graph_id("implementations", "manual-turning")).status_code == 200
    assert sql("SELECT status FROM implementations WHERE code = 'open-lathe'") == [("candidate",)]
    # The export carries each decision, so a later one can carry it forward.
    out = client.get("/graph/export?candidates=true").json()
    assert {c["code"]: c["decided_by"] for c in out["capabilities"]}["precision-turning"] \
        == "maintainer"
    assert {i["code"]: i["decided_at"] is not None
            for i in out["implementations"]}["manual-turning"]
    # A capability retired into another stays listed, with where it went.
    client.post(f"/graph/capabilities/{graph_id('capabilities', 'metal-casting')}/decision",
                json={"decision": "rejected", "decided_by": "maintainer",
                      "note": "Superseded: a technology of precision-turning."})
    client.post(f"/graph/capabilities/{graph_id('capabilities', 'pumping')}/decision",
                json={"decision": "rejected", "decided_by": "maintainer", "note": "Wrong."})
    out = client.get("/graph/export?candidates=true").json()
    assert [(r["code"], r["decision_note"]) for r in out["retired"]] == [
        ("metal-casting", "Superseded: a technology of precision-turning.")]
    # A rejected technology is not realised again, and the design is not
    # kept as a technology instead.
    client.post(f"/graph/implementations/{graph_id('implementations', 'hand-pump-afridev')}"
                "/decision", json={"decision": "rejected", "decided_by": "maintainer"})
    result = post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                                 "implementations": [{
                                     "code": "itself", "capability": "precision-turning",
                                     "name": "Itself", "technology": "hand-pump-afridev"}]})
    assert len(result["skipped"]) == 1 and "itself" not in technologies()


def test_a_need_shows_its_capabilities_and_gaps_by_bootstrap_level(client):
    post_graph(client, turning_update())
    need = graph_id("needs", "safe-drinking-water")
    detail = client.get(f"/graph/needs/{need}").json()
    assert detail["need"]["category"] == "Water" and detail["need"]["layer"] == 1
    assert [c["capability"] for c in detail["capabilities"]] == ["pumping"]
    assert detail["gaps"][0]["kind"] == "no approved implementation"
    # An approved, field-proven pump closes the gap, but not at B1-B2.
    approve(client, "capabilities", graph_id("capabilities", "pumping"))
    approve(client, "implementations", graph_id("implementations", "hand-pump-afridev"))
    post_graph(client, {
        "origin": "maintainer", "proposed_by": "maintainer",
        "sources": [{"key": "rwsn-afridev", "family": "rwsn", "source_type": "technical_collection",
                     "title": "Afridev hand pump specification"}],
        "assessments": [{"subject_type": "implementation", "subject": "hand-pump-afridev",
                         "attribute": "evidence_maturity", "value": 4, "state": "SUPPORTED",
                         "source": "rwsn-afridev"}]})
    assert client.get(f"/graph/needs/{need}").json()["gaps"] == []
    low = client.get(f"/graph/needs/{need}?max_bootstrap=2").json()
    assert low["gaps"][0]["within_bootstrap"] == "B2"
    assert client.get(f"/graph/needs/{need}?max_bootstrap=9").status_code == 422
    needs = client.get("/graph/needs").json()
    assert needs[0]["code"] == "safe-drinking-water" and needs[0]["capabilities"] == 1


def test_sources_keep_licence_and_redistribution_safe(client):
    post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer", "sources": [
        {"key": "where-there-is-no-doctor", "family": "hesperian", "source_type": "book_manual",
         "title": "Where There Is No Doctor", "redistribution_allowed": True},
        {"key": "appropedia:Slow_sand_filter", "family": "appropedia", "source_type": "mediawiki",
         "title": "Slow sand filter", "license_original": "CC BY-SA 4.0",
         "license_verified": True, "redistribution_allowed": True}]})
    rows = {s["key"]: s for s in client.get("/graph/sources").json()}
    assert rows["where-there-is-no-doctor"]["redistribution_allowed"] is False
    assert rows["where-there-is-no-doctor"]["license_original"] == "unknown"
    assert rows["appropedia:Slow_sand_filter"]["redistribution_allowed"] is True
    # A source is recorded once; the same key again changes nothing.
    result = post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                                 "sources": [{**GINGERY, "key": "where-there-is-no-doctor"}]})
    assert result["counts"] == {"sources_known": 1}


def test_the_export_is_self_describing_and_approved_only(client):
    post_graph(client, turning_update())
    approve(client, "capabilities", graph_id("capabilities", "pumping"))
    approve(client, "needs", graph_id("needs", "safe-drinking-water"))
    doc = client.get("/graph/export").json()
    assert doc["format"].startswith("applied-commons capability graph")
    assert doc["graph_revision"] > 0
    assert doc["scales"]["bootstrap"]["B2"] == "casting and basic machine tools"
    assert doc["scales"]["evidence_maturity"]["E0"] == "concept"
    assert len(doc["scales"]["validation_questions"]) == 12
    assert [c["code"] for c in doc["capabilities"]] == ["pumping"]
    assert [l["need"] for l in doc["links"]] == ["safe-drinking-water"]
    assert doc["implementations"] == []
    everything = client.get("/graph/export?candidates=true").json()
    assert len(everything["capabilities"]) == 3
    assert {i["capability"] for i in everything["implementations"]} == {
        "precision-turning", "pumping"}
    assert len(everything["dependencies"]) == 1


def test_bootstrap_and_maturity_ranges_parse_or_stay_unknown(client):
    import graph

    assert graph.parse_range("B2", "B", 7) == (2, 2)
    assert graph.parse_range("B1-B3", "B", 7) == (1, 3)
    assert graph.parse_range("E2–E3", "E", 5) == (2, 3)
    assert graph.parse_range([1, 3], "B", 7) == (1, 3)
    assert graph.parse_range({"min": 4}, "E", 5) == (4, 4)
    assert graph.parse_range("E9", "E", 5) is None
    assert graph.parse_range("B3-B1", "B", 7) is None
    assert graph.parse_range("unknown", "B", 7) is None
    assert graph.parse_range(True, "B", 7) is None


WOUND_CARE = {
    "origin": "maintainer", "proposed_by": "Claude Code (claude-opus-5-5)",
    "capabilities": [{"code": "wound-care", "name": "Wound care"}],
    "links": [{"capability": "wound-care", "category": "Physical and mental health"}],
    "implementations": [{"code": "pressure-dressing", "kind": "technology", "capability": "wound-care",
                         "name": "Pressure dressing", "pathway": "practice"}]}


def review_out(recommendation, *findings, maturity=None):
    return {"summary": "s", "review": {
        "recommendation": recommendation, "summary": "Checked against retrieved sources.",
        "findings": list(findings), "missing_hazards": ["Infection if dressings are reused"],
        "unchecked": [], "supported_maturity": maturity}}


def test_safety_critical_candidates_get_an_independent_review(client):
    post_graph(client, turning_update())  # nothing safety-critical or medical in it
    post_graph(client, WOUND_CARE)
    jobs = discover(client)["graph_reviews"]
    assert [j["unit_key"].split(":")[1] for j in jobs] == ["capability", "implementation"]
    assert discover(client)["graph_reviews"] == []
    job, r = run_job(client, "graph-review", review_out("approve", {
        "attribute": "Evidence Maturity", "claim": "Established first aid", "verdict": "confirmed",
        "value": "E4", "source_url": "https://www.who.int/first-aid", "locator": "p. 3"}))
    assert r.status_code == 200, r.text
    assert job["input"]["subject_type"] == "capability"
    assert "independent check" in job["input"]["instructions"]
    assert job["input"]["record"]["serves"][0]["category"] == "Physical and mental health"
    # Approval names the review as its independent check.
    wound = graph_id("capabilities", "wound-care")
    r = approve(client, "capabilities", wound)
    assert r.status_code == 200, r.text
    assert r.json()["independent_check"].startswith("graph-review 1 (job")
    # Its sourced finding is an assessment from an external source.
    assert sql("SELECT a.state, s.family, s.origin FROM graph_assessments a JOIN graph_sources s "
               "ON s.id = a.source_id WHERE a.attribute = 'evidence_maturity'") == [
        ("SUPPORTED", "who-int", "external")]
    detail = client.get(f"/graph/capabilities/{wound}").json()
    assert detail["review"]["recommendation"] == "approve"

    # The implementation's review asks for a revision: no approval on it.
    job, r = run_job(client, "graph-review", review_out("revise", {
        "attribute": "hazard", "claim": "Safe for all wounds", "verdict": "contradicted",
        "source_url": "https://www.ifrc.org/first-aid-guidelines", "note": "not for burns"}, {
        "attribute": "validation.built", "claim": "Widely used", "verdict": "confirmed"},
        maturity="E4"))
    assert r.status_code == 200, r.text
    dressing = graph_id("implementations", "pressure-dressing")
    r = approve(client, "implementations", dressing)
    assert r.status_code == 409 and "recommends revise" in r.json()["detail"]
    states = dict(sql("SELECT attribute, state FROM graph_assessments WHERE subject_type = "
                      "'implementation'"))
    assert states == {"hazard": "CONFLICTED", "validation.built": "INFERRED"}
    assert sql("SELECT supported_maturity_min FROM graph_reviews WHERE id = 2") == [(4,)]
    # A revised candidate is reviewed again; the maintainer may also name
    # another independent check.
    revised = dict(WOUND_CARE, implementations=[{**WOUND_CARE["implementations"][0],
                                                  "description": "Not for burns."}])
    post_graph(client, revised)
    assert len(discover(client)["graph_reviews"]) == 1
    r = approve(client, "implementations", dressing, independent_check="Red Cross first aid "
                "guidelines 2020, checked by the maintainer")
    assert r.status_code == 200, r.text
    assert len(client.get("/graph/reviews").json()) == 2


def test_a_graph_review_needs_a_valid_recommendation(client):
    post_graph(client, WOUND_CARE)
    discover(client)
    _, r = run_job(client, "graph-review", review_out("maybe"))
    assert r.status_code == 422


def test_a_review_finding_with_no_source_is_kept(client):
    post_graph(client, WOUND_CARE)
    discover(client)
    _, r = run_job(client, "graph-review", review_out("revise", {
        "attribute": "hazard", "claim": "Falls while servicing", "verdict": "unclear",
        "source_url": None, "source_title": None, "locator": None, "note": None}))
    assert r.status_code == 200, r.text
    assert sql("SELECT state, locator FROM graph_assessments WHERE attribute = 'hazard'") == [
        ("UNKNOWN", "")]


def test_module_results_are_trimmed_not_rejected(client):
    import modular
    import pydantic

    long = "x" * 900
    result = modular.validate(modular.MODULES, {"modules": [{
        "code": "community-server", "name": "Community server",
        "purpose": "Runs local dispatch and records for a village.",
        "interfaces": [{"standard": "ac-dc-bus-elv", "role": "uses", "detail": long}],
        "variants": {"small": "One board", "large": "A rack"},
        "bom": [{"item": "Small server", "qty": 1, "unit_cost_eu": 220}],
    }, {
        "code": "dispatch-tablet", "name": "Dispatch tablet", "purpose": "Shows the queue to staff.",
        "variants": [{"name": "rugged", "description": "IP65 case"}, "plain"],
    }]})
    first, second = result.modules
    assert len(first.interfaces[0].detail) == 500 and first.interfaces[0].role == "consumes"
    assert first.variants == ["small: One board", "large: A rack"]
    assert first.bom[0].part == "Small server" and first.bom[0].quantity == 1
    assert second.variants == ["rugged: IP65 case", "plain"]
    # A standard's spec is still refused when too long, never cut.
    with pytest.raises(pydantic.ValidationError):
        modular.StandardIn(code="ac-x-std", name="Some standard", spec="s" * 3500,
                           rationale="Because it is cheap and common.")
    assert len(modular.StandardIn(code="ac-x-std", name="N" * 300, spec="A spec of ten",
                                  rationale="Because it is cheap.").name) == 160


def test_a_module_job_sees_the_standards_as_they_are_when_claimed(client):
    from psycopg.types.json import Jsonb

    screened(10)
    discover(client)
    run_job(client, "standards-synthesis", {"summary": "s", "standards": [
        STANDARD, {**STANDARD, "code": "lora-node", "name": "LoRa sensor node"}]})
    approve_first_standard(client)
    discover(client)
    [(queued,)] = sql("SELECT input FROM jobs WHERE job_type = 'module-synthesis'")
    assert [s["code"] for s in queued["approved_standards"]] == ["dc-bus-24v"]
    assert [s["code"] for s in queued["pending_standards"]] == ["lora-node"]
    # While it waits, the maintainer approves another standard and another
    # domain's module lands.
    sql("UPDATE standards SET status = 'approved' WHERE code = 'lora-node'")
    sql("INSERT INTO modules (code, name, kind, domain, maturity, standards, spec) "
        "VALUES ('solar-pump', 'Solar pump', 'hardware', 'Energy', 'concept', %s, %s)",
        Jsonb(["dc-bus-24v"]), Jsonb({"purpose": "Pumps.", "domains": ["Energy"]}))
    job = claim(client, APOLLO, ["module-synthesis"]).json()["job"]
    assert [s["code"] for s in job["input"]["approved_standards"]] == ["dc-bus-24v", "lora-node"]
    assert "pending_standards" not in job["input"]
    assert [m["code"] for m in job["input"]["existing_modules"]] == ["solar-pump"]
    assert job["input"]["refreshed_at"].endswith("Z")
    assert job["input"]["domain"] == "Water"  # the rest of the input is kept
    [(stored,)] = sql("SELECT input FROM jobs WHERE id = %s", job["id"])
    assert stored["approved_standards"] == job["input"]["approved_standards"]


def test_design_sources_are_offered_to_public_archives_and_held_copies_kept(client):
    from psycopg.types.json import Jsonb

    pid = project(client)
    sql("INSERT INTO build_packs (project_id, section, content) VALUES (%s, 'design', %s)",
        pid, Jsonb(BUILD["design"]))
    sql("INSERT INTO source_checks (project_id, licence, licence_class, repository) "
        "VALUES (%s, 'MIT', 'open', 'https://github.com/example/filter')", pid)
    sql("INSERT INTO source_checks (project_id, licence, licence_class, repository) "
        "VALUES (%s, 'MIT', 'open', 'https://github.com/example/firmware')", pid)
    client.post("/archives", json={
        "project_id": pid, "source_uri": "https://github.com/example/filter", "kind": "git",
        "revision": "abc123", "resolved_revision": "abc123" + "0" * 34, "licence": "MIT",
        "status": "archived", "path": "/x.tar.gz", "bytes": 10, "sha256": "a" * 64})
    client.post("/archives", json={
        "project_id": pid, "source_uri": "https://example.org/drawing.pdf", "kind": "file",
        "status": "skipped", "note": "no open licence reported; kept as a link"})
    pending = client.get("/preservation/pending").json()
    # The skipped file (no local copy) first; the archived repository with its commit.
    assert [(p["source_uri"], p["service"]) for p in pending] == [
        ("https://example.org/drawing.pdf", "wayback"),
        ("https://github.com/example/firmware", "software-heritage"),
        ("https://github.com/example/filter", "software-heritage")]
    assert pending[2]["revision"] == "abc123" + "0" * 34
    held = {"source_uri": "https://example.org/drawing.pdf", "service": "wayback",
            "status": "held", "reference": "https://web.archive.org/web/20261023000000/x",
            "captured_at": "2026-10-23T00:00:00Z"}
    assert client.post("/preservation", json=held).json()["status"] == "held"
    # A later failed check does not lose the copy.
    r = client.post("/preservation", json={**held, "status": "failed", "reference": None,
                                           "note": "HTTP 520"}).json()
    assert r["status"] == "held" and r["reference"].endswith("/x")
    for uri in ("https://github.com/example/firmware", "https://github.com/example/filter"):
        client.post("/preservation", json={"source_uri": uri, "service": "software-heritage",
                                           "status": "requested"})
    assert client.get("/preservation/pending").json() == []
    sql("UPDATE design_preservation SET checked_at = NOW() - INTERVAL '7 hours' "
        "WHERE status = 'requested'")
    assert len(client.get("/preservation/pending").json()) == 2  # checked again
    record = client.get(f"/projects/{pid}/record").json()
    assert [(p["source_uri"], p["status"]) for p in record["preservation"]] == [
        ("https://example.org/drawing.pdf", "held"),
        ("https://github.com/example/filter", "requested"),
        ("https://github.com/example/firmware", "requested")]
    assert client.post("/preservation", json={**held, "service": "dropbox"}).status_code == 422


def suggested(client, name, category, uris, priority=False):
    r = client.post("/projects/suggest", json={
        "name": name, "category_id": category_id(category), "summary": f"{name} is open.",
        "source_uris": uris, "priority": priority})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def test_a_merged_duplicate_hands_its_needs_sources_and_relations_to_the_survivor(client):
    keep = suggested(client, "OpenMRS", "Information, computing and communications",
                     ["https://github.com/openmrs/openmrs-core"])
    dup = suggested(client, "OpenMRS EMR", "Physical and mental health",
                    ["https://openmrs.org", "https://github.com/openmrs/openmrs-core"],
                    priority=True)
    other = suggested(client, "Bahmni", "Physical and mental health",
                      ["https://github.com/Bahmni/openmrs-module-bahmniapps"])
    sql("INSERT INTO project_relations (a, b, kind, why) VALUES (%s, %s, 'alternative', 'x'), "
        "(%s, %s, 'alternative', 'y')", min(dup, other), max(dup, other), keep, dup)
    queued = job(client, "literature-collection", dup)
    unanswered = question(client, dup, "What server footprint?", status="candidate")
    researched = question(client, dup, "Which modules?")
    sql("INSERT INTO findings (project_id, question_id, finding, confidence) "
        "VALUES (%s, %s, 'Core plus forms.', 0.5)", dup, researched)
    r = client.post(f"/projects/{dup}/merge", json={
        "into": keep, "category_id": category_id("Physical and mental health"),
        "note": "same system"})
    assert r.status_code == 200, r.text
    assert r.json() == {"id": dup, "merged_into": keep, "stopped_jobs": [queued],
                        "moved_questions": [unanswered]}
    # An unanswered question goes to the survivor, still a candidate there;
    # one with findings stays with its research.
    assert sql("SELECT id, project_id, status FROM questions ORDER BY id") == [
        (unanswered, keep, "candidate"), (researched, dup, "open")]
    assert sql("SELECT status, error FROM jobs WHERE id = %s", queued) == [
        ("failed", f"project merged into #{keep}")]
    [(status, merged_into)] = sql("SELECT status, merged_into FROM projects WHERE id = %s", dup)
    assert (status, merged_into) == ("merged", keep)
    rows = {p["id"]: p for p in client.get("/catalogue").json()["projects"]}
    assert dup not in rows
    survivor = rows[keep]
    # The better-fitting category is now its own; the earlier one is kept.
    assert survivor["category"] == "Physical and mental health"
    assert survivor["also_in"] == ["Information, computing and communications"]
    assert survivor["merged"] == [{"id": dup, "code": "c9-openmrs-emr", "name": "OpenMRS EMR"}]
    assert survivor["source_uris"] == ["https://github.com/openmrs/openmrs-core",
                                       "https://openmrs.org"]
    assert survivor["priority"] is True and survivor["layer"] == 2
    assert sql("SELECT a, b FROM project_relations ORDER BY a") == [
        (min(keep, other), max(keep, other))]  # the relation moved, the self-relation went
    [(author, rationale)] = sql(
        "SELECT author, rationale FROM decisions WHERE project_id = %s", dup)
    assert author == "maintainer (merge)" and "same system" in rationale
    assert f"questions {unanswered} moved" in rationale
    assert client.post(f"/projects/{dup}/merge", json={"into": keep}).status_code == 409
    assert client.post(f"/projects/{keep}/merge", json={"into": keep}).status_code == 422
    assert client.post(f"/projects/{keep}/merge", json={"into": 999}).status_code == 404


def test_discovery_lists_a_known_project_under_another_need_instead_of_adding_it(client):
    seed_gap()
    discover(client, limit=1)  # the pumping gap's scan, filed under Water
    first, _ = run_job(client, "candidate-discovery", {"summary": "s", "candidates": [
        {"name": "Ushahidi", "summary": "Crisis mapping platform.",
         "source_uris": ["https://github.com/ushahidi/platform"]}]})
    r = client.post(f"/categories/{category_id('Energy')}/discover",
                    json={"focus": "outage reporting"})
    assert r.status_code == 200, r.text
    second, r = run_job(client, "candidate-discovery", {"summary": "s", "candidates": [
        {"name": "Ushahidi (crisis reports)", "summary": "Crowd reports.",
         "source_uris": ["https://github.com/ushahidi/Platform.git"]},
        {"name": "Sahana Eden", "summary": "Disaster management.",
         "source_uris": ["https://github.com/sahana/eden"]}]})
    assert r.status_code == 200, r.text
    assert sql("SELECT name FROM projects ORDER BY id") == [("Ushahidi",), ("Sahana Eden",)]
    [(also,)] = sql("SELECT category_id FROM project_categories")
    assert also == second["input"]["category_id"] != first["input"]["category_id"]
    # Discovery in that category now knows it.
    with psycopg.connect(DB_URL) as conn:
        from psycopg.rows import dict_row
        conn.row_factory = dict_row
        import main
        assert "Ushahidi" in main._known_names(conn.cursor(), also)


def test_identity_keys():
    import main
    assert main.identity_keys("ODK (Open Data Kit)", ["https://github.com/getodk/Central.git"]) == {
        "name:odk", "repo:github.com/getodk/central"}
    assert main.identity_keys("ODK", []) == {"name:odk"}


# ---- production library (section 4l) ----------------------------------------


def lib_package(**changes):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from library_fixture import package
    return package(**changes)


def lib_counts():
    return {t: sql(f"SELECT count(*) FROM {t}")[0][0] for t in (
        "library_records", "library_edges", "library_tasks", "library_links",
        "library_record_versions")}


def test_a_library_import_twice_creates_nothing_new(client):
    pid = project(client, code="PUMP-1")
    sql("UPDATE projects SET source_uris = %s::jsonb WHERE id = %s",
        json.dumps(["https://github.com/example/pump"]), pid)
    canonical = (sql("SELECT count(*) FROM capabilities")[0][0],
                 sql("SELECT count(*) FROM projects")[0][0])
    r = client.post("/library/import", json=lib_package())
    assert r.status_code == 200, r.text
    first = r.json()
    assert first["inserted"] == len(lib_package()["nodes"]) and first["bootstrap_cycles"] == 1
    assert first["links_proposed"] >= 1 and first["edges"] == 2
    before = lib_counts()
    again = client.post("/library/import", json=lib_package()).json()
    assert (again["inserted"], again["updated"], again["tasks_opened"],
            again["links_proposed"]) == (0, 0, 0, 0)
    assert again["unchanged"] == first["inserted"] and lib_counts() == before
    # The canonical graph and catalogue are not written by an import.
    assert (sql("SELECT count(*) FROM capabilities")[0][0],
            sql("SELECT count(*) FROM projects")[0][0]) == canonical
    # Seeds and editorial edges are never SUPPORTED; the BOM-prefixed key was read.
    assert sql("SELECT DISTINCT state FROM library_edges") == [("INFERRED",)]
    assert sql("SELECT from_id FROM library_edges WHERE kind = 'legacy-candidate-support'") == [
        ("X220",)]


def test_library_requirement_groups_survive_the_round_trip(client):
    client.post("/library/import", json=lib_package())
    export = client.get("/library/export").json()
    routes = {r["id"]: r for r in export["records"]["process_routes"]}
    from library_fixture import EGG_EQUIPMENT
    assert routes["PROC02"]["payload"]["equipment_requirements"] == EGG_EQUIPMENT
    ent = {r["id"]: r for r in export["records"]["enterprises"]}
    assert "X220" not in json.dumps(ent["ENT01"]["payload"]["minimum_candidate_requirements"])
    assert ent["ENT02"]["payload"]["minimum_candidate_requirements"]["all_of"][0] == {
        "ref_id": "X220"}
    assert export["module_assessments"]["MOD01"]["interoperability"]["state"] == "UNKNOWN"
    assert export["bootstrap_cycles"] == [["MAT46", "MAT51", "MAT48", "MAT46"]]


def test_a_changed_seed_updates_a_staged_record_but_not_a_reviewed_one(client):
    from library_fixture import find, rehash
    client.post("/library/import", json=lib_package())

    def change(p):
        for coll, rid in (("items", "X203"), ("items", "X204")):
            n = find(p, coll, rid)
            n["payload"]["notes"] = "changed upstream"
            rehash(n)
    key = "ac-tool-library:items:X204"
    r = client.post(f"/library/records/{key}/review", json={
        "status": "reviewed", "note": "Checked against the maker page.", "decided_by": "karl"})
    assert r.status_code == 200, r.text
    report = client.post("/library/import", json=lib_package(c=change)).json()
    assert (report["updated"], report["protected"]) == (1, 1)
    rows = dict(sql("SELECT record_id, payload->>'notes' FROM library_records "
                    "WHERE record_id IN ('X203', 'X204')"))
    assert rows == {"X203": "changed upstream", "X204": None}
    assert sql("SELECT count(*) FROM library_record_versions")[0][0] == 1
    keys = {k for (k,) in sql("SELECT key FROM library_tasks WHERE kind IN "
                              "('conflict', 'change-review')")}
    assert {k.rsplit(":", 1)[0] for k in keys} == {
        "conflict:ac-tool-library:items:X204", "change-review:ac-tool-library:items:X203"}
    # The human review survives; the same change again opens nothing new.
    assert sql("SELECT status, decided_by FROM library_reviews") == [("reviewed", "karl")]
    assert client.post("/library/import", json=lib_package(c=change)).json()["tasks_opened"] == 0


def test_a_renamed_or_missing_library_record_is_kept(client):
    from library_fixture import find, rehash
    client.post("/library/import", json=lib_package())

    def rename_and_drop(p):
        n = find(p, "items", "X204")
        n["payload"]["name"] = "Egg collection conveyor"
        rehash(n)
        p["nodes"] = [x for x in p["nodes"] if not x["external_key"].endswith(":items:X212")]
        for e in p["nodes"]:
            if e["entity_type"] in ("process_routes", "enterprises"):
                text = json.dumps(e["payload"]).replace('{"ref_id": "X212"}, ', "").replace(
                    ', {"ref_id": "X212"}', "")
                e["payload"] = json.loads(text)
                rehash(e)
    report = client.post("/library/import", json=lib_package(r=rename_and_drop)).json()
    assert (report["identity_conflicts"], report["missing"]) == (1, 1)
    assert sql("SELECT name FROM library_records WHERE record_id = 'X204'") == [
        ("Automatic egg collection",)]
    assert sql("SELECT in_latest_import FROM library_records WHERE record_id = 'X212'") == [
        (False,)]
    kinds = {k for (k,) in sql("SELECT kind FROM library_tasks "
                               "WHERE kind IN ('conflict', 'missing')")}
    assert kinds == {"conflict", "missing"}


def test_an_invalid_library_package_writes_nothing(client):
    from library_fixture import find

    def corrupt(p):
        find(p, "items", "H001")["payload"]["name"] = "Something else"
    r = client.post("/library/import", json=lib_package(c=corrupt))
    assert r.status_code == 422 and "payload_sha256" in r.text
    assert sql("SELECT count(*) FROM library_imports")[0][0] == 0


def test_library_reviews_links_and_tasks(client):
    pid = project(client, code="PUMP-1")
    sql("UPDATE projects SET source_uris = %s::jsonb WHERE id = %s",
        json.dumps(["https://github.com/example/pump"]), pid)
    client.post("/library/import", json=lib_package())
    key = "ac-tool-library:designs:DES09"
    r = client.post(f"/library/records/{key}/review", json={
        "status": "verified", "note": "Built it.", "decided_by": "karl"})
    assert r.status_code == 422  # verified needs sourced evidence
    r = client.post(f"/library/records/{key}/review", json={
        "status": "verified", "note": "Built and tested.", "decided_by": "karl",
        "evidence": [{"source": "https://example.org/build-log", "note": "two builds"}]})
    assert r.status_code == 200, r.text
    [(link_id, status)] = sql("SELECT id, status FROM library_links "
                              "WHERE target_type = 'project'")
    assert status == "candidate"
    r = client.post(f"/library/links/{link_id}/decision",
                    json={"status": "confirmed", "decided_by": "karl", "note": "same repo"})
    assert r.json()["status"] == "confirmed"
    [(task_id,)] = sql("SELECT id FROM library_tasks WHERE key = 'design-audit:DES09'")
    client.post(f"/library/tasks/{task_id}", json={"status": "done", "decided_by": "karl",
                                                   "note": "audited"})
    client.post("/library/import", json=lib_package())
    assert sql("SELECT status FROM library_links WHERE id = %s", link_id) == [("confirmed",)]
    assert sql("SELECT status FROM library_tasks WHERE id = %s", task_id) == [("done",)]
    assert sql("SELECT review_status FROM library_records WHERE external_key = %s", key) == [
        ("verified",)]
    export = client.get("/library/export").json()
    [design] = [d for d in export["records"]["designs"] if d["id"] == "DES09"]
    assert design["links"][0]["target_code"] == "PUMP-1" and design["reviews"][0]["evidence"]
    # The maintainer adds a link by hand; a later import keeps it.
    other = project(client, code="PUMP-2")
    r = client.post("/library/links", json={
        "record": key, "target_type": "project", "target": "PUMP-2",
        "basis": "same pump family", "decided_by": "karl"})
    assert r.status_code == 201 and r.json()["status"] == "confirmed", r.text
    assert client.post("/library/links", json={
        "record": key, "target_type": "project", "target": "NOPE",
        "basis": "x" * 3, "decided_by": "karl"}).status_code == 404
    assert client.post("/library/links", json={
        "record": "ac-tool-library:designs:NOPE", "target_type": "category",
        "target": "Water", "basis": "x" * 3, "decided_by": "karl"}).status_code == 404
    r = client.post("/library/links", json={
        "record": key, "target_type": "category", "target": "Water",
        "basis": "serves water", "status": "candidate", "decided_by": "karl"})
    assert r.status_code == 201 and r.json()["status"] == "candidate"
    client.post("/library/import", json=lib_package())
    assert sql("SELECT status FROM library_links WHERE target_type = 'project' "
               "AND target_id = %s", other) == [("confirmed",)]
    assert sql("SELECT count(*) FROM library_links WHERE target_type = 'category' "
               "AND basis = 'serves water'") == [(1,)]
    open_tasks = client.get("/library/tasks").json()
    assert "design-audit:DES09" not in {t["key"] for t in open_tasks}
    assert client.get("/library/tasks?status=open&kind=licence").json()[0]["key"] == \
        "licence:DES10"


def test_library_records_carry_their_section_5_type_and_resolve_to_technologies(client):
    client.post("/library/import", json=lib_package())
    post_graph(client, turning_update())
    [(tech,)] = sql("SELECT code FROM implementations ORDER BY id LIMIT 1")
    r = client.post("/library/links", json={
        "record": "ac-tool-library:items:M007", "target_type": "implementation", "target": tech,
        "basis": "same machine", "status": "candidate", "decided_by": "Claude Code"})
    assert r.status_code == 201, r.text
    assert client.post("/library/links", json={
        "record": "ac-tool-library:items:M007", "target_type": "implementation",
        "target": "no-such-technology", "basis": "x" * 3, "decided_by": "karl"}).status_code == 404
    export = client.get("/library/export").json()
    [item] = [x for x in export["records"]["items"] if x["id"] == "M007"]
    assert item["canonical_type"] == "technology"
    assert {(l["target_type"], l["target_code"]) for l in item["links"]} >= {("implementation", tech)}
    assert {x["canonical_type"] for x in export["records"]["resources"]} == {"material"}


def test_library_export_before_any_import(client):
    assert client.get("/library/export").json() == {"imported": False}


def test_the_design_audit_backlog_enters_the_catalogue_once(client):
    client.post("/library/import", json=lib_package())
    step = discover(client)
    [added] = step["library_backlog"]
    assert (added["design"], added["link"]) == ("DES09", "confirmed")
    [(name, status, priority, category)] = sql(
        "SELECT p.name, p.status, p.priority, c.name FROM projects p "
        "JOIN need_categories c ON c.id = p.category_id WHERE p.id = %s", added["project_id"])
    assert (name, status, priority, category) == ("Example pump", "candidate", True,
                                                  "Manufacturing and fabrication")
    assert discover(client)["library_backlog"] == []
    assert sql("SELECT count(*) FROM projects WHERE name = 'Example pump'") == [(1,)]


def test_a_backlog_design_already_in_the_catalogue_is_not_added_again(client):
    pid = project(client, code="PUMP-1")
    sql("UPDATE projects SET source_uris = %s::jsonb WHERE id = %s",
        json.dumps(["https://github.com/example/pump"]), pid)
    client.post("/library/import", json=lib_package())  # proposes a same-source link
    assert discover(client)["library_backlog"] == []


def test_library_research_jobs_follow_the_open_tasks_within_the_quota(client):
    client.post("/library/import", json=lib_package())
    jobs = discover(client)["library_research"]
    keys = {j["unit_key"].split(":", 1)[1] for j in jobs}
    # DES09 is in the catalogue now (backlog): its audit is the catalogue's work.
    assert keys == {"design-audit:DES10", "licence:DES10", "reconcile:CAP15",
                    "interface:MOD01", "enterprise-evidence:ENT01", "enterprise-evidence:ENT02"}
    assert discover(client)["library_research"] == []
    [(payload,)] = sql("SELECT input FROM jobs WHERE unit_key = 'library-research:reconcile:CAP15'")
    assert payload["record"]["name"] == "Collect and store water"
    assert "ac_categories" in payload["context"] and "SUPPORTED only with a source" in \
        payload["instructions"]


def test_the_monthly_research_quota_is_kept(client):
    client.post("/library/import", json=lib_package())
    for i in range(9):
        sql("INSERT INTO jobs (job_type, worker, priority, input, unit_key) VALUES "
            "('library-research', 'unassigned', 0.5, '{}', %s)", f"library-research:old-{i}")
    assert len(discover(client)["library_research"]) == 1


def test_research_findings_are_stored_honestly_and_close_nothing(client):
    client.post("/library/import", json=lib_package())
    discover(client)
    job = claim(client, APOLLO, ["library-research"]).json()["job"]
    task_key = job["input"]["task"]["key"]
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": {
        "summary": "Looked.", "recommendation": "maybe",
        "claims": [
            {"attribute": "licence_hardware", "value": "CC BY-NC-SA 4.0", "state": "SUPPORTED",
             "source_uri": "https://example.org/licence", "locator": "section 2"},
            {"attribute": "revision", "value": "v4.1", "state": "SUPPORTED"},  # no source
            {"attribute": "bom", "value": None, "state": "UNKNOWN"}]}})
    assert r.status_code == 200, r.text
    assert r.json()["library_research"]["findings"] == 3
    rows = sql("SELECT attribute, state FROM library_findings ORDER BY id")
    assert rows == [("licence_hardware", "SUPPORTED"), ("revision", "INFERRED"), ("bom", "UNKNOWN")]
    assert sql("SELECT recommendation FROM library_research") == [("more-research",)]
    assert sql("SELECT status FROM library_tasks WHERE key = %s", task_key) == [("open",)]
    assert sql("SELECT DISTINCT review_status FROM library_records") == [("staged",)]
    export = client.get("/library/export").json()
    [task] = [t for t in export["tasks"] if t["key"] == task_key]
    assert task["research"][0]["findings"] == 3
    assert any(r["findings"] for rs in export["records"].values() for r in rs)


def test_research_can_be_recorded_by_hand(client):
    client.post("/library/import", json=lib_package())
    body = {"task_key": "dependency:DEP99", "assessor": "Claude Code session (maintainer)",
            "summary": "s", "claims": []}
    assert client.post("/library/research", json=body).status_code == 404
    r = client.post("/library/research", json={
        **body, "task_key": "interface:MOD01", "recommendation": "not-findable",
        "claims": [{"attribute": "Shaft and coupling", "value": None, "state": "UNKNOWN",
                      "note": "No drawing published."}]})
    assert r.status_code == 200, r.text
    assert sql("SELECT assessor, recommendation FROM library_research") == [
        ("Claude Code session (maintainer)", "not-findable")]


def test_the_catalogue_audit_and_module_synthesis_see_the_library(client):
    import modular

    screened(10)
    client.post("/library/import", json=lib_package())
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'catalogue-audit'")
    assert "production_library" in payload and "the production library" in payload["instructions"]
    assert payload["production_library"]["open_tasks"]["design-audit"] >= 1
    proposals = {"shared_modules": [{"name": "Shared rotary drive"}], "external_dependencies": []}
    out = modular.module_input({"name": "Water"}, None, [], [], [], library=proposals)
    assert out["library_proposals"] == proposals and "never treat" in out["library_note"]
    assert "library_proposals" not in modular.module_input({"name": "Water"}, None, [], [], [])


def test_library_research_takes_kinds_in_turn(client, monkeypatch):
    import library
    monkeypatch.setattr(library, "MONTHLY_QUOTA", 4)
    client.post("/library/import", json=lib_package())
    sql("UPDATE library_tasks SET priority = 1 WHERE kind = 'enterprise-evidence'")
    keys = [j["unit_key"].split(":", 1)[1] for j in discover(client)["library_research"]]
    # one of each kind before a second of any: both enterprise tasks are priority 1
    assert len(keys) == 4 and len({k.split(":")[0] for k in keys}) == 4


def test_withdrawn_candidates_go_and_decided_links_stay(client):
    pid = project(client, code="PUMP-1")
    sql("UPDATE projects SET source_uris = %s::jsonb WHERE id = %s",
        json.dumps(["https://github.com/example/pump"]), pid)
    client.post("/library/import", json=lib_package())
    assert sql("SELECT count(*) FROM library_links WHERE target_type = 'project'") == [(1,)]
    sql("UPDATE projects SET source_uris = '[]'::jsonb")
    report = client.post("/library/import", json=lib_package()).json()
    assert report["links_withdrawn"] == 1
    sql("UPDATE projects SET source_uris = %s::jsonb", json.dumps(["https://github.com/example/pump"]))
    client.post("/library/import", json=lib_package())
    [(link_id,)] = sql("SELECT id FROM library_links WHERE target_type = 'project'")
    client.post(f"/library/links/{link_id}/decision", json={"status": "rejected",
                                                           "decided_by": "karl"})
    sql("UPDATE projects SET source_uris = '[]'::jsonb")
    client.post("/library/import", json=lib_package())
    assert sql("SELECT status FROM library_links WHERE id = %s", link_id) == [("rejected",)]


# ---------------------------------------------------------------------------
# Rev 2.0 focus: paused job types, and a second round for failed reviews
# ---------------------------------------------------------------------------


def test_paused_job_types_are_neither_enqueued_nor_claimed(client, monkeypatch):
    import main
    monkeypatch.delenv("PAUSED_JOB_TYPES")
    assert set(discover(client)["paused"]) == {
        "module-synthesis", "system-design", "build-pack", "need-progress", "graph-review",
        "roadmap-revision", "standards-synthesis", "standards-review",
        # broad catalogue expansion, suspended during consolidation (2026-12-14)
        "need-brief", "candidate-discovery", "catalogue-audit"}
    with psycopg.connect(DB_URL) as conn, conn.cursor() as cur:
        assert main._enqueue(cur, unit_key="p:1", job_type="build-pack",
                             priority=0.5, payload={}) is None
        assert main._enqueue(cur, unit_key="p:2", job_type="literature-collection",
                             priority=0.5, payload={}) is not None
    pid = project(client)
    # A queued job of a paused type waits; a maintainer-focus job is claimed.
    waiting = job(client, "build-pack", pid)
    focus = job(client, "build-pack", pid)
    sql("UPDATE jobs SET input = input || '{\"maintainer_focus\": true}' WHERE id = %s", focus)
    assert claim(client, APOLLO, ["build-pack"]).json()["job"]["id"] == focus
    assert claim(client, APOLLO, ["build-pack"]).json()["job"] is None
    # An empty override resumes everything.
    monkeypatch.setenv("PAUSED_JOB_TYPES", "")
    assert claim(client, APOLLO, ["build-pack"]).json()["job"]["id"] == waiting
    assert discover(client)["paused"] == []


def test_a_failed_review_gets_one_second_round(client):
    pid = project(client)
    old = job(client, "graph-review", pid)
    recent = job(client, "graph-review", pid)
    other = job(client, "literature-collection", pid)
    ancient = job(client, "graph-review", pid)
    for jid, hours in ((old, 13), (recent, 1), (other, 13), (ancient, 15 * 24)):
        sql("UPDATE jobs SET status = 'failed', attempts = 3, error = 'unusable result', "
            "completed_at = NOW() - make_interval(hours => %s) WHERE id = %s", hours, jid)
    retried = discover(client)["retried"]
    assert [r["id"] for r in retried] == [old]
    [(status, attempts, error, rnd)] = sql(
        "SELECT status, attempts, error, input->>'retry_round' FROM jobs WHERE id = %s", old)
    assert (status, attempts, rnd) == ("queued", 0, "1") and "unusable result" in error
    assert claim(client, APOLLO, ["graph-review"]).json()["job"]["id"] == old
    # Only one second round.
    sql("UPDATE jobs SET status = 'failed', completed_at = NOW() - INTERVAL '13 hours' "
        "WHERE id = %s", old)
    assert discover(client)["retried"] == []


def test_a_failed_verification_of_a_changed_spec_is_not_retried(client):
    import hashlib
    r = client.post("/standards", json=STANDARD)
    assert r.status_code == 201, r.text
    sid = r.json()["id"]
    pid = project(client)
    [(spec,)] = sql("SELECT spec FROM standards WHERE id = %s", sid)
    current = hashlib.sha256(spec.encode()).hexdigest()[:16]
    same = job(client, "standard-verification", pid)
    stale = job(client, "standard-verification", pid)
    for jid, digest in ((same, current), (stale, "0" * 16)):
        sql("UPDATE jobs SET status = 'failed', attempts = 3, "
            "completed_at = NOW() - INTERVAL '13 hours', "
            "input = jsonb_build_object('standard_id', %s::int, 'spec_hash', %s::text) "
            "WHERE id = %s", sid, digest, jid)
    assert [r["id"] for r in discover(client)["retried"]] == [same]


# ---------------------------------------------------------------------------
# Independent review of engineering pack revisions (Rev 2, section 8)
# ---------------------------------------------------------------------------


def pack_request(**overrides):
    req = {"pack_id": "AC-BP-WB", "revision": "A", "title": "Timber workbench",
           "manifest_sha256": "a" * 64, "commit": "5b038a1", "location": "packs/AC-BP-WB/A",
           "requested_by": "maintainer, drafted by Claude Code (claude-opus-5-5)",
           "files": {"manifest.json": "{}", "materials/bom.csv": "line,item\n1,T45x95\n",
                     "engineering/calculations/results.md": "# Results"},
           "check_report": "PASS: 21 of 21 checks pass",
           "focus": ["the tipping calculation"]}
    req.update(overrides)
    return req


def pack_review_out(recommendation, *findings):
    return {"summary": "s", "review": {
        "recommendation": recommendation, "summary": "Re-did the arithmetic and read every file.",
        "findings": list(findings), "checked": ["calculations"], "unchecked": ["prices"]}}


def test_a_pack_review_is_queued_once_per_manifest_and_stored(client):
    r = client.post("/packs/reviews/requests", json=pack_request())
    assert r.status_code == 200, r.text
    assert r.json()["queued"] is True
    again = client.post("/packs/reviews/requests", json=pack_request()).json()
    assert again["queued"] is False and again["job"]["id"] == r.json()["job"]["id"]
    changed = client.post("/packs/reviews/requests", json=pack_request(manifest_sha256="b" * 64))
    assert changed.json()["queued"] is True

    job, done = run_job(client, "pack-review", pack_review_out("revise", {
        "area": "Calculations", "severity": "major", "file": "engineering/calculations/calc.py",
        "location": "TIP-WIDTH", "issue": "Ballast case ignores the edge load.",
        "suggestion": "Include it.", "source_url": "not a url"}, {
        "area": "unknown-area", "severity": "catastrophic", "issue": "Something else."}))
    assert done.status_code == 200, done.text
    assert done.json()["pack_review"] == {"id": 1, "recommendation": "revise",
                                          "findings": {"major": 1, "note": 1}}
    assert job["input"]["files"]["materials/bom.csv"].startswith("line,item")
    assert "independent check" in job["input"]["instructions"]
    assert "the tipping calculation" in job["input"]["instructions"]
    stored = client.get("/packs/reviews", params={"pack_id": "AC-BP-WB"}).json()
    assert len(stored) == 1
    assert stored[0]["manifest_sha256"] == "a" * 64
    assert stored[0]["findings"][0]["area"] == "calculations"
    assert stored[0]["findings"][0]["source_url"] is None
    assert stored[0]["findings"][1]["area"] == "other"
    assert stored[0]["findings"][1]["severity"] == "note"
    assert stored[0]["reviewer"].startswith("ac-research worker (pack-review job")


def test_a_pack_review_queued_for_a_named_worker_is_claimed_only_by_it(client):
    """The daily Mistral review window (2026-12-27): the draft run queues a stage
    review for 'mistral-review'; AC's worker does not take it; a failed attempt
    hands it back to AC's worker."""
    MISTRAL = "mistral-review"
    r = client.post("/packs/reviews/requests", json=pack_request(worker=MISTRAL))
    assert r.status_code == 200 and r.json()["job"]["worker"] == MISTRAL, r.text
    jid = r.json()["job"]["id"]
    assert claim(client, APOLLO, ["pack-review"]).json()["job"] is None
    job = client.post("/jobs/claim", json={"worker": MISTRAL, "job_types": ["pack-review"],
                                           "job_id": jid}).json()["job"]
    assert job["id"] == jid and job["input"]["focus"] == ["the tipping calculation"]
    client.post(f"/jobs/{jid}/fail", json={"worker": MISTRAL, "error": "no answer"})
    assert claim(client, APOLLO, ["pack-review"]).json()["job"]["id"] == jid
    client.post(f"/jobs/{jid}/fail", json={"worker": APOLLO, "error": "x"})
    job = client.post("/jobs/claim", json={"worker": MISTRAL, "job_types": ["pack-review"],
                                           "job_id": jid}).json()["job"]
    out = pack_review_out("approve")
    out["reviewer"] = "Mistral 5 Nano (mistral5-nano, reasoning effort low), a different model"
    done = client.post(f"/jobs/{jid}/complete", json={"worker": MISTRAL, "output": out})
    assert done.status_code == 200, done.text
    [stored] = client.get("/packs/reviews", params={"pack_id": "AC-BP-WB"}).json()
    assert stored["reviewer"] == f"{out['reviewer']} (pack-review job {jid})"
    assert client.post("/packs/reviews/requests",
                       json=pack_request(manifest_sha256="c" * 64, worker="Bad Name")).status_code == 422


def test_a_claim_naming_a_job_gets_that_job_or_nothing(client):
    pid = project(client)
    first, second = job(client, project_id=pid), job(client, project_id=pid)
    other = job(client, job_type="candidate-discovery", project_id=pid)
    named = lambda jid: client.post("/jobs/claim", json={
        "worker": APOLLO, "job_types": ["literature-collection"], "job_id": jid}).json()["job"]
    assert named(other) is None
    assert named(second)["id"] == second
    assert named(second) is None
    assert claim(client, APOLLO, ["literature-collection"]).json()["job"]["id"] == first


def test_two_source_checks_run_at_a_time(client):
    """Maintainer 2026-12-29: the third waits; other literature jobs do not."""
    pid = project(client)
    checks = [job(client, project_id=pid) for _ in range(4)]
    sql("UPDATE jobs SET priority = 0.9, input = '{\"maintainer_focus\": {\"focus\": \"finding verification\"}}' "
        "WHERE id = ANY(%s)", checks)
    focused, plain = job(client, project_id=pid), job(client, project_id=pid)
    sql("UPDATE jobs SET input = '{\"maintainer_focus\": {\"focus\": \"aquaponics\"}}' WHERE id = %s", focused)
    take = lambda: (claim(client, APOLLO, ["literature-collection"]).json()["job"] or {}).get("id")
    assert [take() for _ in range(5)] == [checks[0], checks[1], focused, plain, None]
    # One whose lease has run out holds no place, and is taken up again itself.
    sql("UPDATE jobs SET lease_until = NOW() - INTERVAL '1 second' WHERE id = %s", checks[0])
    assert [take(), take()] == [checks[0], None]
    client.post(f"/jobs/{checks[1]}/complete", json={"worker": APOLLO, "output": {}})
    assert [take(), take()] == [checks[2], None]


def test_a_supplemental_pack_review_checks_named_points_of_an_earlier_one(client):
    """Follow-up audit 2026-12-22: the same manifest is reviewed once, and a
    correction to it is checked by a supplement that names the earlier review
    and the points, not by the whole review again."""
    client.post("/packs/reviews/requests", json=pack_request())
    run_job(client, "pack-review", pack_review_out("revise", {
        "area": "Calculations", "severity": "major", "file": "engineering/calculations/calc.py",
        "location": "TIP-WIDTH", "issue": "Ballast case ignores the edge load.", "suggestion": "Include it."}))
    [first] = client.get("/packs/reviews", params={"pack_id": "AC-BP-WB"}).json()
    supplement = pack_request(supplement_of=first["id"], focus=["TIP-WIDTH now includes the edge load"])
    r = client.post("/packs/reviews/requests", json=supplement)
    assert r.status_code == 200 and r.json()["queued"] is True, r.text
    assert client.post("/packs/reviews/requests", json=supplement).json()["queued"] is False
    [(payload,)] = sql("SELECT input FROM jobs WHERE id = %s", r.json()["job"]["id"])
    assert payload["instructions"].startswith("This is a supplemental review. Review ")
    assert "TIP-WIDTH now includes the edge load" in payload["instructions"]
    assert payload["supplement_of"] == first["id"]
    assert payload["earlier_review"]["recommendation"] == "revise"
    assert payload["earlier_review"]["findings"][0]["location"] == "TIP-WIDTH"
    other = pack_request(supplement_of=first["id"], focus=["the cut list"])
    assert client.post("/packs/reviews/requests", json=other).json()["queued"] is True
    assert client.post("/packs/reviews/requests",
                       json=pack_request(supplement_of=first["id"], focus=[])).status_code == 422
    assert client.post("/packs/reviews/requests",
                       json=pack_request(supplement_of=999, focus=["x"])).status_code == 404


def test_a_pack_review_needs_a_valid_request_and_recommendation(client):
    assert client.post("/packs/reviews/requests",
                       json=pack_request(pack_id="workbench")).status_code == 422
    assert client.post("/packs/reviews/requests",
                       json=pack_request(files={"../etc/passwd": "x"})).status_code == 422
    assert client.post("/packs/reviews/requests",
                       json=pack_request(files={"README.md": "x"})).status_code == 422
    assert client.post("/packs/reviews/requests",
                       json=pack_request(files={"manifest.json": "x" * 160_001})).status_code == 422
    client.post("/packs/reviews/requests", json=pack_request())
    _, r = run_job(client, "pack-review", pack_review_out("ship it"))
    assert r.status_code == 422
    assert client.get("/packs/reviews").json() == []


def draft_request(**overrides):
    req = {"project_id": None, "pack_id": "AC-BP-HP", "revision": "A", "stage": "basis",
           "title": "Afridev hand pump", "requested_by": "maintainer (test)",
           "brief": {"design": {"code": "afridev-hand-pump"}},
           "template": {"design-basis.md": "# AC-BP-PB revision B\n\n## Requirements\n"}}
    req.update(overrides)
    return req


def draft_out(**files):
    return {"summary": "Drafted the design basis from the RWSN specification.",
            "files": files, "gaps": ["sources/sources.md: not written"]}


def test_a_pack_draft_is_a_focused_build_pack_job_that_stores_its_files(client, monkeypatch):
    monkeypatch.setenv("PAUSED_JOB_TYPES", "build-pack")
    pid = project(client, status="completed", code="PUMP-1")
    r = client.post("/packs/drafts/requests", json=draft_request(project_id=pid))
    assert r.status_code == 200, r.text
    assert r.json()["queued"] is True
    again = client.post("/packs/drafts/requests", json=draft_request(project_id=pid)).json()
    assert again["queued"] is False and again["job"]["id"] == r.json()["job"]["id"]
    redraft = client.post("/packs/drafts/requests", json=draft_request(
        project_id=pid, findings=["State the rising main material."],
        previous={"design-basis.md": "x"})).json()
    assert redraft["queued"] is True

    job, done = run_job(client, "build-pack", draft_out(**{
        "design-basis.md": "# AC-BP-HP revision A\r\n\r\n## Requirements\r\n",
        "design/parameters.json": json.dumps({"reference": {k: {"value": v, "unit": u, "source": "s"} for k, v, u in (
            ("design", "Afridev", "-"), ("source", "https://example.org/afridev", "-"), ("licence", "public domain", "-"),
            ("bore", 50, "mm"), ("stroke", 225, "mm"), ("handle", 900, "mm"))}})}))
    assert done.status_code == 200, done.text
    assert job["input"]["format"] == "ac-pack-draft/1"
    assert "Write only these files: design-basis.md, design/parameters.json" in job["input"]["instructions"]
    assert "'previous' is your earlier draft" not in job["input"]["instructions"]
    out = sql("SELECT output FROM jobs WHERE id = %s", job["id"])[0][0]
    assert out["files"]["design-basis.md"] == "# AC-BP-HP revision A\n\n## Requirements\n"
    assert out["files"]["design/parameters.json"].endswith("}\n")
    assert out["missing"] == ["sources/sources.md", "ATTRIBUTION.md"]
    assert sql("SELECT count(*) FROM build_packs WHERE job_id = %s", job["id"])[0][0] == 0
    second, _ = run_job(client, "build-pack", draft_out(**{"design-basis.md": "# AC-BP-HP revision A\n"}))
    assert "address every finding" in second["input"]["instructions"]
    assert second["input"]["findings"] == ["State the rising main material."]


def test_a_pack_draft_writes_only_its_stage_files(client):
    import packs
    pid = project(client, status="completed", code="PUMP-2")
    post = lambda **kw: client.post("/packs/drafts/requests", json=draft_request(project_id=pid, **kw))
    assert post(stage="drawings").status_code == 422
    assert post(template={}).status_code == 422
    assert post(template={"../design-basis.md": "x"}).status_code == 422
    assert post(revision="AB").status_code == 422
    assert post(brief={"research": "y" * 150_001}).status_code == 422
    assert client.post("/packs/drafts/requests", json=draft_request(project_id=999999)).status_code == 404
    assert client.post("/packs/drafts/requests", json=draft_request(project_id=pid),
                       headers={"X-AC-Maintainer": ""}).status_code == 403
    for stage, bad in (("basis", draft_out(**{"materials/bom.csv": "line,item\n"})),
                       ("basis", draft_out(**{"design/parameters.json": "{not json"})),
                       ("basis", draft_out(**{"../design-basis.md": "x"})),
                       ("basis", draft_out(**{"design-basis.md": "  \n"})),
                       ("basis", draft_out()),
                       ("tests", draft_out(**{"commissioning/test-record.csv": "test,result\nT1,\n"})),
                       ("materials", draft_out(**{"materials/bom.csv": "just one column\n"}))):
        with pytest.raises(ValueError):
            packs.validate_draft({"stage": stage}, bad)
    assert post().status_code == 200
    job, r = run_job(client, "build-pack", draft_out(**{"materials/bom.csv": "line,item\n"}))
    assert r.status_code == 422
    assert "not a file of the 'basis' stage" in r.text
    assert sql("SELECT output FROM jobs WHERE id = %s", job["id"])[0][0] is None



def test_a_pack_draft_of_an_ac_design_needs_no_project(client):
    req = draft_request()
    del req["project_id"]
    r = client.post("/packs/drafts/requests", json=req)
    assert r.status_code == 200, r.text
    out = draft_out(**{"design-basis.md": "# AC-BP-HP revision A\n"})
    out["evidence"] = [{"source_uri": "https://example.org/moxon-1703", "title": "Mechanick Exercises",
                        "source_type": "book"}]
    job, done = run_job(client, "build-pack", out)
    assert done.status_code == 200, done.text
    assert job["project_id"] is None
    stored = client.get(f"/jobs/{job['id']}").json()
    assert stored["output"]["files"]["design-basis.md"] == "# AC-BP-HP revision A\n"
    assert client.get("/jobs/999999").status_code == 404

def test_the_model_stage_is_checked_by_the_model_tool(client):
    """The model stage's one file is worked out by the model tool when the job returns: a
    model that cannot be drawn is refused, a failing check is kept with the result."""
    import packmodel
    import packs
    import test_packmodel
    parameters = json.dumps(test_packmodel.PARAMS)
    r = client.post("/packs/drafts/requests", json=draft_request(
        stage="model", template={"design/model.json": packmodel.example()},
        earlier={"design/parameters.json": parameters}))
    assert r.status_code == 200, r.text
    job, done = run_job(client, "build-pack", draft_out(**{"design/model.json": packmodel.example()}))
    assert done.status_code == 200, done.text
    assert "tools" not in job["input"] and job["input"]["toolbox"]
    assert "tools/MODEL-GUIDE.md" in job["input"]["instructions"]
    assert job["input"]["files_allowed"] == ["design/model.json"]
    out = sql("SELECT output FROM jobs WHERE id = %s", job["id"])[0][0]
    assert out["model"]["failing"] == [] and out["model"]["errors"] == [] and out["model"]["parts"] == 9

    broken = json.loads(packmodel.example())
    broken["parts"][0]["size"] = ["=no.such.parameter", 45, 95]
    with pytest.raises(ValueError, match="cannot be drawn"):
        packs.validate_draft(job["input"], draft_out(**{"design/model.json": json.dumps(broken)}))
    with pytest.raises(ValueError, match="format must be"):
        packs.validate_draft(job["input"], draft_out(**{"design/model.json": "{}"}))
    failing = json.loads(packmodel.example())
    failing["checks"].append({"id": "C9", "what": "never true", "expr": "=1 > 2"})
    kept = packs.validate_draft(job["input"], draft_out(**{"design/model.json": json.dumps(failing)}))
    assert kept["model"]["failing"] == ["C9: never true"]


def test_pack_drafts_do_not_complete_a_project(client):
    pid = project(client, code="PUMP-3")
    for stage in ("basis", "calculations", "materials", "build"):
        sql("INSERT INTO jobs (project_id, job_type, status, input) "
            "VALUES (%s, 'build-pack', 'completed', %s::jsonb)",
            pid, json.dumps({"format": "ac-pack-draft/1", "stage": stage}))
    discover(client)
    assert sql("SELECT status FROM projects WHERE id = %s", pid)[0][0] == "active"


def test_the_draft_scripts_know_the_stages(client):
    import importlib.util
    import packs
    spec = importlib.util.spec_from_file_location("draft_job", ROOT / "ops" / "packs" / "draft_job.py")
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    assert script.STAGES == packs.STAGES
    assert set(script.EARLIER) == set(script.BRIEF) == set(packs.STAGES) >= set(script.OLD_SECTIONS)
    assert script.LIMIT == packs.MAX_DRAFT_INPUT_CHARS
    assert set(script.STAGE_TERMS) == set(packs.STAGES)


def test_a_draft_brief_carries_the_evidence_that_bears_on_the_design(client):
    """Engineering evidence by relevance (maintainer 2026-12-27): the capability's
    findings that share no word with the design and state no hazard are left out,
    counted; disputed and failed findings are left out of every block; the
    stage's terms order what is kept."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("draft_job", ROOT / "ops" / "packs" / "draft_job.py")
    dj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dj)
    about = dj._words("Shaving horse: a foot-operated clamp for drawknife work on green wood")
    cap = {"findings": [
        {"id": 1, "finding": "Archive search works through GET requests with a scope parameter."},
        {"id": 2, "finding": "Monthly network fees rise with the main fuse size."},
        {"id": 3, "finding": "A drawknife edge held at 30 degrees cuts green ash cleanly."},
        {"id": 4, "finding": "Kickback injures the operator's hands at the table saw."},
        {"id": 5, "finding": "A drawknife slipped off a knot.", "status": "disputed"},
        {"id": 6, "finding": "The clamp holds 2 kN.", "verification": {"status": "not-supported"}}],
        "assessments": []}
    got = dj._selected(cap, about, "basis", True)
    assert [f["id"] for f in got["findings"]] == [3, 4]
    assert got["findings_not_about_this_design"].startswith("2 findings")
    assert got["findings_disputed_or_unsupported"].startswith("2 findings")
    own = {"findings": [{"id": 7, "finding": "The seat height suits most users."},
                        {"id": 8, "finding": "Ash costs 900 euro per cubic metre."},
                        {"id": 9, "finding": "The jaw closes on the clamp load from the foot bar."}]}
    assert [f["id"] for f in dj._selected(own, about, "costs", False)["findings"]] == [8, 7, 9]
    assert [f["id"] for f in dj._selected(own, about, "calculations", False)["findings"]] == [9, 7, 8]


# ---------------------------------------------------------------------------
# Research builds on earlier research (maintainer decision 2026-12-12)
# ---------------------------------------------------------------------------


def sibling_projects(client, pid, code="WATER-2"):
    """A second project implementing the same capability as pid."""
    peer = project(client, code=code)
    post_graph(client, {
        "origin": "maintainer", "proposed_by": "test",
        "capabilities": [{"code": "slow-sand-filtration", "name": "Slow sand filtration"}],
        "implementations": [
            {"code": "ssf-a", "kind": "technology", "capability": "slow-sand-filtration", "name": "Filter A",
             "project_id": pid},
            {"code": "ssf-b", "kind": "technology", "capability": "slow-sand-filtration", "name": "Filter B",
             "project_id": peer}]})
    return peer


def test_a_claimed_research_job_gets_what_ac_already_knows(client):
    pid = admitted_project(client)
    peer = sibling_projects(client, pid)
    sql("INSERT INTO findings (project_id, finding, confidence) VALUES "
        "(%s, 'Own: 50 L/h for a year', 0.7), (%s, 'Peer: the biofilm takes two weeks', 0.8)",
        pid, peer)
    sql("INSERT INTO findings (project_id, finding, confidence, status) VALUES "
        "(%s, 'Old: superseded claim', 0.9, 'superseded')", pid)
    discover(client)
    job = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    known = job["input"]["known"]
    assert known["subject"]["kind"] == "design"
    assert [f["finding"] for f in known["findings"]] == ["Own: 50 L/h for a year"]
    # Sharing a capability passes no knowledge (closeout 2026-12-17): only the
    # graph's relationships do.
    assert "related_findings" not in known
    assert not any("Peer" in f["finding"] for r in known["inherited"] for f in r["findings"])
    assert job["input"]["instructions"].count("'known' is what Applied Commons") == 1
    assert '"revisions"' in job["input"]["output_format"]


def test_a_job_queued_before_the_libraries_gets_them_when_claimed(client):
    from research import LIBRARIES
    pid = admitted_project(client)
    discover(client)
    old = ("Find sources. Use web search and page extraction. Work only from sources "
           "you actually retrieved.")
    sql("UPDATE jobs SET input = jsonb_set(input, '{instructions}', to_jsonb(%s::text)) "
        "WHERE job_type = 'literature-collection' AND project_id = %s", old, pid)
    job = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert job["input"]["instructions"].startswith(old)
    assert job["input"]["instructions"].count(LIBRARIES) == 1
    assert "'known' is what Applied Commons" in job["input"]["instructions"]


def test_a_worker_revises_only_findings_it_was_shown(client):
    pid = admitted_project(client)
    other = project(client, code="OTHER-1")
    give_subject(other)
    [(own,)] = sql("INSERT INTO findings (project_id, finding, confidence) "
                   "VALUES (%s, 'Wrongly attributed claim', 0.6) RETURNING id", pid)
    [(foreign,)] = sql("INSERT INTO findings (project_id, finding, confidence) "
                       "VALUES (%s, 'Unrelated claim', 0.6) RETURNING id", other)
    discover(client)
    _, r = run_job(client, "literature-collection", {**FINDINGS, "revisions": [
        {"finding_id": own, "status": "superseded", "reason": "The URL is another paper."},
        {"finding_id": foreign, "status": "superseded", "reason": "Not shown."},
        {"finding_id": own, "status": "deleted"}]})
    assert r.status_code == 200, r.text
    assert r.json()["findings_revised"] == 1
    assert sql("SELECT status FROM findings WHERE id = %s", own) == [("superseded",)]
    assert sql("SELECT status FROM findings WHERE id = %s", foreign) == [("draft",)]


def test_nothing_new_is_a_valid_research_result(client):
    admitted_project(client)
    discover(client)
    _, r = run_job(client, "literature-collection",
                   {"summary": "The known findings already answer this."})
    assert r.status_code == 200, r.text
    assert r.json()["findings"] == 0


def test_a_review_consolidates_and_triages_its_questions(client):
    pid = admitted_project(client)
    run_job(client, "literature-collection", FINDINGS)
    [(dup,)] = sql("INSERT INTO questions (project_id, question, status) VALUES "
                   "(%s, 'What flow does it sustain over a year?', 'candidate') RETURNING id", pid)
    discover(client)
    job = claim(client, APOLLO, ["project-review"]).json()["job"]
    assert [q["id"] for q in job["input"]["known"]["questions"]] == [dup]
    out = review_output("build")
    out["review_knowledge"] = {"conclusions": ["Sustains 50 L/h (flow study)",
                                               "Works with locally washed sand (flow study)"],
                               "recommended_design": "Two beds in parallel",
                               "open": ["Winter performance"]}
    out["question_status"] = [{"id": dup, "status": "duplicate"}, {"id": 99999, "status": "open"}]
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": out})
    assert r.status_code == 200, r.text
    assert r.json()["outcome"] == "build" and r.json()["questions_triaged"] == 1
    assert sql("SELECT status FROM questions WHERE id = %s", dup) == [("duplicate",)]
    [(stored,)] = sql("SELECT output->'review'->'knowledge' FROM jobs WHERE id = %s", job["id"])
    assert stored["recommended_design"] == "Two beds in parallel"
    # A project on the same capability learns nothing from it; a design of the
    # reviewed technology inherits its conclusions, less unsourced figures.
    peer = sibling_projects(client, pid)
    import main
    from psycopg.rows import dict_row
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        assert main._knowledge(cur, peer)["inherited"] == []
    sql("UPDATE projects SET implementation_id = %s WHERE id = %s",
        graph_id("implementations", "hand-pump-afridev"), pid)
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "afridev-variant", "capability": "pumping", "name": "Afridev variant",
         "technology": "hand-pump-afridev", "project_id": peer}]})
    sql("UPDATE projects SET implementation_id = %s WHERE id = %s",
        graph_id("implementations", "afridev-variant"), peer)
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        known = main._knowledge(cur, peer)
    [got] = known["inherited"]
    assert got["from"] == "hand-pump-afridev" and got["path"].endswith("-realises-> hand-pump-afridev")
    assert got["conclusions"] == ["Works with locally washed sand (flow study)"]
    assert known["withheld"]["figure without a cited source"] >= 1


def test_the_record_carries_consolidated_knowledge_and_hides_superseded_findings(client):
    pid = admitted_project(client)
    [(gone,)] = sql("INSERT INTO findings (project_id, finding, confidence, status) "
                    "VALUES (%s, 'Wrong figure', 0.8, 'superseded') RETURNING id", pid)
    [(doubt,)] = sql("INSERT INTO findings (project_id, finding, confidence, status) "
                     "VALUES (%s, 'Contested figure', 0.8, 'disputed') RETURNING id", pid)
    record = client.get(f"/projects/{pid}/record").json()
    assert record["knowledge"] is None
    shown = {f["id"]: f["status"] for f in record["other_findings"]}
    assert gone not in shown and shown[doubt] == "disputed"
    run_job(client, "literature-collection", FINDINGS)
    discover(client)
    job = claim(client, APOLLO, ["project-review"]).json()["job"]
    out = review_output("build")
    out["review_knowledge"] = {"conclusions": ["Sustains 50 L/h (flow study)"],
                               "recommended_design": "Two beds in parallel"}
    r = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": out})
    assert r.status_code == 200, r.text
    knowledge = client.get(f"/projects/{pid}/record").json()["knowledge"]
    assert knowledge["knowledge"]["recommended_design"] == "Two beds in parallel"


def test_one_standard_verification_at_a_time_and_research_comes_first(client):
    import modular
    pid = project(client, code="SF-1")
    first, second = (job(client, "standard-verification", pid) for _ in range(2))
    research = job(client, "literature-collection", pid)
    sql("UPDATE jobs SET priority = %s WHERE id IN (%s, %s)",
        modular.VERIFY_PRIORITY, first, second)
    assert modular.VERIFY_PRIORITY < 0.5
    types = ["standard-verification", "literature-collection"]
    got = claim(client, APOLLO, types).json()["job"]
    assert got["id"] == research  # research before verification
    got = claim(client, APOLLO, types).json()["job"]
    assert got["job_type"] == "standard-verification"
    assert claim(client, APOLLO, types).json()["job"] is None  # the other waits
    sql("UPDATE jobs SET lease_until = NOW() - INTERVAL '1 minute' WHERE id = %s", got["id"])
    assert claim(client, APOLLO, types).json()["job"] is not None  # a lapsed lease frees it


# ---------------------------------------------------------------------------
# Capability maps (handovers 2026-12-13)
# ---------------------------------------------------------------------------


def water_map(**changes):
    m = {"key": "CM-WATERTEST", "primary": "Water", "also_serves": ["Energy"],
         "boundary": "One household's supply.",
         "thresholds": {"minimum": {"acceptance": "Volume metered over a week",
                                    "basis": "external", "sources": ["gingery-shop-from-scrap"]}},
         "nodes": [{"key": "WT01", "capability": "pumping"},
                   {"key": "WT02", "capability": "precision-turning", "optional": True}],
         "rules": [{"level": "minimum", "label": "pumped supply",
                    "expr": {"all": ["WT01", {"any": ["WT02", "metal-casting"]}]}}]}
    m.update(changes)
    return m


def test_a_map_is_stored_with_rules_in_capability_codes(client):
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    result = post_graph(client, update)
    assert result["counts"]["maps_stored"] == 1 and result["skipped"] == []
    [(m,)] = sql("SELECT map FROM needs WHERE code = 'safe-drinking-water'")
    assert m["key"] == "CM-WATERTEST" and m["thresholds"]["minimum"]["basis"] == "external"
    assert m["rules"][0]["expr"] == {"all": ["pumping",
                                             {"any": ["precision-turning", "metal-casting"]}]}
    doc = client.get("/graph/export?candidates=true").json()
    [need] = doc["needs"]
    assert need["map"]["nodes"][1] == {"key": "WT02", "capability": "precision-turning",
                                       "optional": True, "note": "", "covers": {}}
    assert doc["problems"] == [] and doc["pending"] == []


def test_a_map_with_a_broken_reference_is_refused_whole(client):
    update = turning_update()
    update["needs"][0]["map"] = water_map(
        nodes=[{"key": "WT01", "capability": "pumping"}, {"key": "WT01", "capability": "nope"}],
        also_serves=["Not a category"], sources=["no-such-source"],
        rules=[{"level": "minimum", "expr": {"all": ["WT09"]}},
               {"level": "baseline", "expr": {"maybe": ["WT01"]}}])
    result = post_graph(client, update)
    skipped = " | ".join(result["skipped"])
    for reason in ("node key WT01 used twice", "no capability 'nope'", "no category named",
                   "no source 'no-such-source'", "'WT09' is neither", "not a rule expression"):
        assert reason in skipped, reason
    assert sql("SELECT map FROM needs") == [({},)]
    # A map cannot be cut: more nodes than the limit is a refusal.
    too_many = turning_update()
    too_many["needs"][0]["map"] = water_map(
        nodes=[{"key": f"WT{i:02d}", "capability": "pumping"} for i in range(21)])
    assert client.post("/graph/updates", json=too_many).status_code == 422


def test_a_decided_need_keeps_its_map(client):
    post_graph(client, turning_update())
    approve(client, "needs", graph_id("needs", "safe-drinking-water"))
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    assert post_graph(client, update)["counts"]["maps_kept"] == 1
    assert sql("SELECT map FROM needs") == [({},)]


def test_hard_dependencies_cannot_close_a_cycle_but_feedback_can(client):
    post_graph(client, turning_update())
    back = turning_update(dependencies=[
        {"capability": "metal-casting", "requires": "precision-turning"}])
    result = post_graph(client, back)
    assert "would close a cycle of hard dependencies (metal-casting -> precision-turning -> " \
           "metal-casting)" in result["skipped"][0]
    loop = turning_update(dependencies=[
        {"capability": "metal-casting", "requires": "precision-turning", "kind": "feedback",
         "note": "the lathe turns the patterns"}])
    assert post_graph(client, loop)["skipped"] == []
    doc = client.get("/graph/export?candidates=true").json()
    assert {(d["capability"], d["kind"]) for d in doc["dependencies"]} == {
        ("precision-turning", "requires"), ("metal-casting", "feedback")}
    assert doc["problems"] == []


def test_alternatives_and_conditions_are_exported(client):
    update = turning_update(dependencies=[
        {"capability": "pumping", "requires": "metal-casting", "any_group": "parts",
         "condition": "a cast pump body"},
        {"capability": "pumping", "requires": "precision-turning", "any_group": "parts"}])
    post_graph(client, update)
    doc = client.get("/graph/export?candidates=true").json()
    deps = {d["requires"]: d for d in doc["dependencies"] if d["capability"] == "pumping"}
    assert deps["metal-casting"]["any_group"] == "parts"
    assert deps["metal-casting"]["condition"] == "a cast pump body"
    assert deps["precision-turning"]["condition"] == ""


def test_routes_are_kept_on_the_capability(client):
    update = turning_update()
    update["capabilities"][2]["routes"] = [
        {"name": "Buy a hand pump", "access": "purchase", "implementation": "hand-pump-afridev"},
        {"name": "Storage rack pack", "access": "fabricate", "pack": "AC-BP-ST"},
        {"name": "Odd", "access": "teleport"}]
    post_graph(client, update)
    doc = client.get("/graph/export?candidates=true").json()
    [pump] = [c for c in doc["capabilities"] if c["code"] == "pumping"]
    assert [r["access"] for r in pump["routes"]] == ["purchase", "fabricate", "other"]
    assert pump["routes"][1]["pack"] == "AC-BP-ST"
    bad = turning_update()
    bad["capabilities"][2]["routes"] = [{"name": "x pack", "pack": "../etc"}]
    assert client.post("/graph/updates", json=bad).status_code == 422


def test_the_approved_export_lists_what_it_refers_to_but_leaves_out(client):
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    post_graph(client, update)
    approve(client, "capabilities", graph_id("capabilities", "pumping"))
    approve(client, "capabilities", graph_id("capabilities", "precision-turning"))
    approve(client, "needs", graph_id("needs", "safe-drinking-water"))
    doc = client.get("/graph/export").json()
    assert {c["code"] for c in doc["capabilities"]} == {"pumping", "precision-turning"}
    # metal-casting is a candidate: named as pending, its edge kept.
    assert [p["code"] for p in doc["pending"]] == ["metal-casting"]
    assert doc["pending"][0]["status"] == "candidate"
    assert [d["requires"] for d in doc["dependencies"]] == ["metal-casting"]
    sql("UPDATE capabilities SET status = 'rejected' WHERE code = 'metal-casting'")
    doc = client.get("/graph/export").json()
    assert doc["pending"] == [] and doc["dependencies"] == []
    assert doc["problems"] == ["reference to a rejected or missing capability 'metal-casting'"]


def gap_task(key, **detail):
    return {"key": key, "kind": "capability-gap", "subject": "pumping",
            "title": f"Research {key}", "priority": 2,
            "detail": {"map": "CM-WATERTEST", "node": "WT01", "capabilities": ["pumping"],
                       "question": "q", "decision": "d", "boundaries": "b",
                       "deliverable": "a table", "stop_condition": "s", "next_action": "n",
                       "evidence": f"the sources that answer {key}", **detail}}


def open_tasks(client, *tasks):
    return client.post("/library/tasks", json={"tasks": list(tasks),
                                               "decided_by": "maintainer"})


def test_map_research_tasks_are_bounded_and_staged(client):
    unbounded = gap_task("map:CM-WATERTEST:WT-R1")
    del unbounded["detail"]["stop_condition"]
    assert open_tasks(client, unbounded).status_code == 422
    assert open_tasks(client, gap_task("map:x:a", depends_on=["nope"])).status_code == 422
    looped = open_tasks(client, gap_task("map:x:a", depends_on=["map:x:b"]),
                        gap_task("map:x:b", depends_on=["map:x:a"]))
    assert looped.status_code == 422 and "wait on each other" in looped.text
    r = open_tasks(client, gap_task("map:x:first"),
                   gap_task("map:x:second", depends_on=["map:x:first"]),
                   gap_task("map:x:later", active=False),
                   {**gap_task("map:x:site"), "kind": "field-work"})
    assert r.status_code == 200, r.text
    assert r.json() == {"opened": 4, "revised": 0, "kept": []}
    # Only the active task with nothing to wait for is researched; field work
    # is a person's.
    keys = [j["unit_key"] for j in discover(client)["library_research"]]
    assert keys == ["library-research:map:x:first"]
    [(payload,)] = sql("SELECT input FROM jobs WHERE unit_key = 'library-research:map:x:first'")
    assert [c["code"] for c in payload["context"]["capabilities"]] == []
    assert "stop condition" in payload["instructions"]
    [(first_id,)] = sql("SELECT id FROM library_tasks WHERE key = 'map:x:first'")
    client.post(f"/library/tasks/{first_id}", json={"status": "done", "note": "answered",
                                                     "decided_by": "maintainer"})
    # Its queued research job is not run.
    assert sql("SELECT status, error FROM jobs WHERE unit_key = 'library-research:map:x:first'") == [
        ("failed", "task done")]
    assert [j["unit_key"] for j in discover(client)["library_research"]] == [
        "library-research:map:x:second"]
    # Activating is a revision of an open task; a closed task is kept.
    r = open_tasks(client, gap_task("map:x:later", active=True), gap_task("map:x:first"))
    assert r.json() == {"opened": 0, "revised": 1, "kept": ["map:x:first"]}
    assert [j["unit_key"] for j in discover(client)["library_research"]] == [
        "library-research:map:x:later"]
    assert sql("SELECT detail->>'opened_by' FROM library_tasks WHERE key = 'map:x:later'") == [
        ("maintainer",)]


def test_a_map_task_runs_only_with_evidence_requirements_of_its_own(client):
    generic = "Published sources, each cited with a locator."
    none = gap_task("map:x:none")
    del none["detail"]["evidence"]
    assert open_tasks(client, none).status_code == 422
    r = open_tasks(client, gap_task("map:x:own"),
                   gap_task("map:x:shared-1", evidence=generic),
                   gap_task("map:x:shared-2", evidence=generic),
                   gap_task("map:x:marked", evidence="Its own words", evidence_generic=True))
    assert r.status_code == 200, r.text
    assert [j["unit_key"] for j in discover(client)["library_research"]] == [
        "library-research:map:x:own"]
    # Requirements written for one task admit it; the other keeps waiting
    # while it is marked generic.
    open_tasks(client, gap_task("map:x:shared-1", evidence="Table 3 of the named bulletin"),
               gap_task("map:x:shared-2", evidence=generic, evidence_generic=True))
    assert [j["unit_key"] for j in discover(client)["library_research"]] == [
        "library-research:map:x:shared-1"]


def test_a_map_task_sees_its_capabilities_and_map(client):
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    post_graph(client, update)
    open_tasks(client, gap_task("map:CM-WATERTEST:WT-R1"))
    discover(client)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'library-research'")
    assert [c["code"] for c in payload["context"]["capabilities"]] == ["pumping"]
    assert payload["context"]["map"]["code"] == "safe-drinking-water"
    assert payload["context"]["map"]["thresholds"]["minimum"]["basis"] == "external"


def test_an_approved_map_keeps_the_edges_between_its_pending_nodes(client):
    update = turning_update()
    update["needs"][0]["map"] = water_map(nodes=[
        {"key": "WT01", "capability": "pumping"},
        {"key": "WT02", "capability": "precision-turning"},
        {"key": "WT03", "capability": "metal-casting", "optional": True}])
    post_graph(client, update)
    approve(client, "needs", graph_id("needs", "safe-drinking-water"))
    doc = client.get("/graph/export").json()
    assert doc["capabilities"] == [] and doc["problems"] == []
    assert {p["code"] for p in doc["pending"]} == {"pumping", "precision-turning", "metal-casting"}
    assert [(d["capability"], d["requires"]) for d in doc["dependencies"]] == [
        ("precision-turning", "metal-casting")]


# ---------------------------------------------------------------------------
# Capability-map QA release (2026-12-13): level definitions, IF, PER,
# route parameters, dependency phases
# ---------------------------------------------------------------------------


def defined_level():
    return {"outcome": "Safe water for drinking and cooking",
            "demand": "Each person in the household", "conditions": "All year, including frost",
            "capacity": [{"metric": "litres per person per day", "target": 15, "unit": "l",
                          "state": "evidenced", "source": "gingery-shop-from-scrap",
                          "locator": "p. 1"}],
            "criteria": [{"metric": "E. coli", "target": None, "unit": "CFU/100 ml",
                          "compare": "<=", "state": "unknown",
                          "research": "map:CM-WATERTEST:WT-R1"}],
            "safety": "Treatment verified before use", "jurisdiction": "Estonia (EU)",
            "verification": "Metered for a week; one laboratory test",
            "evidence": "Meter log and test report",
            "unknowns": [{"question": "Winter yield of the source", "significance": "sets storage",
                          "research": "map:CM-WATERTEST:WT-R1"}]}


def levels_map(**changes):
    m = water_map(
        thresholds={"minimum": defined_level(), "baseline": {"acceptance": "Sampled monthly"}},
        sets={"households": {"members": ["main house", "workshop"], "basis": "site profile"}},
        nodes=[{"key": "WT01", "capability": "pumping",
                "covers": {"households": ["main house", "workshop"]}},
               {"key": "WT02", "capability": "precision-turning", "optional": True}],
        rules=[{"level": "minimum", "expr": {"per": {"set": "households", "each": "WT01"}}},
               {"level": "baseline", "expr": {"all": [
                   "WT01", {"if": {"condition": "a pump is made locally", "then": "WT02"}}]}}],
        site_profile="proving-ground-estonia")
    m.update(changes)
    return m


def test_levels_hold_definitions_sets_and_conditions(client):
    update = turning_update()
    update["needs"][0]["map"] = levels_map()
    result = post_graph(client, update)
    assert result["skipped"] == [] and result["counts"]["maps_stored"] == 1
    doc = client.get("/graph/export?candidates=true").json()
    [need] = doc["needs"]
    m = need["map"]
    assert m["rules"][0]["expr"] == {"per": {"set": "households", "each": "pumping"}}
    assert m["rules"][1]["expr"] == {"all": ["pumping", {"if": {
        "condition": "a pump is made locally", "then": "precision-turning"}}]}
    assert m["sets"]["households"]["members"] == ["main house", "workshop"]
    assert m["nodes"][0]["covers"] == {"households": ["main house", "workshop"]}
    mini = m["thresholds"]["minimum"]
    assert mini["capacity"][0]["state"] == "evidenced" and mini["capacity"][0]["target"] == 15
    assert mini["criteria"][0]["target"] is None and mini["criteria"][0]["compare"] == "<="
    assert mini["unknowns"][0]["research"] == "map:CM-WATERTEST:WT-R1"
    assert m["site_profile"] == "proving-ground-estonia"
    # Nothing is observed yet: a complete definition is "defined", never met.
    assert need["acceptance"] == {"minimum": "acceptance criteria defined",
                                  "baseline": "acceptance criteria incomplete",
                                  "improved": "acceptance criteria incomplete"}
    assert "evidenced" in doc["scales"]["value_states"]
    assert "maintenance" in doc["scales"]["dependency_phases"]
    assert doc["problems"] == []


def test_per_and_coverage_must_name_defined_sets(client):
    update = turning_update()
    update["needs"][0]["map"] = levels_map(
        nodes=[{"key": "WT01", "capability": "pumping",
                "covers": {"households": ["barn"], "loads": ["pump"]}}],
        rules=[{"level": "minimum", "expr": {"per": {"set": "journeys", "each": "WT01"}}},
               {"level": "baseline", "expr": {"if": {"condition": " ", "then": "WT01"}}},
               {"level": "best", "expr": "WT01"}])
    skipped = " | ".join(post_graph(client, update)["skipped"])
    for reason in ("per over unknown set 'journeys'", "covers unknown set 'loads'",
                   "'barn' is not a member of set 'households'", "an if needs a condition",
                   "rule level 'best'"):
        assert reason in skipped, reason
    assert sql("SELECT map FROM needs") == [({},)]
    # An unknown source behind a criterion is refused like any other.
    update = turning_update()
    level = defined_level()
    level["capacity"][0]["source"] = "no-such-source"
    update["needs"][0]["map"] = levels_map(thresholds={"minimum": level})
    assert "no source 'no-such-source'" in " | ".join(post_graph(client, update)["skipped"])
    # A set lists each member once; a value state is one of the six.
    update = turning_update()
    update["needs"][0]["map"] = levels_map(sets={"households": {"members": ["a", "a"]}})
    assert client.post("/graph/updates", json=update).status_code == 422
    update = turning_update()
    level = defined_level()
    level["capacity"][0]["state"] = "pretty sure"
    update["needs"][0]["map"] = levels_map(thresholds={"minimum": level})
    post_graph(client, update)
    [(m,)] = sql("SELECT map FROM needs")
    assert m["thresholds"]["minimum"]["capacity"][0]["state"] == "unknown"


def test_route_parameters_and_dependency_phases(client):
    update = turning_update()
    update["dependencies"].append(
        {"capability": "pumping", "requires": "metal-casting", "phase": "maintenance"})
    update["capabilities"][2]["routes"] = [
        {"name": "Buy a hand pump", "access": "purchase",
         "parameters": {"capital_cost": {"value": 450, "unit": "EUR", "state": "estimated",
                                         "currency": "EUR", "price_date": "2026-11",
                                         "basis": "two quotes"},
                        "operating_life": {"state": "bogus"}}}]
    assert post_graph(client, update)["skipped"] == []
    doc = client.get("/graph/export?candidates=true").json()
    [pump] = [c for c in doc["capabilities"] if c["code"] == "pumping"]
    p = pump["routes"][0]["parameters"]
    assert p["capital_cost"]["value"] == "450" and p["capital_cost"]["state"] == "estimated"
    assert p["operating_life"]["state"] == "unknown"
    phases = {(d["capability"], d["requires"]): d["phase"] for d in doc["dependencies"]}
    assert phases == {("pumping", "metal-casting"): "maintenance",
                      ("precision-turning", "metal-casting"): ""}
    bad = turning_update()
    bad["capabilities"][2]["routes"] = [{"name": "Buy one", "parameters": {"colour": {"value": "red"}}}]
    assert client.post("/graph/updates", json=bad).status_code == 422
    bad = turning_update(dependencies=[
        {"capability": "pumping", "requires": "metal-casting", "phase": "sometimes"}])
    assert client.post("/graph/updates", json=bad).status_code == 422



# ---------------------------------------------------------------------------
# Semantic consolidation 2026-12-14, section 6: agent admission and output
# ---------------------------------------------------------------------------


def test_admission_needs_a_capability_on_an_approved_map(client, monkeypatch):
    monkeypatch.delenv("ADMIT_OFF_MAP")
    seed_gap()
    discover(client, limit=1)
    run_job(client, "candidate-discovery", candidates("Slow Sand Filter"))  # names no technology
    assert discover(client)["assessment"] == []  # no design: it could never be admitted
    [(pid,)] = sql("SELECT id FROM projects")
    post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer (test)",
                        "implementations": [{"code": "sand-pump-design", "capability": "pumping",
                                             "technology": "hand-pump-afridev", "project_id": pid,
                                             "name": "Slow Sand Filter pump design"}]})
    [job] = discover(client)["assessment"]
    [(payload,)] = sql("SELECT input FROM jobs WHERE id = %s", job["id"])
    # Judged against its capability and the maps that use it, not a need brief.
    assert payload["capability"]["code"] == "pumping" and "need_brief" not in payload
    assert payload["capability"]["technology"]["code"] == "hand-pump-afridev"
    assert payload["capability"]["maps"][0]["need"] == "safe-drinking-water"
    assert "criteria of the capability maps" in payload["instructions"]
    run_job(client, "candidate-assessment", strong_assessment())
    sql("UPDATE needs SET status = 'candidate' WHERE code = 'safe-drinking-water'")
    assert discover(client)["admitted"] == []  # pumping is on no approved map
    sql("UPDATE needs SET status = 'approved' WHERE code = 'safe-drinking-water'")
    [admitted] = discover(client)["admitted"]
    assert admitted["project_id"] == pid


def test_misclassified_agent_records_are_refused(client):
    post_graph(client, turning_update())
    sql("UPDATE capabilities SET status = 'rejected', decision_note = 'Superseded 2026-12-14' "
        "WHERE code = 'metal-casting'")
    agent = {"origin": "applied-commons", "proposed_by": "ac-research worker (test)",
             "summary": "classification"}
    r = post_graph(client, {**agent, "capabilities": [
        {"code": "afridev", "name": "Afridev hand pump"},    # a technology already held
        {"code": "water-pumping", "name": "Pumping water"},  # the same function again
        {"code": "gingery-lathe", "name": "Turn metal"},      # a design's code
        {"code": "deburring", "name": "Deburr cut metal"}],   # well formed
        "links": [{"capability": "metal-casting", "category": "Energy"}],
        "dependencies": [{"capability": "precision-turning", "requires": "metal-casting"}],
        "implementations": [
            {"code": "pumping", "kind": "technology", "capability": "pumping", "name": "Pump", "pathway": "purchase"},
            {"code": "afridev-2", "kind": "technology", "capability": "pumping", "name": "Afridev Hand-Pump",
             "pathway": "purchase"},
            {"code": "india-mark-ii", "kind": "technology", "capability": "pumping", "name": "India Mark II",
             "pathway": "purchase"}],
        "assessments": [{"subject_type": "capability", "subject": "metal-casting",
                         "attribute": "bootstrap_level", "value": "B2", "state": "INFERRED"}]})
    why = " | ".join(r["skipped"])
    assert "capability afridev: is the technology or design hand-pump-afridev" in why
    assert "capability water-pumping: is the capability pumping again" in why
    assert "capability gingery-lathe: is the technology or design gingery-lathe" in why
    assert "capability metal-casting is retired" in why
    assert "dependency precision-turning -> metal-casting: a retired capability" in why
    assert "implementation pumping: is a capability's code" in why
    assert "implementation afridev-2: is the implementation hand-pump-afridev again" in why
    assert "a rejected or retired record" in why
    assert len(r["skipped"]) == 8
    assert r["counts"].get("capabilities_created") is None
    assert r["quarantined"] == ["capability deburring"]  # well formed, held for the maintainer
    assert r["counts"].get("implementations_created") == 1  # india-mark-ii
    # The maintainer's own updates are not second-guessed.
    mine = post_graph(client, {"origin": "maintainer", "proposed_by": "maintainer",
                               "capabilities": [{"code": "afridev", "name": "Afridev hand pump"}]})
    assert mine["skipped"] == [] and mine["counts"].get("capabilities_created") == 1


# Section 23 of the controlling instruction (2026-12-15): positive and
# negative tests of the architecture lock.

AGENT = {"origin": "applied-commons", "proposed_by": "ac-research worker (test)",
         "summary": "lock test"}
MAINTAINER = {"origin": "maintainer", "proposed_by": "maintainer (test)"}


def locked_graph(client):
    """The turning graph, approved as the maintainer would leave it."""
    update = turning_update()
    update["needs"][0]["map"] = water_map()
    post_graph(client, update)
    for code in ("precision-turning", "pumping"):
        assert approve(client, "capabilities", graph_id("capabilities", code)).status_code == 200
    assert approve(client, "needs", graph_id("needs", "safe-drinking-water")).status_code == 200


def architecture():
    return (sql("SELECT code, name, status, revision, map FROM needs ORDER BY code"),
            sql("SELECT code, name, status, revision, description FROM capabilities "
                "ORDER BY code"),
            sql("SELECT capability_id, category_id, need_id, status, revision "
                "FROM capability_links ORDER BY 1, 2, 3"),
            sql("SELECT capability_id, requires_id, kind, status, revision "
                "FROM capability_dependencies ORDER BY 1, 2"))


def test_research_cannot_change_the_locked_architecture(client):
    locked_graph(client)
    before = architecture()
    r = post_graph(client, {**AGENT,
        "needs": [{"code": "safe-drinking-water", "category": "water", "name": "Water, renamed",
                   "map": water_map(nodes=[{"key": "WT01", "capability": "pumping"}],
                                    rules=[{"level": "minimum", "expr": {"all": ["WT01"]}}])},
                  {"code": "workshop-access", "category": "water", "name": "A new need"}],
        "capabilities": [{"code": "pumping", "name": "Lift water", "description": "redefined"},
                         {"code": "deburring", "name": "Deburr cut metal"}],
        "links": [{"capability": "pumping", "category": "Energy"}],
        "dependencies": [{"capability": "pumping", "requires": "precision-turning"}]})
    assert architecture() == before
    assert r["quarantined"] == [
        "need safe-drinking-water and its map", "need workshop-access",
        "capability pumping", "capability deburring", "link pumping -> Energy",
        "dependency pumping -> precision-turning"]
    assert r["counts"]["quarantined"] == 6
    # Held, not lost: the update keeps the proposal for the maintainer.
    [(payload, counts)] = sql("SELECT payload, counts FROM graph_updates WHERE id = %s",
                              r["update_id"])
    assert payload["capabilities"][1]["code"] == "deburring" and counts["quarantined"] == 6
    # The maintainer can make the same change.
    mine = post_graph(client, {**MAINTAINER, "capabilities": [
        {"code": "deburring", "name": "Deburr cut metal"}],
        "links": [{"capability": "deburring", "category": "Energy"}]})
    assert mine["quarantined"] == [] and mine["counts"]["capabilities_created"] == 1


def test_capabilities_name_functions_not_purchases_or_brands(client):
    post_graph(client, turning_update())
    for update in ({**AGENT}, {**MAINTAINER}):
        r = post_graph(client, {**update, "capabilities": [
            {"code": "seed-supply", "name": "Obtain seed suited to the site"},
            {"code": "buy-tools", "name": "Buy farm tools"},
            {"code": "prusa-printing", "name": "Print parts on a Prusa printer"},
            {"code": "lift-water", "name": "pumping  water"}]})
        why = " | ".join(r["skipped"])
        assert "seed-supply: names getting something, not a function" in why
        assert "buy-tools: names getting something" in why
        assert "prusa-printing: names a product, brand or place" in why
        assert "lift-water: is the capability pumping again" in why  # a duplicate
        assert len(r["skipped"]) == 4 and not r["quarantined"]
    assert sql("SELECT count(*) FROM capabilities")[0][0] == 3


def test_technologies_need_a_capability_and_agent_designs_a_technology(client):
    post_graph(client, turning_update())
    pid = project(client)
    sql("UPDATE projects SET form = 'hardware' WHERE id = %s", pid)
    r = post_graph(client, {**AGENT, "implementations": [
        {"code": "orphan-tech", "capability": "no-such", "name": "Ram pump", "pathway": "other"},
        {"code": "lathe-x", "capability": "precision-turning", "name": "Lathe X",
         "pathway": "fabricate", "project_id": pid},
        {"code": "lathe-y", "capability": "precision-turning", "name": "Lathe Y",
         "pathway": "fabricate", "project_id": pid, "technology": "gingery-lathe"}]})
    why = " | ".join(r["skipped"])
    assert "implementation orphan-tech: no usable capability 'no-such'" in why
    assert f"implementation lathe-x: is a design (project {pid}); name the technology" in why
    assert r["counts"]["implementations_created"] == 1
    assert sql("SELECT t.code FROM implementations i JOIN implementations t "
               "ON t.id = i.technology_id WHERE i.code = 'lathe-y'") == [("gingery-lathe",)]


def test_invalid_maps_and_hard_dependency_cycles_are_refused(client):
    post_graph(client, turning_update())
    broken = water_map(nodes=[{"key": "WT01", "capability": "nope"}],
                       rules=[{"level": "minimum", "expr": {"all": ["WT01"]}}])
    for update in ({**AGENT}, {**MAINTAINER}):
        r = post_graph(client, {**update,
            "needs": [{"code": "safe-drinking-water", "category": "water",
                       "name": "Reliable access to safe drinking water", "map": broken}],
            "dependencies": [{"capability": "metal-casting", "requires": "precision-turning"}]})
        why = " | ".join(r["skipped"])
        assert "map safe-drinking-water: node WT01: no capability 'nope'" in why
        assert "would close a cycle of hard dependencies" in why
    assert sql("SELECT map FROM needs") == [({},)]


def test_unsupported_verification_claims_do_not_count(client):
    post_graph(client, turning_update())
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "lathe-y", "capability": "precision-turning", "name": "Lathe Y",
         "pathway": "fabricate", "technology": "gingery-lathe", "evidence_maturity": "E5"}]})
    r = post_graph(client, {**AGENT,
        "sources": [{"key": "https://karlsullivan.github.io/Applied-Commons/tech-turning.html",
                     "family": "karlsullivan.github.io", "source_type": "web",
                     "title": "Applied Commons: turning"}],
        "assessments": [
            {"subject_type": "implementation", "subject": "lathe-y",
             "attribute": "evidence_maturity", "value": "E5", "state": "SUPPORTED",
             "source": "https://karlsullivan.github.io/Applied-Commons/tech-turning.html"},
            {"subject_type": "implementation", "subject": "gingery-lathe",
             "attribute": "evidence_maturity", "value": "E4", "state": "SUPPORTED"}]})
    assert r["counts"]["downgraded"] == 2  # AC's own page is not independent evidence
    caps = client.get(f"/graph/capabilities/{graph_id('capabilities', 'precision-turning')}"
                      ).json()["implementations"]
    got = {i["code"]: i["evidence_maturity"] for i in caps}
    assert got["lathe-y"]["level"] == 0 and got["lathe-y"]["state"] == "unverified"
    assert got["lathe-y"]["subject"] == "design" and got["gingery-lathe"]["subject"] == "technology"
    # Evidence for the technology is not lowered or raised by one design's.
    post_graph(client, {**MAINTAINER, "assessments": [
        {"subject_type": "implementation", "subject": "gingery-lathe",
         "attribute": "evidence_maturity", "value": "E3", "state": "SUPPORTED",
         "source": "gingery-shop-from-scrap", "locator": "Book 2"}]})
    caps = client.get(f"/graph/capabilities/{graph_id('capabilities', 'precision-turning')}"
                      ).json()["implementations"]
    got = {i["code"]: i["evidence_maturity"]["level"] for i in caps}
    assert got == {"gingery-lathe": 3, "lathe-y": 0}


def test_an_approval_rests_on_the_review_of_the_current_revision(client):
    post_graph(client, turning_update())
    approve(client, "capabilities", graph_id("capabilities", "pumping"))
    sql("UPDATE implementations SET safety_critical = TRUE WHERE code = 'hand-pump-afridev'")
    pump = graph_id("implementations", "hand-pump-afridev")
    [(revision,)] = sql("SELECT revision FROM implementations WHERE id = %s", pump)
    review = ("INSERT INTO graph_reviews (subject_type, subject_id, revision, reviewer, "
              "recommendation, summary) VALUES ('implementation', %s, %s, 'reviewer', 'approve', "
              "'ok')")
    sql(review, pump, revision)
    # The record changes after its review: the old review no longer counts.
    post_graph(client, turning_update(implementations=[
        {"code": "hand-pump-afridev", "capability": "pumping", "name": "Afridev hand pump",
         "pathway": "purchase", "evidence_maturity": "E3", "safety_critical": True}]))
    r = approve(client, "implementations", pump)
    assert r.status_code == 409 and "waiting for its independent review" in r.json()["detail"]
    [(revision,)] = sql("SELECT revision FROM implementations WHERE id = %s", pump)
    sql(review, pump, revision)
    assert approve(client, "implementations", pump).status_code == 200


def test_research_jobs_carry_the_entity_definitions_at_claim(client):
    import research
    pid = project(client)
    lit, build = job(client, "literature-collection", pid), job(client, "build-pack", pid)
    sql("UPDATE jobs SET input = '{\"instructions\": \"Research it.\"}'")
    got = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert got["id"] == lit
    assert got["input"]["instructions"].count(research.ENTITIES) == 1
    assert "named without a technology" in research.ENTITIES
    got = claim(client, APOLLO, ["build-pack"]).json()["job"]
    assert got["id"] == build and research.ENTITIES not in got["input"]["instructions"]


def test_a_reconciliation_naming_a_retired_capability_or_a_technology_is_refused(client):
    client.post("/library/import", json=lib_package())
    post_graph(client, turning_update())
    sql("UPDATE capabilities SET status = 'rejected' WHERE code = 'metal-casting'")
    r = client.post("/library/research", json={
        "task_key": "reconcile:CAP15", "assessor": "ac-research worker (test)", "summary": "s",
        "claims": [{"attribute": "matches", "value": "metal-casting", "state": "INFERRED"},
                   {"attribute": "overlaps", "value": "gingery-lathe", "state": "INFERRED"},
                   {"attribute": "matches", "value": "pumping", "state": "INFERRED"}]})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["findings"] == 1 and body["refused"] == [
        "matches metal-casting: a retired capability",
        "overlaps gingery-lathe: a technology or design, not a capability"]
    assert sql("SELECT attribute, value FROM library_findings") == [("matches", "pumping")]


def test_approval_does_not_propagate_through_the_hierarchy(client):
    post_graph(client, turning_update())
    sql("UPDATE needs SET map = %s WHERE code = 'safe-drinking-water'",
        json.dumps({"key": "CM-T", "nodes": [{"key": "T1", "capability": "pumping"}]}))
    assert approve(client, "needs", graph_id("needs", "safe-drinking-water")).status_code == 200
    assert sql("SELECT status FROM capabilities WHERE code = 'pumping'") == [("candidate",)]
    assert approve(client, "capabilities", graph_id("capabilities", "pumping")).status_code == 200
    assert sql("SELECT status FROM implementations WHERE code = 'hand-pump-afridev'") == [
        ("candidate",)]
    assert sql("SELECT status FROM needs") == [("approved",)]


# ---------------------------------------------------------------------------
# Database architecture correction (controlling instruction phase 8,
# migration 035)
# ---------------------------------------------------------------------------

DOE_PUMPS = {"key": "doe-pumping-sourcebook-2006", "family": "us-doe", "source_type": "book_manual",
             "title": "Improving Pumping System Performance: A Sourcebook for Industry, 2nd ed.",
             "source_authority": "established-reference"}
MAG_PATENT = {"key": "us-5248245", "family": "uspto", "source_type": "other",
              "title": "US 5,248,245: Magnetically coupled centrifugal pump"}


def tech(code, name, capability="pumping", **extra):
    return {"code": code, "kind": "technology", "capability": capability, "name": name,
            "pathway": "purchase", **extra}


def pump_update():
    """Conventional and magnetic-drive centrifugal pumps: a generic technology,
    two specialisations, their parts, what enables, makes and maintains them."""
    return {**MAINTAINER, "sources": [DOE_PUMPS, MAG_PATENT],
            "implementations": [
                tech("centrifugal-pump", "Centrifugal pump"),
                tech("centrifugal-pump-sealed", "Centrifugal pump with a shaft seal",
                     parent="centrifugal-pump"),
                tech("centrifugal-pump-magnetic", "Magnetic-drive centrifugal pump",
                     parent="centrifugal-pump"),
                tech("mechanical-shaft-seal", "Mechanical shaft seal"),
                tech("magnetic-coupling", "Permanent-magnet coupling"),
                tech("electric-motor", "Electric motor"),
                tech("sand-casting", "Sand casting"),
                tech("seal-replacement", "Pump seal replacement")],
            "relations": [
                {"technology": "centrifugal-pump-sealed", "related": "mechanical-shaft-seal",
                 "kind": "composed-of", "state": "SUPPORTED", "source": DOE_PUMPS["key"]},
                {"technology": "centrifugal-pump-magnetic", "related": "magnetic-coupling",
                 "kind": "composed-of", "state": "SUPPORTED", "source": MAG_PATENT["key"]},
                {"technology": "centrifugal-pump", "related": "electric-motor",
                 "kind": "enabled-by", "state": "SUPPORTED", "source": DOE_PUMPS["key"]},
                {"technology": "centrifugal-pump-magnetic", "related": "centrifugal-pump-sealed",
                 "kind": "alternative-to"},
                {"technology": "centrifugal-pump", "related": "sand-casting",
                 "kind": "manufactured-with"},
                {"technology": "centrifugal-pump-sealed", "related": "seal-replacement",
                 "kind": "maintained-with", "state": "SUPPORTED", "source": DOE_PUMPS["key"]}]}


def pump_graph(client):
    post_graph(client, turning_update())
    return post_graph(client, pump_update())


def test_record_kinds_are_stated_and_enforced_by_the_database(client):
    pump_graph(client)
    cap = graph_id("capabilities", "pumping")
    pump = graph_id("implementations", "centrifugal-pump")
    insert = ("INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind, "
              "technology_id) VALUES (%s, %s, 'x', 'other', 'test', %s, %s)")
    with pytest.raises(psycopg.errors.CheckViolation):  # a design without its technology
        sql(insert, "bare-design", cap, "design", None)
    with pytest.raises(psycopg.errors.CheckViolation):  # a technology naming one
        sql(insert, "tech-with-tech", cap, "technology", pump)
    with pytest.raises(psycopg.errors.CheckViolation):  # kind is technology or design
        sql(insert, "other-kind", cap, "product", None)
    sql(insert, "a-design", cap, "design", pump)
    design = graph_id("implementations", "a-design")
    with pytest.raises(psycopg.errors.CheckViolation):  # a design's technology is a technology
        sql(insert, "design-of-design", cap, "design", design)
    with pytest.raises(psycopg.errors.CheckViolation):  # realised: it stays a technology
        sql("UPDATE implementations SET kind = 'design', technology_id = %s WHERE id = %s",
            graph_id("implementations", "electric-motor"), pump)
    with pytest.raises(psycopg.errors.NotNullViolation):
        sql("INSERT INTO implementations (code, capability_id, name, pathway, proposed_by) "
            "VALUES ('no-kind', %s, 'x', 'other', 'test')", cap)


def test_technologies_specialise_to_any_depth_without_cycles(client):
    pump_graph(client)
    r = post_graph(client, {**MAINTAINER, "implementations": [
        tech("centrifugal-pump-magnetic-plastic", "Plastic magnetic-drive centrifugal pump",
             parent="centrifugal-pump-magnetic"),
        tech("centrifugal-pump", "Centrifugal pump", parent="centrifugal-pump-magnetic-plastic"),
        tech("orphan", "Orphan", parent="no-such-technology"),
        {"code": "pump-design", "capability": "pumping", "name": "A pump design",
         "technology": "centrifugal-pump-sealed"},
        {"code": "child-of-design", "kind": "technology", "capability": "pumping",
         "name": "Child of a design", "parent": "pump-design"},
        {"code": "design-with-parent", "capability": "pumping", "name": "Design with a parent",
         "technology": "centrifugal-pump", "parent": "centrifugal-pump"}]})
    why = " | ".join(r["skipped"])
    assert "centrifugal-pump: parent 'centrifugal-pump-magnetic-plastic' would close a cycle" in why
    assert "orphan: parent 'no-such-technology' is not a live technology" in why
    assert "child-of-design: parent 'pump-design' is not a live technology" in why
    assert "design-with-parent: a design specialises nothing" in why
    assert len(r["skipped"]) == 4
    out = {i["code"]: i for i in client.get("/graph/export?candidates=true").json()["implementations"]}
    chain, code = [], "centrifugal-pump-magnetic-plastic"
    while code:
        chain.append(code)
        code = out[code]["parent"]
    assert chain == ["centrifugal-pump-magnetic-plastic", "centrifugal-pump-magnetic",
                     "centrifugal-pump"]
    assert out["pump-design"]["kind"] == "design" and out["pump-design"]["parent"] is None
    # The database refuses a cycle or a design as parent whatever writes it.
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("UPDATE implementations SET parent_id = %s WHERE code = 'centrifugal-pump'",
            graph_id("implementations", "centrifugal-pump-magnetic-plastic"))
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("UPDATE implementations SET parent_id = %s WHERE code = 'electric-motor'",
            graph_id("implementations", "pump-design"))


def test_technology_relations_are_typed_and_checked(client):
    r = pump_graph(client)
    assert r["skipped"] == [] and r["counts"]["technology_relations_created"] == 6
    rel = {(x["technology"], x["kind"], x["related"]): x
           for x in client.get("/graph/export?candidates=true").json()["relations"]}
    assert set(rel) == {
        ("centrifugal-pump-sealed", "composed-of", "mechanical-shaft-seal"),
        ("centrifugal-pump-magnetic", "composed-of", "magnetic-coupling"),
        ("centrifugal-pump", "enabled-by", "electric-motor"),
        ("centrifugal-pump-magnetic", "alternative-to", "centrifugal-pump-sealed"),
        ("centrifugal-pump", "manufactured-with", "sand-casting"),
        ("centrifugal-pump-sealed", "maintained-with", "seal-replacement")}
    assert rel[("centrifugal-pump", "enabled-by", "electric-motor")]["source"] == DOE_PUMPS["key"]
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pump-design", "capability": "pumping", "name": "A pump design",
         "technology": "centrifugal-pump-sealed"}]})
    r = post_graph(client, {**MAINTAINER, "relations": [
        {"technology": "mechanical-shaft-seal", "related": "centrifugal-pump-sealed",
         "kind": "composed-of"},
        {"technology": "centrifugal-pump", "related": "pump-design", "kind": "enabled-by"},
        {"technology": "centrifugal-pump", "related": "centrifugal-pump", "kind": "enabled-by"},
        {"technology": "centrifugal-pump", "related": "no-such", "kind": "enabled-by"}]})
    why = " | ".join(r["skipped"])
    assert "would close a cycle of composition" in why
    assert "pump-design is not a live technology" in why
    assert "cannot relate to itself" in why and "no-such is not a live technology" in why
    bad = client.post("/graph/updates", json={**MAINTAINER, "relations": [
        {"technology": "centrifugal-pump", "related": "electric-motor", "kind": "uses"}]})
    assert bad.status_code == 422
    # An agent's relation is held for the maintainer, never applied.
    r = post_graph(client, {**AGENT, "relations": [
        {"technology": "electric-motor", "related": "sand-casting", "kind": "manufactured-with"}]})
    assert r["quarantined"] == ["relation electric-motor manufactured-with sand-casting"]
    assert sql("SELECT count(*) FROM technology_relations")[0][0] == 6
    # The database holds the same rules.
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("INSERT INTO technology_relations (technology_id, related_id, kind) VALUES (%s, %s, "
            "'enabled-by')", graph_id("implementations", "electric-motor"),
            graph_id("implementations", "pump-design"))
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("INSERT INTO technology_relations (technology_id, related_id, kind) VALUES (%s, %s, "
            "'composed-of')", graph_id("implementations", "magnetic-coupling"),
            graph_id("implementations", "centrifugal-pump-magnetic"))
    # The maintainer rejects a relation as a link is rejected; it leaves the export.
    cast = rel[("centrifugal-pump", "manufactured-with", "sand-casting")]["id"]
    decide = {"decision": "rejected", "note": "not checked against a source"}
    assert client.post(f"/graph/relations/{cast}/decision", json=decide,
                       headers={"X-AC-Maintainer": ""}).status_code == 403
    assert client.post(f"/graph/relations/{cast}/decision", json=decide).json()["status"] == "rejected"
    left = {(x["technology"], x["kind"], x["related"])
            for x in client.get("/graph/export?candidates=true").json()["relations"]}
    assert ("centrifugal-pump", "manufactured-with", "sand-casting") not in left and len(left) == 5


def test_one_primary_capability_and_one_record_per_technology(client):
    pump_graph(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "lathe-pump", "capability": "precision-turning", "name": "Pump driven lathe",
         "technology": "centrifugal-pump"}]})
    out = {i["code"]: i for i in client.get("/graph/export?candidates=true").json()["implementations"]}
    # A design applied to another capability keeps its technology's as primary.
    assert out["lathe-pump"]["capability"] == "precision-turning"
    assert out["lathe-pump"]["primary_capability"] == "pumping"
    assert out["centrifugal-pump"]["primary_capability"] == "pumping"
    r = post_graph(client, {**MAINTAINER, "implementations": [
        tech("centrifugal-pump-2", "Centrifugal Pump", capability="precision-turning")]})
    assert "is the technology centrifugal-pump again" in r["skipped"][0]
    with pytest.raises(psycopg.errors.UniqueViolation):
        sql("INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind) "
            "VALUES ('dup', %s, 'CENTRIFUGAL PUMP', 'other', 'test', 'technology')",
            graph_id("capabilities", "precision-turning"))


def test_evidence_stays_with_its_record(client):
    """Evidence about a technology is not inherited by its specialisations or
    designs, and theirs does not raise it."""
    pump_graph(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pump-design", "capability": "pumping", "name": "A pump design",
         "technology": "centrifugal-pump-magnetic"}],
        "assessments": [{"subject_type": "implementation", "subject": "centrifugal-pump",
                         "attribute": "evidence_maturity", "value": "E4", "state": "SUPPORTED",
                         "source": DOE_PUMPS["key"], "locator": "p. 14"},
                        {"subject_type": "implementation", "subject": "pump-design",
                         "attribute": "evidence_maturity", "value": "E5", "state": "SUPPORTED",
                         "source": MAG_PATENT["key"]}]})
    caps = client.get(f"/graph/capabilities/{graph_id('capabilities', 'pumping')}"
                      ).json()["implementations"]
    got = {i["code"]: (i["evidence_maturity"]["level"], i["evidence_maturity"]["subject"])
           for i in caps}
    assert got["centrifugal-pump"] == (4, "technology")
    assert got["centrifugal-pump-magnetic"] == (0, "technology")
    assert got["pump-design"] == (5, "design")


def test_research_has_a_technical_subject(client):
    pid = admitted_project(client)
    [(design,)] = sql("SELECT id FROM implementations WHERE project_id = %s", pid)
    assert {r for r in sql("SELECT subject_implementation_id, subject_unresolved FROM questions "
                           "WHERE project_id = %s", pid)} == {(design, False)}
    run_job(client, "literature-collection", FINDINGS)
    assert sql("SELECT DISTINCT subject_implementation_id FROM findings") == [(design,)]
    # A project with no graph record has no subject: research on it is refused.
    plain = project(client, code="PLAIN-1")
    r = client.post("/questions", json={"project_id": plain, "question": "What flow?"})
    assert r.status_code == 409 and "technical subject" in r.json()["detail"]
    r = client.post("/questions", json={"project_id": plain, "question": "What flow?",
                                        "subject_capability": "pumping"})
    assert r.status_code == 200 and r.json()["subject_capability_id"] == graph_id(
        "capabilities", "pumping")
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("INSERT INTO findings (project_id, finding, confidence) VALUES (%s, 'x', 0.5)", plain)
    # A finding under a question takes the question's subject.
    sql("INSERT INTO findings (project_id, question_id, finding, confidence) VALUES "
        "(%s, %s, 'Flow is 1 L/s.', 0.5)", plain, r.json()["id"])
    assert sql("SELECT subject_capability_id FROM findings WHERE project_id = %s", plain) == [
        (graph_id("capabilities", "pumping"),)]
    # A job's findings on a project without a subject are not stored.
    jid = job(client, "literature-collection", plain)
    claimed = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert claimed["id"] == jid
    done = client.post(f"/jobs/{jid}/complete", json={"worker": APOLLO, "output": FINDINGS})
    assert done.status_code == 200 and done.json()["findings_without_subject"] == 1
    # History stays: a row marked unresolved needs no subject.
    sql("INSERT INTO questions (project_id, question, subject_unresolved) VALUES "
        "(%s, 'Old question', true)", plain)
    # What the project serves is derived from its graph record.
    record = client.get(f"/projects/{pid}/record").json()
    assert record["subject"]["kind"] == "design" and record["subject"]["capability"] == "pumping"
    assert {(s["need"], s["basis"]) for s in record["serves"]} >= {("safe-drinking-water", "map")}


def test_a_design_owns_its_pack_revisions(client):
    pump_graph(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "ac-bp-xx", "capability": "pumping", "name": "AC pump stand",
         "technology": "centrifugal-pump"},
        {"code": "other-design", "capability": "pumping", "name": "Other design",
         "technology": "centrifugal-pump"}]})
    sha_a, sha_b = "a" * 64, "b" * 64
    rev = {"design": "ac-bp-xx", "pack": "AC-BP-XX", "revision": "A",
           "manifest_path": "packs/AC-BP-XX/A/manifest.json", "manifest_sha256": sha_a,
           "status": "released"}
    r = post_graph(client, {**MAINTAINER, "revisions": [rev]})
    assert r["counts"]["design_revisions_created"] == 1
    r = post_graph(client, {**MAINTAINER, "revisions": [
        {**rev, "manifest_sha256": sha_b},  # released: its manifest is fixed
        {**rev, "design": "other-design", "revision": "B",
         "manifest_path": "packs/AC-BP-XX/B/manifest.json"},  # the pack is ac-bp-xx's
        {**rev, "design": "centrifugal-pump", "pack": "AC-BP-YY"},  # a technology
        {**rev, "revision": "B", "manifest_path": "packs/AC-BP-XX/B/manifest.json",
         "manifest_sha256": sha_b, "status": "draft"}]})
    why = " | ".join(r["skipped"])
    assert "released, so its manifest is fixed" in why
    assert "the pack belongs to another design" in why
    assert "'centrifugal-pump' is not a live engineering design" in why
    assert r["counts"]["design_revisions_created"] == 1
    out = client.get("/graph/export?candidates=true").json()["design_revisions"]
    assert [(x["design"], x["pack"], x["revision"], x["status"]) for x in out] == [
        ("ac-bp-xx", "AC-BP-XX", "A", "released"), ("ac-bp-xx", "AC-BP-XX", "B", "draft")]
    r = post_graph(client, {**AGENT, "revisions": [{**rev, "revision": "C",
                                                    "manifest_path": "packs/AC-BP-XX/C/m.json"}]})
    assert r["quarantined"] == ["pack AC-BP-XX revision C"]
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("INSERT INTO design_revisions (design_id, pack_id, revision, manifest_path, "
            "manifest_sha256) VALUES (%s, 'AC-BP-ZZ', 'A', 'packs/x/manifest.json', %s)",
            graph_id("implementations", "centrifugal-pump"), sha_a)


def test_only_the_maintainer_token_changes_the_architecture(client, monkeypatch, tmp_path):
    import main
    from fastapi.testclient import TestClient

    worker = TestClient(main.app)  # what an autonomous worker can send: no token
    forged = TestClient(main.app, headers={"X-AC-Maintainer": "not-the-token-" + "x" * 30})
    post_graph(client, turning_update())
    pumping = graph_id("capabilities", "pumping")
    pid = project(client)
    for c in (worker, forged):
        r = c.post("/graph/updates", json={**turning_update(), "proposed_by": "a worker"})
        assert r.status_code == 403, r.text
        assert c.post(f"/graph/capabilities/{pumping}/decision",
                      json={"decision": "approved"}).status_code == 403
        assert c.post(f"/projects/{pid}/steer", json={"steer": "build"}).status_code == 403
        assert c.post(f"/projects/{pid}/status", json={"status": "active"}).status_code == 403
    assert sql("SELECT status FROM capabilities WHERE id = %s", pumping) == [("candidate",)]
    # A worker's own update goes through the lock: structure is held.
    r = worker.post("/graph/updates", json={**AGENT, "capabilities": [
        {"code": "deburring", "name": "Deburr cut metal"}]})
    assert r.status_code == 200 and r.json()["quarantined"] == ["capability deburring"]
    # Research and reads stay open to workers.
    assert worker.get("/graph/export").status_code == 200
    # With the token the maintainer decides.
    assert approve(client, "capabilities", pumping).status_code == 200
    # No token on the server: every maintainer action is closed.
    monkeypatch.setenv("AC_MAINTAINER_TOKEN_FILE", str(tmp_path / "missing"))
    assert approve(client, "capabilities", graph_id("capabilities", "metal-casting")
                   ).status_code == 503
    # A short token is no token.
    short = tmp_path / "short"
    short.write_text("abc")
    monkeypatch.setenv("AC_MAINTAINER_TOKEN_FILE", str(short))
    assert TestClient(main.app, headers={"X-AC-Maintainer": "abc"}).post(
        f"/graph/capabilities/{pumping}/decision", json={"decision": "rejected"}).status_code == 503


# ---------------------------------------------------------------------------
# Final redevelopment closeout (# migration 036, knowledge.py)
# ---------------------------------------------------------------------------

def finding_on(code, text, job_id=None, confidence=0.7):
    [(fid,)] = sql("INSERT INTO findings (finding, confidence, subject_implementation_id, job_id) "
                   "VALUES (%s, %s, %s, %s) RETURNING id",
                   text, confidence, graph_id("implementations", code), job_id)
    return fid


def test_findings_are_verified_one_by_one_against_their_sources(client):
    """Finding-level verification (maintainer 2026-12-27): findings the maintainer
    names go, by record, to a literature job shown them with the sources their
    research read. It records per finding a status, the source, the location, the
    quoted passage, the reviewer and the date. Support needs an address the job
    read, a location and a passage; a contradicted finding is disputed."""
    from psycopg.types.json import Jsonb
    pump_graph(client)
    [(src_job,)] = sql("INSERT INTO jobs (job_type, worker, status, input) VALUES "
                       "('literature-collection', 'apollo-hermes', 'completed', '{}') RETURNING id")
    sql("INSERT INTO evidence (source_uri, title, metadata) VALUES (%s, %s, %s)",
        "https://blog.example/pumps", "A blog quoting the pump sourcebook", Jsonb({"job_id": src_job}))
    a, b, c = (finding_on("centrifugal-pump", t, src_job) for t in (
        "Head falls with the square of speed.", "Efficiency peaks near 70 %.", "Seals last 20 years."))
    [(loose,)] = sql("INSERT INTO findings (finding, confidence, subject_unresolved) VALUES ('no record', 0.5, true) RETURNING id")
    r = client.post("/findings/verification-requests",
                    json={"finding_ids": [a, b, c, loose, 999999], "note": "second-hand citations"})
    assert r.status_code == 200, r.text
    [queued] = r.json()["jobs"]
    assert queued["findings"] == [a, b, c] and queued["subject"] == "centrifugal-pump"
    assert {s["finding_id"]: s["why"] for s in r.json()["skipped"]} == {loose: "no record", 999999: "not found"}
    again = client.post("/findings/verification-requests", json={"finding_ids": [a]}).json()
    assert again == {"jobs": [], "skipped": [{"finding_id": a, "why": "already queued"}]}
    j = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert j["id"] == queued["job"] and [v["id"] for v in j["input"]["verify"]] == [a, b, c]
    assert sql("SELECT unit_key FROM jobs WHERE id = %s", j["id"]) == [
        (f"literature-collection:question:{queued['question']}",)]
    assert j["input"]["verify"][0]["sources_read"][0]["uri"] == "https://blog.example/pumps"
    assert '"verifications"' in j["input"]["output_format"]
    doe = "https://www.energy.gov/pump-sourcebook.pdf"
    complete(client, j, {"summary": "checked", "findings": [], "evidence": [
        {"source_uri": doe, "title": "Pump sourcebook", "source_type": "government"}], "verifications": [
        {"finding_id": a, "status": "supported", "source_url": doe + "#p31", "locator": "p. 31",
         "excerpt": "head varies as the square of speed"},
        {"finding_id": b, "status": "supported", "source_url": "https://unread.example/", "locator": "p. 1",
         "excerpt": "x"},
        {"finding_id": c, "status": "contradicted",
         "limitations": "The sourcebook gives 2 to 5 years for mechanical seals."},
        {"finding_id": loose, "status": "supported", "source_url": doe, "locator": "p. 2", "excerpt": "y"}]})
    got = {fid: (st, v) for fid, st, v in sql(
        "SELECT id, status, verification FROM findings WHERE id IN (%s, %s, %s)", a, b, c)}
    assert got[a][1]["status"] == "supported" and got[a][1]["locator"] == "p. 31"
    assert got[a][1]["reviewer"] == f"{APOLLO} (job {j['id']})" and got[a][1]["verified_at"]
    assert got[b][1] is None  # the address was not one the job read
    assert got[c][0] == "disputed" and "2 to 5 years" in got[c][1]["limitations"]
    own = client.get("/graph/implementations/centrifugal-pump/knowledge").json()["own"]
    shown = {f["id"]: f for f in own["findings"]}
    assert shown[a]["verification"]["status"] == "supported" and "verification" not in shown[b]


def test_the_admission_lock_holds_catalogue_growth_for_four_months(client):
    """Technology admission lock (maintainer 2026-12-27): while it stands an
    agent adds no technology and cannot rename one or move its primary
    capability; content and designs go on; a maintainer's new technology is a
    named exception. It lapses after four months or when lifted."""
    post_graph(client, {
        "origin": "maintainer", "proposed_by": "test", "summary": "a shop",
        "capabilities": [{"code": "shop", "name": "Workshop production"},
                         {"code": "yard", "name": "Yard work"}],
        "implementations": [{"code": "saws", "kind": "technology", "capability": "shop", "name": "Saws"}]})
    assert client.get("/graph/admission-lock").json()["locked"] is False
    due = client.post("/graph/admission-lock", json={"lock": True, "reason": "from new year",
                                                     "starts": "2999-01-01T00:00:00Z"}).json()
    assert due["locked"] is False and due["live"] is False and due["since"].startswith("2999-01-01")
    post_graph(client, {"origin": "applied-commons", "proposed_by": "an agent", "summary": "before the lock",
                        "implementations": [{"code": "clamps", "kind": "technology", "capability": "shop",
                                             "name": "Clamps"}]})
    assert sql("SELECT status FROM implementations WHERE code = 'clamps'") == [("candidate",)]
    state = client.post("/graph/admission-lock", json={"lock": True, "reason": "phase 2 pilot"}).json()
    assert state["locked"] is True and state["reason"] == "phase 2 pilot" and state["months"] == 4
    assert sql("SELECT (%s::timestamptz - %s::timestamptz) BETWEEN interval '119 days' AND interval '124 days'",
               state["until"], state["since"]) == [(True,)]
    agent = {"origin": "applied-commons", "proposed_by": "an agent", "summary": "growth"}
    out = post_graph(client, {**agent, "implementations": [
        {"code": "drills", "kind": "technology", "capability": "shop", "name": "Drills"},
        {"code": "saws", "kind": "technology", "capability": "yard", "name": "Cutting tools",
         "description": "Saws cut timber across and along the grain."},
        {"code": "saw-a", "capability": "shop", "name": "Saw A", "technology": "saws"}]})
    assert out["counts"]["held_by_lock"] == 2 and len(out["quarantined"]) == 2
    assert sql("SELECT code FROM implementations WHERE code = 'drills'") == []
    assert sql("SELECT i.name, c.code, i.description FROM implementations i JOIN capabilities c "
               "ON c.id = i.capability_id WHERE i.code = 'saws'") == [
        ("Saws", "shop", "Saws cut timber across and along the grain.")]
    assert sql("SELECT kind FROM implementations WHERE code = 'saw-a'") == [("design",)]
    maintainer = {"origin": "maintainer", "proposed_by": "test", "summary": "exception"}
    out = post_graph(client, {**maintainer, "implementations": [
        {"code": "planers", "kind": "technology", "capability": "shop", "name": "Planers"}]})
    assert "named exception" in str(out["skipped"]) and sql("SELECT 1 FROM implementations WHERE code = 'planers'") == []
    out = post_graph(client, {**maintainer, "implementations": [
        {"code": "planers", "kind": "technology", "capability": "shop", "name": "Planers",
         "lock_exception": "named by the maintainer"}]})
    assert out["counts"]["lock_exceptions"] == 1
    out = post_graph(client, {**maintainer, "implementations": [
        {"code": "saws-again", "kind": "technology", "capability": "shop", "name": "Saws",
         "lock_exception": "a duplicate"}]})
    assert "again" in str(out["skipped"]) and sql("SELECT 1 FROM implementations WHERE code = 'saws-again'") == []
    assert client.post("/graph/admission-lock", json={"lock": False, "reason": "lifted"}).json()["locked"] is False
    post_graph(client, {**agent, "implementations": [
        {"code": "drills", "kind": "technology", "capability": "shop", "name": "Drills"}]})
    assert sql("SELECT status FROM implementations WHERE code = 'drills'") == [("candidate",)]
    client.post("/graph/admission-lock", json={"lock": True, "reason": "again"})
    sql("UPDATE decisions SET created_at = NOW() - interval '4 months 1 day' WHERE decision = 'technology-lock'")
    assert client.get("/graph/admission-lock").json()["locked"] is False
    assert client.post("/graph/admission-lock", json={"lock": True, "reason": "x"},
                       headers={"X-AC-Maintainer": ""}).status_code == 403


def test_manufacturing_pathways_from_a_starting_configuration(client):
    """Manufacturing dependencies (maintainer 2026-12-27): a design is made with
    technologies by alternative routes; a built design provides its technology;
    parts never block a build and come from outside when nothing provides them;
    designs that need each other with no way in are reported as circular."""
    tech = [("hand-tools", "Hand tools"), ("power-tools", "Power tools"), ("benches", "Workbenches"),
            ("lathes", "Lathes"), ("mills", "Milling machines"), ("bearings", "Rolling bearings"),
            ("castings", "Sand casting"), ("electricity", "Mains electricity")]
    design = [("bench-a", "Bench A", "benches"), ("lathe-a", "Lathe A", "lathes"), ("mill-a", "Mill A", "mills"),
              ("foundry-a", "Foundry A", "castings"), ("loose-a", "Loose A", "power-tools")]
    out = post_graph(client, {
        "origin": "maintainer", "proposed_by": "test", "summary": "a workshop",
        "capabilities": [{"code": "shop", "name": "Workshop production"}],
        "implementations": [{"code": c, "kind": "technology", "capability": "shop", "name": n} for c, n in tech]
        + [{"code": c, "kind": "design", "capability": "shop", "name": n, "technology": t} for c, n, t in design],
        "relations": [
            {"technology": "bench-a", "related": "hand-tools", "kind": "manufactured-with", "route": "hand"},
            {"technology": "bench-a", "related": "power-tools", "kind": "manufactured-with", "route": "power"},
            {"technology": "lathe-a", "related": "benches", "kind": "manufactured-with"},
            {"technology": "lathe-a", "related": "castings", "kind": "manufactured-with"},
            {"technology": "lathe-a", "related": "bearings", "kind": "composed-of"},
            {"technology": "lathe-a", "related": "electricity", "kind": "enabled-by"},
            {"technology": "mill-a", "related": "lathes", "kind": "manufactured-with"},
            {"technology": "castings", "related": "mills", "kind": "manufactured-with"},
            {"technology": "castings", "related": "electricity", "kind": "enabled-by"},
            {"technology": "bench-a", "related": "lathes", "kind": "alternative-to"}]})
    assert any("bench-a alternative-to lathes" in s for s in map(str, out["skipped"]))
    r = client.post("/graph/updates", json={"origin": "maintainer", "proposed_by": "test", "summary": "x",
                                           "relations": [{"technology": "lathe-a", "related": "electricity",
                                                          "kind": "enabled-by", "route": "a"}]})
    assert r.status_code == 422
    alone = client.get("/graph/pathways", params={"have": "hand-tools"}).json()
    assert [[d["code"] for d in s["designs"]] for s in alone["steps"]] == [["bench-a"]]
    assert alone["steps"][0]["designs"][0]["route"] == "hand"
    assert {u["code"] for u in alone["unreachable"]} == {"foundry-a", "lathe-a", "mill-a"}
    assert alone["circular"] == [["foundry-a", "lathe-a", "mill-a"]]
    assert alone["unrecorded"] == ["loose-a"]
    seeded = client.get("/graph/pathways", params={"have": "hand-tools,castings"}).json()
    assert [[d["code"] for d in s["designs"]] for s in seeded["steps"]] == [
        ["bench-a"], ["lathe-a"], ["mill-a"], ["foundry-a"]]
    bench, lathe = seeded["steps"][0]["designs"][0], seeded["steps"][1]["designs"][0]
    assert bench["provides"] == "benches" and bench["enables"] == ["lathe-a"]
    assert lathe["uses"] == {"benches": "bench-a", "castings": "start"}
    assert lathe["parts"] == [{"technology": "bearings", "supplied_by": "external"}]
    assert lathe["operates_with"] == [{"technology": "electricity", "available": False}]
    assert seeded["external"] == {"bearings": ["lathe-a"]} and seeded["circular"] == []
    assert seeded["steps"][3]["designs"][0]["operates_with"] == [{"technology": "electricity", "available": False}]
    m = client.get("/graph/implementations/bench-a/manufacturing").json()
    assert m["provides"] == "benches" and m["enables"] == ["lathe-a"]
    assert m["routes"] == {"hand": [{"technology": "hand-tools", "designs": []}],
                           "power": [{"technology": "power-tools", "designs": ["loose-a"]}]}
    foundry = client.get("/graph/implementations/foundry-a/manufacturing").json()
    assert foundry["inherited_routes"] is True and foundry["inherited_kinds"] == ["enabled-by"]
    assert [x["technology"] for x in foundry["operates_with"]] == ["electricity"]
    starts = {s["key"]: s for s in client.get("/graph/pathways/starts").json()}
    assert "trac-used-tractor" in starts["agricultural"]["technologies"]
    assert "ws-hand-measuring-layout" in starts["agricultural"]["technologies"]
    assert "trac-used-tractor" not in starts["advanced"]["technologies"]
    assert client.get("/graph/pathways", params={"start": "nowhere"}).status_code == 404


def test_a_new_packs_material_findings_go_to_verification(client):
    """When a pack's stage is queued, the findings of its brief that state a
    quantity or a hazard and are not verified go to verification (maintainer
    2026-12-27); the rest of the brief does not, and a later stage queues none
    that is still waiting."""
    pump_graph(client)
    q = finding_on("centrifugal-pump", "Head falls to 3 m at half speed.")
    h = finding_on("centrifugal-pump", "Exposed couplings entangle clothing.")
    plain = finding_on("centrifugal-pump", "Pumps come in many colours.")
    done = finding_on("centrifugal-pump", "Efficiency peaks near 70 %.")
    brief = {"design": {"code": "afridev-hand-pump"}, "technology_knowledge": {"findings": [
        {"id": q, "finding": "Head falls to 3 m at half speed.", "quantitative": True},
        {"id": h, "finding": "Exposed couplings entangle clothing.", "quantitative": False},
        {"id": plain, "finding": "Pumps come in many colours.", "quantitative": False},
        {"id": done, "finding": "Efficiency peaks near 70 %.", "quantitative": True,
         "verification": {"status": "supported"}}]}}
    r = client.post("/packs/drafts/requests", json=draft_request(brief=brief)).json()
    assert r["queued"] and [j["findings"] for j in r["verification"]["jobs"]] == [[q, h]]
    later = client.post("/packs/drafts/requests", json=draft_request(brief=brief, stage="calculations")).json()
    assert later["queued"] and later["verification"]["jobs"] == []
    assert {s["why"] for s in later["verification"]["skipped"]} == {"already queued"}


def test_a_failed_verification_sends_what_rests_on_the_finding_back_for_review(client):
    """A finding found contradicted or not supported (maintainer 2026-12-27):
    the record it is about and each record citing it by number get a focused
    review of their current revision, once per verification job; each pack whose
    drafts were given it has it put to the next review of each revision."""
    from psycopg.types.json import Jsonb
    pump_graph(client)
    [(src_job,)] = sql("INSERT INTO jobs (job_type, worker, status, input) VALUES "
                       "('literature-collection', 'apollo-hermes', 'completed', '{}') RETURNING id")
    a = finding_on("centrifugal-pump", "Seals last 20 years.", src_job)
    ok = finding_on("centrifugal-pump", "Head falls with the square of speed.", src_job)
    sql("UPDATE implementations SET description = description || %s WHERE code = 'electric-motor'",
        f" Sources from AC research findings {a}-{a + 1}, not yet reviewed.")
    sql("INSERT INTO jobs (job_type, worker, status, input, unit_key) VALUES "
        "('build-pack', 'apollo-hermes', 'completed', %s, 'build-pack:draft:AC-BP-WB:A:basis:x')",
        Jsonb({"brief": {"technology_knowledge": {"findings": [{"id": a}]}}}))
    client.post("/findings/verification-requests", json={"finding_ids": [a, ok]})
    j = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    complete(client, j, {"summary": "checked", "findings": [], "evidence": [], "verifications": [
        {"finding_id": a, "status": "contradicted", "limitations": "The sourcebook gives 2 to 5 years.",
         "contradicting": [{"source_url": "https://www.energy.gov/pump-sourcebook.pdf", "locator": "p. 52"}]},
        {"finding_id": ok, "status": "source-unavailable"}]})
    rechecks = {k: v for k, v in sql(
        "SELECT unit_key, input->'maintainer_focus' FROM jobs WHERE unit_key LIKE %s",
        f"graph-review:%:recheck-{j['id']}")}
    pump, motor = graph_id("implementations", "centrifugal-pump"), graph_id("implementations", "electric-motor")
    assert sorted(k.split(":")[2] for k in rechecks) == sorted([str(pump), str(motor)])
    for focus in rechecks.values():
        assert focus["findings"] == [a] and "contradicted" in focus["note"] and "p. 52" in focus["note"]
    [(v,)] = sql("SELECT verification FROM findings WHERE id = %s", a)
    assert v["packs"] == ["AC-BP-WB"] and len(v["rechecks"]) == 2
    [(v_ok,)] = sql("SELECT verification FROM findings WHERE id = %s", ok)
    assert "rechecks" not in v_ok
    first = client.post("/packs/reviews/requests", json=pack_request()).json()["job"]
    [(inp,)] = sql("SELECT input FROM jobs WHERE id = %s", first["id"])
    assert inp["recheck_findings"] == [a] and any(f"finding {a} " in f for f in inp["focus"])
    second = client.post("/packs/reviews/requests", json=pack_request(manifest_sha256="b" * 64)).json()["job"]
    [(inp2,)] = sql("SELECT input FROM jobs WHERE id = %s", second["id"])
    assert "recheck_findings" not in inp2
    other = client.post("/packs/reviews/requests",
                        json=pack_request(revision="B", manifest_sha256="c" * 64)).json()["job"]
    [(inp3,)] = sql("SELECT input FROM jobs WHERE id = %s", other["id"])
    assert inp3["recheck_findings"] == [a]


def assessment(code, attribute, value, state="INFERRED", source=None, locator=""):
    return {"subject_type": "implementation", "subject": code, "attribute": attribute,
            "value": value, "state": state, **({"source": source} if source else {}),
            "locator": locator, "basis": "test"}


def pump_knowledge(client):
    """The pump graph with knowledge on its records, and a design of the
    magnetic-drive pump."""
    pump_graph(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "mag-pump-design", "capability": "pumping", "name": "Magnetic pump skid",
         "technology": "centrifugal-pump-magnetic"}],
        "assessments": [
            assessment("centrifugal-pump", "hazard.rotating_shaft",
                       "Exposed rotating couplings entangle clothing", "SUPPORTED",
                       DOE_PUMPS["key"], "p. 22"),
            assessment("centrifugal-pump", "evidence_maturity", "E4", "SUPPORTED",
                       DOE_PUMPS["key"], "p. 14"),
            assessment("centrifugal-pump", "performance.efficiency", "Best efficiency near 70 %"),
            assessment("centrifugal-pump", "performance.affinity",
                       "Head falls with the square of speed: 3 m at half speed from 12 m",
                       "SUPPORTED", DOE_PUMPS["key"], "p. 31"),
            assessment("centrifugal-pump", "validation.built", "Built many times", "SUPPORTED",
                       DOE_PUMPS["key"]),
            assessment("electric-motor", "hazard.electric_shock", "Live terminals under the cover",
                       "SUPPORTED", DOE_PUMPS["key"], "p. 40"),
            assessment("electric-motor", "performance.efficiency_class", "Premium efficiency class",
                       "SUPPORTED", DOE_PUMPS["key"], "p. 41")]})
    [(jid,)] = sql("INSERT INTO jobs (job_type, status, completed_at) VALUES "
                   "('literature-collection', 'completed', NOW()) RETURNING id")
    sql("INSERT INTO evidence (source_uri, title, metadata) VALUES (%s, %s, %s)",
        "https://example.org/pump-handbook", "Pump handbook",
        json.dumps({"job_id": jid, "worker": APOLLO}))
    return {
        "pump": finding_on("centrifugal-pump", "Cavitation erodes the impeller when the "
                           "suction head is too low", jid),
        "pump_figure": finding_on("centrifugal-pump", "Typical efficiency is 65 % at best flow"),
        "motor": finding_on("electric-motor", "Motors need overload protection sized to the "
                            "pump's duty point"),
        "coupling": finding_on("magnetic-coupling", "Strong magnets pinch fingers during "
                               "assembly"),
        "seal": finding_on("mechanical-shaft-seal", "Seal faces wear quickly if run dry"),
        "sealed": finding_on("centrifugal-pump-sealed", "Sealed pumps weep at the seal"),
        "casting": finding_on("sand-casting", "Green sand moulds need venting"),
        "seal_practice": finding_on("seal-replacement", "Replace both seal faces together"),
        "own": finding_on("mag-pump-design", "The skid needs a priming port"),
    }


def test_knowledge_is_inherited_along_the_graph_with_its_provenance(client):
    seed_gap()
    ids = pump_knowledge(client)
    k = client.get("/graph/implementations/mag-pump-design/knowledge").json()
    assert k["subject"]["kind"] == "design"
    assert k["subject"]["technology"] == "centrifugal-pump-magnetic"
    assert [f["id"] for f in k["own"]["findings"]] == [ids["own"]]
    got = {r["from"]["code"]: r for r in k["inherited"]}
    # Parents, components and what it depends on, each by its path.
    assert got["centrifugal-pump-magnetic"]["path_text"] == (
        "mag-pump-design -realises-> centrifugal-pump-magnetic")
    assert got["centrifugal-pump"]["path_text"] == (
        "mag-pump-design -realises-> centrifugal-pump-magnetic -specialises-> centrifugal-pump")
    assert got["magnetic-coupling"]["path"][-1]["via"] == "composed-of"
    assert got["magnetic-coupling"]["path"][-1]["source"] == MAG_PATENT["key"]
    motor = got["electric-motor"]
    assert motor["path_text"].endswith("-specialises-> centrifugal-pump -enabled-by-> electric-motor")
    assert "depends on to work" in motor["applies"]
    # A part passes on what describes it wherever it is used (presentation
    # refinement 2026-12-18, section 2): its hazard, not its findings or its
    # performance, which concern its own uses.
    assert motor["findings"] == [] and ids["motor"]
    assert [a["attribute"] for a in motor["assessments"]] == ["hazard.electric_shock"]
    assert got["magnetic-coupling"]["findings"] == []
    assert "general to every Centrifugal pump" in got["centrifugal-pump"]["applies"]
    # An unsourced relation is followed and says so.
    assert "is not sourced" in got["sand-casting"]["applies"]
    # An alternative, its components and its maintenance never apply.
    assert {"centrifugal-pump-sealed", "mechanical-shaft-seal", "seal-replacement"}.isdisjoint(got)
    # Provenance: the sources the stating job read.
    [pump_finding] = got["centrifugal-pump"]["findings"]
    assert pump_finding["id"] == ids["pump"]
    assert pump_finding["sources_read"] == [{"uri": "https://example.org/pump-handbook",
                                            "title": "Pump handbook"}]
    # Never inherited: grades, validation, unsourced figures.
    attrs = {a["attribute"]: a for a in got["centrifugal-pump"]["assessments"]}
    assert set(attrs) == {"hazard.rotating_shaft", "performance.affinity"}
    assert attrs["hazard.rotating_shaft"]["source"]["key"] == DOE_PUMPS["key"]
    assert attrs["hazard.rotating_shaft"]["locator"] == "p. 22"
    assert k["withheld"]["figure without a cited source"] == 2
    assert k["withheld"]["standing (approval, certification, validation, grade, licence)"] == 2
    # the motor's finding and performance, the coupling's and the casting's findings
    assert k["withheld"]["about the part's own uses (on its own record)"] == 4
    # Approval does not pass either: the design stays a candidate.
    assert approve(client, "implementations",
                   graph_id("implementations", "centrifugal-pump")).status_code == 200
    again = client.get("/graph/implementations/mag-pump-design/knowledge").json()
    assert again["subject"]["status"] == "candidate"
    assert all("status" not in a and "decided_by" not in a
               for r in again["inherited"] for a in r["assessments"])
    # The technology itself sees its components and enablers, not its designs.
    tech = client.get("/graph/implementations/centrifugal-pump-magnetic/knowledge").json()
    assert "mag-pump-design" not in {r["from"]["code"] for r in tech["inherited"]}
    assert client.get("/graph/implementations/no-such/knowledge").status_code == 404


def test_two_hop_inheritance_through_a_component(client):
    """A system that contains a pump learns what holds for the pump and for
    the motor the pump depends on, not what holds for the pump's own parts'
    alternatives."""
    pump_knowledge(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        tech("recirculating-system", "Recirculating water system")],
        "relations": [{"technology": "recirculating-system", "related": "centrifugal-pump-sealed",
                       "kind": "composed-of", "state": "SUPPORTED", "source": DOE_PUMPS["key"]}]})
    k = client.get("/graph/implementations/recirculating-system/knowledge").json()
    paths = {r["from"]["code"]: r["path_text"] for r in k["inherited"]}
    assert paths["centrifugal-pump-sealed"] == (
        "recirculating-system -composed-of-> centrifugal-pump-sealed")
    assert paths["mechanical-shaft-seal"].endswith("-composed-of-> mechanical-shaft-seal")
    assert paths["electric-motor"] == (
        "recirculating-system -composed-of-> centrifugal-pump-sealed -specialises-> "
        "centrifugal-pump -enabled-by-> electric-motor")
    assert "seal-replacement" in paths  # the sealed pump is kept working by it
    assert "centrifugal-pump-magnetic" not in paths and "magnetic-coupling" not in paths
    # A one-hop record's own relations are not followed.
    post_graph(client, {**MAINTAINER, "implementations": [tech("copper-winding", "Copper winding")],
                        "relations": [{"technology": "electric-motor", "related": "copper-winding",
                                       "kind": "composed-of"}]})
    finding_on("copper-winding", "Windings fail when insulation overheats")
    k = client.get("/graph/implementations/recirculating-system/knowledge").json()
    assert "copper-winding" not in {r["from"]["code"] for r in k["inherited"]}
    motor = client.get("/graph/implementations/electric-motor/knowledge").json()
    assert "copper-winding" in {r["from"]["code"] for r in motor["inherited"]}


def test_a_routed_component_passes_its_knowledge_on_with_its_route(client):
    """A part on one route only (maintainer 2026-12-28): a generator's engine
    is not in its tractor-driven form. The knowledge still applies, and says
    on which route; an unrouted part says nothing of routes."""
    pump_knowledge(client)
    post_graph(client, {**MAINTAINER, "implementations": [
        tech("pump-set", "Pump set"), tech("diesel-engine", "Diesel engine")],
        "relations": [
            {"technology": "pump-set", "related": "centrifugal-pump-sealed", "kind": "composed-of"},
            {"technology": "pump-set", "related": "diesel-engine", "kind": "composed-of",
             "route": "engine-driven"},
            {"technology": "pump-set", "related": "electric-motor", "kind": "composed-of",
             "route": "mains"}]})
    finding_on("diesel-engine", "Engines need their exhaust led outside")
    k = client.get("/graph/implementations/pump-set/knowledge").json()
    got = {r["from"]["code"]: r for r in k["inherited"]}
    engine = got["diesel-engine"]
    assert engine["path_text"] == "pump-set -composed-of[engine-driven]-> diesel-engine"
    assert engine["path"][-1]["route"] == "engine-driven"
    assert engine["applies"].endswith("only on the engine-driven route of Pump set; "
                                      "the relation pump-set composed-of diesel-engine is not sourced")
    assert "route" not in got["centrifugal-pump-sealed"]["applies"]
    assert "route" not in got["centrifugal-pump-sealed"]["path"][-1]
    # Each routed part says its own route.
    assert "only on the mains route of Pump set" in got["electric-motor"]["applies"]
    rels = {(r["related"], r["route"]) for r in client.get("/graph/export", params={"candidates": True}).json()["relations"]
            if r["technology"] == "pump-set"}
    assert rels == {("centrifugal-pump-sealed", ""), ("diesel-engine", "engine-driven"),
                    ("electric-motor", "mains")}


def test_research_jobs_know_what_their_subject_inherits(client):
    pump_knowledge(client)
    seed_gap()
    r = client.post("/questions", json={"question": "How should the skid be primed?",
                                        "subject_implementation": "mag-pump-design"})
    assert r.status_code == 200, r.text
    assert r.json()["project_id"] is None
    assert client.post(f"/questions/{r.json()['id']}/status",
                       json={"status": "open"}).status_code == 200
    discover(client)
    job = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    assert job["project_id"] is None and job["question_id"] == r.json()["id"]
    assert job["input"]["subject"]["code"] == "mag-pump-design"
    known = job["input"]["known"]
    assert known["subject"]["code"] == "mag-pump-design"
    inherited = {i["from"]: i for i in known["inherited"]}
    assert inherited["electric-motor"]["path"].endswith("-enabled-by-> electric-motor")
    assert "applies" in inherited["electric-motor"]
    assert known["withheld"]["figure without a cited source"] == 2
    assert "known.inherited" in job["input"]["instructions"]
    # A worker may revise an inherited finding it was shown.
    pump_finding = inherited["centrifugal-pump"]["findings"][0]["id"]
    out = {**FINDINGS, "revisions": [{"finding_id": pump_finding, "status": "disputed",
                                      "reason": "Another source", "source_url": "https://x.org"}]}
    done = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": out})
    assert done.status_code == 200, done.text
    assert done.json()["findings"] == 1 and done.json()["findings_revised"] == 1
    [(project, subject, job_id)] = sql(
        "SELECT project_id, subject_implementation_id, job_id FROM findings "
        "WHERE finding = %s", FINDINGS["findings"][0]["finding"])
    assert (project, subject, job_id) == (None, graph_id("implementations", "mag-pump-design"),
                                          job["id"])
    k = client.get("/graph/implementations/mag-pump-design/knowledge").json()
    [new] = [f for f in k["own"]["findings"] if f["job_id"] == job["id"]]
    assert new["sources_read"][0]["uri"] == FINDINGS["evidence"][0]["source_uri"]


def test_capability_and_technology_research_needs_no_project(client):
    seed_gap()
    post_graph(client, pump_update())
    assert client.post("/questions", json={"question": "Which pump?"}).status_code == 422
    r = client.post("/questions", json={"question": "Which pumps suit a small farm?",
                                        "subject_capability": "pumping"})
    assert r.status_code == 200 and r.json()["project_id"] is None
    on_map = r.json()["id"]
    # A subject whose capability is on no approved map is not researched yet.
    post_graph(client, {**MAINTAINER, "implementations": [
        tech("lathe-generic", "Lathe", capability="metal-casting")]})
    off = client.post("/questions", json={"question": "Which lathe?",
                                          "subject_implementation": "lathe-generic"}).json()["id"]
    for qid in (on_map, off):
        client.post(f"/questions/{qid}/status", json={"status": "open"})
    finding_on("centrifugal-pump", "Cavitation erodes the impeller")
    created = discover(client)["created"]
    assert [c.get("question_id") for c in created] == [on_map]
    job = claim(client, APOLLO, ["literature-collection"]).json()["job"]
    k = job["input"]["known"]
    assert k["subject"] == {"type": "capability", "code": "pumping", "name": "Pumping water",
                            "status": "approved"}
    # A capability knows what its technologies hold, one hop down.
    [pump] = [i for i in k["inherited"] if i["from"] == "centrifugal-pump"]
    assert pump["path"] == "pumping -realised-by-> centrifugal-pump"


def test_research_inputs_take_what_is_served_from_the_graph(client):
    admitted_project(client)
    discover(client)
    [(inp,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-assessment'")
    assert "category" not in inp
    assert {(s["need"], s["basis"]) for s in inp["serves"]} >= {("safe-drinking-water", "map")}
    assert inp["layer"] == min(s["layer"] for s in inp["serves"])
    [(lit,)] = sql("SELECT input FROM jobs WHERE job_type = 'literature-collection' LIMIT 1")
    assert lit["subject"]["type"] == "design" and "maslow_level" not in lit


def test_a_reference_is_about_a_technology_and_is_not_a_design(client):
    pump_graph(client)
    r = post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pump-sourcebook", "kind": "reference", "capability": "pumping",
         "name": "Pumping sourcebook", "technology": "centrifugal-pump"},
        {"code": "loose-reference", "kind": "reference", "capability": "pumping",
         "name": "Loose reference"},
        {"code": "child-reference", "kind": "reference", "capability": "pumping",
         "name": "Child reference", "technology": "centrifugal-pump", "parent": "centrifugal-pump"}],
        "revisions": [{"design": "pump-sourcebook", "pack": "AC-BP-SB", "revision": "A",
                       "manifest_path": "packs/x/manifest.json", "manifest_sha256": "c" * 64}]})
    why = " | ".join(r["skipped"])
    assert "loose-reference: a reference needs the live technology" in why
    assert "child-reference: a reference specialises nothing" in why
    assert "pack AC-BP-SB revision A: 'pump-sourcebook' is not a live engineering design" in why
    out = {i["code"]: i for i in client.get("/graph/export?candidates=true").json()["implementations"]}
    assert out["pump-sourcebook"]["kind"] == "reference"
    assert out["pump-sourcebook"]["technology"] == "centrifugal-pump"
    assert out["pump-sourcebook"]["primary_capability"] == "pumping"
    # It inherits its technology's knowledge as a design does.
    finding_on("centrifugal-pump", "Cavitation erodes the impeller")
    k = client.get("/graph/implementations/pump-sourcebook/knowledge").json()
    assert k["inherited"][0]["path_text"] == "pump-sourcebook -realises-> centrifugal-pump"
    # What a reference states is known about its technology, and passes on.
    finding_on("pump-sourcebook", "Throttling a pump wastes energy")
    tk = client.get("/graph/implementations/centrifugal-pump-magnetic/knowledge").json()
    [ref] = [r for r in tk["inherited"] if r["from"]["code"] == "pump-sourcebook"]
    assert ref["path_text"] == ("centrifugal-pump-magnetic -specialises-> centrifugal-pump "
                                "-described-by-> pump-sourcebook")
    assert ref["applies"] == "stated in Pumping sourcebook, a reference on Centrifugal pump"
    assert [f["finding"] for f in ref["findings"]] == ["Throttling a pump wastes energy"]
    # The database holds the same rules.
    cap = graph_id("capabilities", "pumping")
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("INSERT INTO implementations (code, capability_id, name, pathway, proposed_by, kind) "
            "VALUES ('bare-ref', %s, 'x', 'other', 'test', 'reference')", cap)
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("UPDATE implementations SET kind = 'reference' WHERE code = 'centrifugal-pump'")
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "packed-design", "capability": "pumping", "name": "Packed design",
         "technology": "centrifugal-pump"}],
        "revisions": [{"design": "packed-design", "pack": "AC-BP-PD", "revision": "A",
                       "manifest_path": "packs/x/manifest.json", "manifest_sha256": "d" * 64}]})
    with pytest.raises(psycopg.errors.CheckViolation):
        sql("UPDATE implementations SET kind = 'reference' WHERE code = 'packed-design'")


def test_reviews_get_the_related_knowledge_as_context(client):
    import main
    from psycopg.rows import dict_row

    pump_knowledge(client)
    sid = graph_id("implementations", "mag-pump-design")
    [(jid,)] = sql("INSERT INTO jobs (job_type, status, input) VALUES ('graph-review', 'queued', "
                   "%s) RETURNING id", json.dumps({"subject_type": "implementation",
                                                   "subject_id": sid, "instructions": "Review."}))
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        [row] = cur.execute("SELECT * FROM jobs WHERE id = %s", (jid,)).fetchall()
        job = main._refresh_on_claim(cur, row)
        again = main._refresh_on_claim(cur, job)
        conn.commit()
    rk = again["input"]["related_knowledge"]
    assert "findings" not in rk  # its own claims are what it reviews
    assert {i["from"] for i in rk["inherited"]} >= {"centrifugal-pump", "electric-motor"}
    assert again["input"]["instructions"].count("context, not evidence") == 1
    # A capability's review knows what the technologies providing it hold.
    cid = graph_id("capabilities", "pumping")
    [(cj,)] = sql("INSERT INTO jobs (job_type, status, input) VALUES ('graph-review', 'queued', "
                  "%s) RETURNING id", json.dumps({"subject_type": "capability", "subject_id": cid,
                                                  "instructions": "Review."}))
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        [row] = cur.execute("SELECT * FROM jobs WHERE id = %s", (cj,)).fetchall()
        cap_job = main._refresh_on_claim(cur, row)
        conn.commit()
    ck = cap_job["input"]["related_knowledge"]
    assert ck["subject"]["code"] == "pumping"
    assert "centrifugal-pump" in {i["from"] for i in ck["inherited"]}
    assert all(i["path"].startswith("pumping -realised-by-> ") for i in ck["inherited"])


def test_research_jobs_queued_with_a_need_layer_lose_it_when_claimed(client):
    import main
    from psycopg.rows import dict_row

    pump_knowledge(client)
    sid = graph_id("implementations", "mag-pump-design")
    r = client.post("/questions", json={"question": "How is the skid primed?",
                                        "subject_implementation": "mag-pump-design"})
    [(jid,)] = sql("INSERT INTO jobs (job_type, status, question_id, input) VALUES "
                   "('literature-collection', 'queued', %s, %s) RETURNING id", r.json()["id"],
                   json.dumps({"question": "How is the skid primed?", "maslow_level": 1,
                               "instructions": "Collect."}))
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        [row] = cur.execute("SELECT * FROM jobs WHERE id = %s", (jid,)).fetchall()
        job = main._refresh_on_claim(cur, row)
        conn.commit()
    assert "maslow_level" not in job["input"]
    known = job["input"]["known"]
    assert known["subject"]["code"] == "mag-pump-design" and sid
    # Parent knowledge in full; a part's hazard but not its findings.
    inherited = {i["from"]: i for i in known["inherited"]}
    assert inherited["centrifugal-pump"]["findings"]
    assert inherited["electric-motor"]["findings"] == []
    assert [a["attribute"] for a in inherited["electric-motor"]["assessments"]] == ["hazard.electric_shock"]


def test_what_counts_as_a_figure_or_a_standing():
    from knowledge import quantitative, standing
    for text in ("Efficiency 65 %", "Costs $40", "GM<126 CFU/100 mL", "pH 6.8-7.0",
                 "Stock 20 kg/m3", "Lasts 10 years", "Nitrate 12 mg/L", {"min": "3 m"}):
        assert quantitative(text), text
    for text in ("Cavitation erodes the impeller", "TP 589 section 5.3.3", "Published in 2014",
                 "Two beds in parallel"):
        assert not quantitative(text), text
    assert all(standing(a) for a in ("evidence_maturity", "safety.certification",
                                     "validation.built", "bootstrap", "licence"))
    assert not any(standing(a) for a in ("hazard.rotating_shaft", "performance.affinity",
                                         "failure_modes", "description.mechanism"))


# ---------------------------------------------------------------------------
# Capability ranking (maintainer 2026-12-20)
# ---------------------------------------------------------------------------


def ranked(client):
    return [(r["capability"], r["job_type"]) for r in discover(client)["ranked"]]


def test_capability_ranking_queues_the_next_stage(client, monkeypatch):
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    for n in range(5):  # enough on the lathe: its capability is asked about instead
        finding_on("gingery-lathe", f"Lathe finding {n}")
    # Both are gaps a need requires, equally basic: in code order. A review of
    # each candidate technology, then questions where findings are few; two
    # items per capability a pass.
    assert ranked(client) == [
        ("precision-turning", "graph-review"), ("precision-turning", "literature-collection"),
        ("pumping", "graph-review"), ("pumping", "literature-collection")]
    rows = sql("SELECT q.question, q.status, q.subject_capability_id, i.code, j.input "
               "FROM questions q LEFT JOIN implementations i ON i.id = q.subject_implementation_id "
               "JOIN jobs j ON j.unit_key = 'literature-collection:question:' || q.id ORDER BY q.id")
    (turning, _, cap2, code2, _), (afridev, status, cap, code, payload) = rows
    assert afridev.startswith("Afridev hand pump: measured performance") and status == "open"
    assert (cap, code) == (None, "hand-pump-afridev")
    assert turning.startswith("Precision turning: the technologies and designs")
    assert (cap2, code2) == (graph_id("capabilities", "precision-turning"), None)
    assert payload["workstream"] == "exploratory" and payload["ranked_capability"] == "pumping"
    assert payload["subject"]["code"] == "hand-pump-afridev" and "maintainer_focus" not in payload
    # The next pass asks about the capability; then nothing is left to queue.
    assert ranked(client) == [("pumping", "literature-collection")]
    assert ranked(client) == []


def test_capability_ranking_takes_a_capability_linked_to_a_need(client, monkeypatch):
    """The maps are deferred (maintainer 2026-12-22): an approved capability on
    no map is worked on when it is linked to a human need; a link to a
    technical domain alone does not bring it in, nor does a link before the
    capability is approved."""
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    post_graph(client, {**MAINTAINER, "capabilities": [
        {"code": "fuel-making", "name": "Produce and prepare fuels"},
        {"code": "fluid-handling", "name": "Contain and convey fluids"},
        {"code": "feed-making", "name": "Produce and prepare animal feed"}],
        "links": [{"capability": "fuel-making", "category": "Energy"},
                  {"capability": "fuel-making", "category": "Shelter, comfort and rest",
                   "relevance": "supporting"},
                  {"capability": "fluid-handling", "category": "Energy"},
                  {"capability": "feed-making", "category": "Food and nutrition"}],
        "implementations": [
            {"code": "firewood", "kind": "technology", "capability": "fuel-making", "name": "Seasoned firewood"},
            {"code": "pipework", "kind": "technology", "capability": "fluid-handling", "name": "Pipework"},
            {"code": "feed-mixing", "kind": "technology", "capability": "feed-making", "name": "Feed mixing"}]})
    for code in ("fuel-making", "fluid-handling"):  # feed-making stays a candidate
        assert approve(client, "capabilities", graph_id("capabilities", code)).status_code == 200
    got = ranked(client)
    assert ("fuel-making", "graph-review") in got and ("fuel-making", "literature-collection") in got
    assert not {c for c, _ in got} & {"fluid-handling", "feed-making"}
    [(subject,)] = sql("SELECT j.input->'subject'->>'code' FROM jobs j WHERE j.job_type = "
                       "'literature-collection' AND j.input->>'ranked_capability' = 'fuel-making'")
    assert subject == "firewood"
    # Its question is one the literature stage researches; the candidate's would not be.
    import main
    [(n,)] = sql(f"SELECT count(*) FROM questions q LEFT JOIN projects p ON p.id = q.project_id "
                 f"WHERE {main._FOR_LITERATURE} AND q.subject_implementation_id = %s",
                 graph_id("implementations", "firewood"))
    assert n == 1
    sql("INSERT INTO questions (question, status, subject_implementation_id) VALUES ('How is feed mixed?', 'open', %s)",
        graph_id("implementations", "feed-mixing"))
    [(n,)] = sql(f"SELECT count(*) FROM questions q LEFT JOIN projects p ON p.id = q.project_id "
                 f"WHERE {main._FOR_LITERATURE} AND q.subject_implementation_id = %s",
                 graph_id("implementations", "feed-mixing"))
    assert n == 0


def test_capability_ranking_packs_ask_about_their_own_technology(client, monkeypatch):
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "packs=1")
    seed_gap()
    post_graph(client, {**MAINTAINER, "implementations": [
        tech("manual-turning", "Manual turning on a lathe", capability="precision-turning"),
        {"code": "ac-bp-gl", "kind": "design", "capability": "precision-turning",
         "technology": "gingery-lathe", "name": "AC lathe pack", "pathway": "bootstrap"}]})
    assert ranked(client) == [("precision-turning", "literature-collection"),
                              ("precision-turning", "graph-review")]
    # An open question is work in hand: the next pass asks about the technology the
    # pack realises. The packs workstream asks no general question on the capability
    # (engineering directive 2026-12-22: literature for engineering requirements only).
    assert ranked(client) == [("precision-turning", "literature-collection")]
    assert ranked(client) == []
    questions = [q for (q,) in sql("SELECT question FROM questions ORDER BY id")]
    assert questions[0].startswith("Build pack AC lathe pack (Gingery-style cast lathe): ")
    assert questions[1].startswith("Gingery-style cast lathe: measured performance")
    assert len(questions) == 2  # nothing on the capability, nor on the technology no pack realises
    reviewed = sql("SELECT unit_key FROM jobs WHERE job_type = 'graph-review'")
    assert reviewed == [(f"graph-review:implementation:{graph_id('implementations', 'gingery-lathe')}:"
                         + str(sql("SELECT revision FROM implementations WHERE code = 'gingery-lathe'")[0][0]),)]


def test_capability_ranking_waits_while_work_is_in_hand(client, monkeypatch):
    import main
    from psycopg.rows import dict_row
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    discover(client)  # the other stages queue their work; ranking is off
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        have = main._rank_queue(cur)
    monkeypatch.setenv("RANK_LOW", str(have))
    monkeypatch.setenv("RANK_TARGET", str(have + 10))
    assert ranked(client) == []
    monkeypatch.setenv("RANK_LOW", str(have + 1))
    monkeypatch.setenv("RANK_TARGET", str(have + 1))
    assert ranked(client) == [("precision-turning", "graph-review")]  # up to the target, no further


def test_starved_jobs_do_not_hold_the_ranking_step_off(client, monkeypatch):
    """A job queued past RANK_STALE_HOURS is not reaching a worker: it is not work in
    hand (maintainer 2026-12-27; 21 assessments starved for a week and kept ranking
    off). All queued work, starved included, stays below twice the target, and the
    starved jobs are listed."""
    import main
    from psycopg.rows import dict_row
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    discover(client)
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        have = main._rank_queue(cur)
    old = "INSERT INTO jobs (job_type, status, worker, input, created_at) VALUES " \
          "('candidate-assessment', 'queued', 'unassigned', '{}'::jsonb, NOW() - interval '3 days')"
    sql(old)
    monkeypatch.setenv("RANK_LOW", str(have + 1))
    monkeypatch.setenv("RANK_TARGET", str(have + 1))
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        assert main._rank_queue(cur) == have and main._rank_queue(cur, every=True) == have + 1
    out = discover(client)
    assert [(r["capability"], r["job_type"]) for r in out["ranked"]] == [
        ("precision-turning", "graph-review")]
    [starved] = out["starved"]
    assert (starved["job_type"], starved["worker"], starved["jobs"]) == (
        "candidate-assessment", "unassigned", 1)
    # Work in hand is below the threshold, but starved work fills twice the target.
    monkeypatch.setenv("RANK_LOW", str(have + 10))
    monkeypatch.setenv("RANK_TARGET", str(have + 10))
    for _ in range(have + 20):
        sql(old)
    assert ranked(client) == []


def test_woodshop_discovery_scans_a_capability_short_of_designs(client, monkeypatch):
    """Design discovery resumes in the woodshop and aquaponics workstreams (maintainer
    2026-12-27): a capability there with fewer designs than technologies is scanned
    with its technologies, and the assessment of a design found keeps the scan's
    focus, so it is claimed beside other focused work. The exploratory workstream
    still scans only a capability with no technology."""
    import research
    monkeypatch.setitem(research.WORKSTREAM_PREFIXES, "woodshop", ("precision-turning",))
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "woodshop=1")
    seed_gap()
    assert ranked(client)[0] == ("precision-turning", "candidate-discovery")
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-discovery' "
                       "AND input->>'workstream' = 'woodshop'")
    assert [t["code"] for t in payload["technologies"]] == ["gingery-lathe"]
    assert payload["maintainer_focus"]["focus"] == "capability ranking: woodshop"
    found = candidates("Shop Lathe Plans")
    found["candidates"][0]["technology"] = "gingery-lathe"
    job, r = run_job(client, "candidate-discovery", found)
    assert r.status_code == 200, r.text
    assert job["input"]["workstream"] == "woodshop"  # focused: claimed before the gap scan
    [assessment] = discover(client)["assessment"]
    [(a,)] = sql("SELECT input FROM jobs WHERE id = %s", assessment["id"])
    assert a["workstream"] == "woodshop" and a["ranked_capability"] == "precision-turning"
    assert a["maintainer_focus"]["focus"] == "capability ranking: woodshop"


def test_capability_ranking_focuses_paused_work(client, monkeypatch):
    monkeypatch.delenv("PAUSED_JOB_TYPES")
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "rationalisation=1")
    seed_gap()
    queued = discover(client)["ranked"]
    assert [(r["capability"], r["job_type"]) for r in queued] == [
        ("precision-turning", "graph-review"), ("pumping", "graph-review")]
    [(payload,)] = sql("SELECT input FROM jobs WHERE id = %s", queued[0]["id"])
    assert payload["maintainer_focus"]["focus"] == "capability ranking: rationalisation"
    assert claim(client, APOLLO, ["graph-review"]).json()["job"]["id"] == queued[0]["id"]


def test_capability_ranking_shares_work_by_the_allocation():
    import main
    shares = {"a": 0.5, "b": 0.3, "c": 0.2}
    assert main._rank_pick(shares, {}, set(shares)) == "a"
    assert main._rank_pick(shares, {"a": 1}, set(shares)) == "b"
    assert main._rank_pick(shares, {"a": 1, "b": 1}, set(shares)) == "c"
    assert main._rank_pick(shares, {}, {"b", "c"}) == "b"


def test_the_allocation_is_balanced_on_job_hours(client):
    """A workstream's share of the window is its job hours, not its number of jobs
    (engineering directive 2026-12-22, item 1)."""
    import main
    import research
    tag = lambda s: json.dumps({"workstream": s})
    sql("INSERT INTO jobs (job_type, status, input, started_at, completed_at) VALUES "
        "('literature-collection', 'completed', %s::jsonb, NOW() - interval '9 hours', NOW() - interval '3 hours')",
        tag("packs"))
    for _ in range(2):
        sql("INSERT INTO jobs (job_type, status, input, started_at, completed_at) VALUES "
            "('graph-review', 'completed', %s::jsonb, NOW() - interval '2 hours', NOW() - interval '1 hour')",
            tag("rationalisation"))
    # A review queued by hand, with no workstream on it, counts as a review all the same.
    sql("INSERT INTO jobs (job_type, status, input) VALUES ('graph-review', 'queued', '{}'::jsonb)")
    # A topic workstream counts its tagged jobs only when the allocation names it.
    sql("INSERT INTO jobs (job_type, status, input) VALUES ('literature-collection', 'queued', %s::jsonb)",
        tag("woodshop"))
    with main.db() as conn, conn.cursor() as cur:
        done = main._rank_done(cur, {"packs", "rationalisation"})
        named = main._rank_done(cur, {"packs", "rationalisation", "woodshop"})
    assert round(done["packs"], 1) == 6.0 + research.RANK_NOMINAL_HOURS
    assert round(done["rationalisation"], 1) == 2 + research.RANK_NOMINAL_HOURS
    assert round(named["packs"], 1) == 6.0 and named["woodshop"] == research.RANK_NOMINAL_HOURS
    # One long job outweighs three short ones: reviews are the stream below its share.
    assert main._rank_pick({"packs": 0.5, "rationalisation": 0.5}, done, {"packs", "rationalisation"}) == "rationalisation"


def test_rank_shares_follow_the_allocation(monkeypatch):
    import research
    shares = research.rank_shares()
    # Instruction 2026-12-26, section 12.2: targeted research 15, discovery and maintenance 5;
    # design discovery at a modest share, the woodshop then aquaponics (maintainer 2026-12-27).
    assert shares == {"packs": 0.6, "rationalisation": 0.2, "woodshop": 0.12, "aquaponics": 0.08}
    monkeypatch.setenv("RANK_SHARES", "packs=1,woodshop=3,unknown=5")
    assert research.rank_shares() == {"packs": 0.25, "woodshop": 0.75}


def test_ready_for_engineering_lists_proven_technologies_without_a_pack(client):
    seed_gap()
    post_graph(client, {
        **MAINTAINER,
        "assessments": [{"subject_type": "implementation", "subject": "gingery-lathe",
                         "attribute": "evidence_maturity", "value": "E3",
                         "state": "SUPPORTED", "source": "gingery-shop-from-scrap",
                         "locator": "Book 2"}],
        "implementations": [{"code": "gingery-plans", "kind": "design",
                             "capability": "precision-turning", "technology": "gingery-lathe",
                             "name": "Gingery lathe plans", "pathway": "bootstrap"}]})
    for code in ("gingery-lathe", "gingery-plans"):
        r = approve(client, "implementations", graph_id("implementations", code))
        assert r.status_code == 200, r.text
    assert discover(client)["ready_for_engineering"] == [
        {"technology": "gingery-lathe", "capability": "precision-turning",
         "supported_maturity": "E3"}]
    post_graph(client, {**MAINTAINER, "implementations": [{
        "code": "ac-bp-gl", "kind": "design", "capability": "precision-turning",
        "technology": "gingery-lathe", "name": "AC lathe pack", "pathway": "bootstrap"}]})
    assert discover(client)["ready_for_engineering"] == []


# ---------------------------------------------------------------------------
# Returned technology reviews and discovered technologies (maintainer 2026-12-20)
# ---------------------------------------------------------------------------


def returned_review(code, recommendation, hazards=(), maturity=(None, None)):
    """A graph-review of a technology's current revision, as it returns from
    its job."""
    [(iid, revision)] = sql("SELECT id, revision FROM implementations WHERE code = %s", code)
    [(job,)] = sql("INSERT INTO jobs (job_type, status, unit_key, input) VALUES ('graph-review', "
                   "'completed', 'test-review:' || gen_random_uuid(), '{}'::jsonb) RETURNING id")
    sql("INSERT INTO graph_reviews (subject_type, subject_id, revision, job_id, reviewer, "
        "recommendation, summary, missing_hazards, supported_maturity_min, "
        "supported_maturity_max) "
        "VALUES ('implementation', %s, %s, %s, 'test reviewer', %s, 's', %s::jsonb, %s, %s)",
        iid, revision, job, recommendation, json.dumps(list(hazards)), *maturity)


def test_review_hazards_are_kept_as_statements_for_the_record(client):
    import graph

    assert graph.review_hazard("freeze damage to the rising main (WHO 2019)") == (
        "Freeze damage to the rising main (WHO 2019)")
    assert graph.review_hazard("Seal wear in gritty water - https://example.org/a") == (
        "Seal wear in gritty water.")
    assert graph.review_hazard("Corrosion of the cylinder (not listed in the record)") == (
        "Corrosion of the cylinder.")
    assert graph.review_hazard("Lead leaching from brass fittings — absent from failure_modes") == (
        "Lead leaching from brass fittings.")
    assert graph.review_hazard("Cylinder corrosion in acidic water. Seal wear in grit…") == (
        "Cylinder corrosion in acidic water.")
    assert graph.review_hazard(
        "Light exposure greens potatoes (Canada 1940) - light-greening is not in the record's "
        "failure modes.") == "Light exposure greens potatoes (Canada 1940)."
    assert graph.review_hazard("Red-short iron from sulphurous coal (Wikipedia Blacksmithing, "
                               "https://en.wikipedia.org/wiki/Blacksmithing)") == (
        "Red-short iron from sulphurous coal (Wikipedia Blacksmithing)")
    assert graph.review_hazard("Fuel spills on hot exhaust start fires; this is not mentioned "
                               "in the record.") == "Fuel spills on hot exhaust start fires."
    assert graph.review_hazard("Fuel gelling and cold exposure in arctic use but not addressed "
                               "in the record.") == "Fuel gelling and cold exposure in arctic use."
    assert graph.review_hazard("The record omits freeze damage entirely") is None
    assert graph.review_hazard("Too short") is None
    assert graph.review_hazard(None) is None


def test_returned_technology_reviews_are_applied_under_the_review_rule(client, monkeypatch):
    import main

    monkeypatch.setenv("APPLY_REVIEWS", "1")
    monkeypatch.setenv("RULE_APPROVES", "1")  # the approving rule; held approvals have their own test
    seed_gap()
    post_graph(client, {**MAINTAINER, "implementations": [{
        "code": "green-sand-casting", "kind": "technology", "capability": "metal-casting",
        "name": "Green sand casting", "pathway": "fabricate"}]})
    returned_review("hand-pump-afridev", "revise", [
        "leather cup seals wear within a year in gritty water (Practical Action brief)",
        "Freeze damage not listed in the record"], (3, 4))
    returned_review("gingery-lathe", "reject")
    returned_review("green-sand-casting", "approve", maturity=(2, 2))  # its capability is a candidate
    applied = discover(client)["technology_reviews"]
    assert applied["approved"] == ["hand-pump-afridev"] and applied["corrected"] == []
    assert applied["held"] == ["gingery-lathe"] and applied["hazards_dropped"] == 1
    [row] = sql("SELECT status, claimed_maturity_min, claimed_maturity_max, failure_modes, "
                "independent_check, decided_by FROM implementations WHERE code = 'hand-pump-afridev'")
    assert row[:4] == ("approved", 3, 4, [
        "Leather cup seals wear within a year in gritty water (Practical Action brief)"])
    assert row[4].startswith("graph-review ") and "recommended revise" in row[4]
    assert row[5] == main.REVIEW_RULE_BY
    assert sql("SELECT status FROM implementations WHERE code IN "
               "('gingery-lathe', 'green-sand-casting') ORDER BY code") == [
        ("candidate",), ("candidate",)]
    [(payload, counts)] = sql("SELECT payload, counts FROM graph_updates WHERE id = %s",
                              applied["update"])
    assert counts == {"approved": 1, "ready": 0, "corrected": 0}
    [record] = payload["applied_reviews"]
    assert record["before"]["claimed_maturity_min"] == 4 and record["action"] == "approved"
    # Applied once; the held record waits for the maintainer.
    again = discover(client)["technology_reviews"]
    assert again["approved"] == [] and again["held"] == ["gingery-lathe"]
    monkeypatch.setenv("APPLY_REVIEWS", "0")
    assert discover(client)["technology_reviews"] == {}


def test_a_revise_that_finds_a_claim_wrong_is_not_approved_by_the_rule(client, monkeypatch):
    """Follow-up audit 2026-12-22: the rule corrects the maturity and the
    hazards. A revise that contradicts anything else is left for whoever
    corrects the record; nothing is changed and nothing approved."""
    import main

    monkeypatch.setenv("APPLY_REVIEWS", "1")
    monkeypatch.setenv("RULE_APPROVES", "1")
    seed_gap()
    before = sql("SELECT status, claimed_maturity_min, claimed_maturity_max, failure_modes, revision "
                 "FROM implementations WHERE code = 'hand-pump-afridev'")
    returned_review("hand-pump-afridev", "revise", [
        "leather cup seals wear within a year in gritty water (Practical Action brief)"], (3, 4))
    [(review,)] = sql("SELECT max(id) FROM graph_reviews")
    wrong = [{"attribute": "evidence_maturity", "claim": "E4", "verdict": "contradicted"},
             {"attribute": "failure_modes", "claim": "none listed", "verdict": "contradicted"},
             {"attribute": "description.lift", "claim": "lifts 80 m", "verdict": "contradicted"},
             {"attribute": "bootstrap_level", "claim": "B1", "verdict": "unsupported"}]
    sql("UPDATE graph_reviews SET findings = %s::jsonb WHERE id = %s", json.dumps(wrong), review)
    assert main._uncorrected(wrong) == ["description.lift"]
    monkeypatch.delenv("RULE_APPROVES")  # held approvals also correct what it finds unsupported
    assert main._uncorrected(wrong) == ["description.lift", "bootstrap_level"]
    monkeypatch.setenv("RULE_APPROVES", "1")
    applied = discover(client)["technology_reviews"]
    assert applied["approved"] == [] and applied["corrected"] == [] and "update" not in applied
    assert applied["held"] == [f"hand-pump-afridev: review {review} finds wrong, and the rule does "
                               f"not correct: description.lift"]
    assert sql("SELECT status, claimed_maturity_min, claimed_maturity_max, failure_modes, revision "
               "FROM implementations WHERE code = 'hand-pump-afridev'") == before
    # What the rule does correct (maturity, hazards) is no bar to approval.
    sql("UPDATE graph_reviews SET findings = %s::jsonb WHERE id = %s", json.dumps(wrong[:2] + wrong[3:]),
        review)
    assert discover(client)["technology_reviews"]["approved"] == ["hand-pump-afridev"]


def rank_reviews_of(client, capability):
    """The graph-reviews one ranking pass queues for a capability, as job rows."""
    ids = [r["id"] for r in discover(client)["ranked"]
           if r["capability"] == capability and r["job_type"] == "graph-review"]
    return [dict(zip(("id", "unit_key", "input"), row)) for row in
            sql("SELECT id, unit_key, input FROM jobs WHERE id = ANY(%s) ORDER BY id", ids)]


def held_review(code, *findings):
    returned_review(code, "revise")
    [(review,)] = sql("SELECT max(id) FROM graph_reviews")
    sql("UPDATE graph_reviews SET findings = %s::jsonb WHERE id = %s", json.dumps(list(findings)),
        review)
    return review


LIFT_WRONG = {"attribute": "description.lift", "claim": "lifts 80 m", "verdict": "contradicted"}


def test_a_technology_changed_since_its_review_is_reviewed_again(client, monkeypatch):
    """Instruction of 2026-12-26: a candidate technology changed after a review
    is reviewed again, on what that review asked, not researched afresh."""
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    review = held_review("hand-pump-afridev", LIFT_WRONG,
                         {"attribute": "hazard", "claim": "Seals wear", "verdict": "confirmed"})
    sql("UPDATE implementations SET revision = nextval('graph_revision') "
        "WHERE code = 'hand-pump-afridev'")
    [job] = rank_reviews_of(client, "pumping")
    [(revision,)] = sql("SELECT revision FROM implementations WHERE code = 'hand-pump-afridev'")
    assert job["unit_key"] == f"graph-review:implementation:{graph_id('implementations', 'hand-pump-afridev')}:{revision}"
    payload = job["input"]
    assert "correct" not in payload and payload["revision"] == revision
    assert payload["previous_review"]["id"] == review
    assert [f["claim"] for f in payload["previous_review"]["findings"]] == ["lifts 80 m"]
    assert payload["instructions"].startswith(f"Review {review} (revise, revision ")
    assert "Do not research again what it confirmed" in payload["instructions"]
    assert rank_reviews_of(client, "pumping") == []  # once a revision


def test_a_held_technology_is_corrected_and_the_correction_reviewed_again(client, monkeypatch):
    """Instruction of 2026-12-26: a review that finds wrong what the review rule
    does not correct gets a correcting review; its changes make a new revision,
    which another run reviews. The correcting review approves nothing."""
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    monkeypatch.setenv("APPLY_REVIEWS", "1")
    seed_gap()
    review = held_review("hand-pump-afridev", LIFT_WRONG)
    [job] = rank_reviews_of(client, "pumping")
    assert job["unit_key"].endswith(f":correct-{review}") and job["input"]["correct"] is True
    assert "Correct this record" in job["input"]["instructions"]
    assert '"correction": {"description"' in job["input"]["output_format"]
    assert job["input"]["previous_review"]["id"] == review
    sql("DELETE FROM jobs WHERE status = 'queued' AND id <> %s", job["id"])
    [(rev_before, failure_modes)] = sql("SELECT revision, failure_modes FROM implementations "
                                        "WHERE code = 'hand-pump-afridev'")
    out = review_out("approve", {"attribute": "description.lift", "claim": "Lifts water from up "
                                 "to 45 m", "verdict": "confirmed", "locator": "p. 2",
                                 "source_url": "https://www.rural-water-supply.net/en/afridev"})
    out["review"]["correction"] = {
        "description": "Afridev hand pump: a community lever pump lifting water from up to 45 m.",
        "comparison": {"capital": "about 1,000 EUR installed", "not-a-key": "x"},
        "note": "Lift corrected from 80 m to 45 m (RWSN specification)."}
    claimed, r = run_job(client, "graph-review", out)
    assert claimed["id"] == job["id"] and r.status_code == 200, r.text
    [row] = sql("SELECT status, revision, description, comparison, failure_modes, update_id "
                "FROM implementations WHERE code = 'hand-pump-afridev'")
    assert row[0] == "candidate" and row[1] > rev_before
    assert row[2].endswith("up to 45 m.") and row[3] == {"capital": "about 1,000 EUR installed"}
    assert row[4] == failure_modes  # not given, not changed
    [(origin, payload)] = sql("SELECT origin, payload FROM graph_updates WHERE id = %s", row[5])
    assert origin == "applied-commons" and payload["fields"] == ["comparison", "description"]
    assert payload["before"]["description"] == "" and payload["note"].startswith("Lift corrected")
    # The source it relied on is attached; its own "approve" decides nothing.
    assert sql("SELECT state FROM graph_assessments WHERE attribute = 'description.lift'") == [
        ("SUPPORTED",)]
    after = discover(client)
    assert after["technology_reviews"].get("approved", []) == []
    ids = [r["id"] for r in after["ranked"]
           if r["capability"] == "pumping" and r["job_type"] == "graph-review"]
    [(key, again)] = sql("SELECT unit_key, input FROM jobs WHERE id = ANY(%s)", ids)
    assert key.endswith(f":{row[1]}") and "correct" not in again
    assert again["previous_review"]["recommendation"] == "approve"


def test_corrections_stop_at_the_limit_and_skip_a_changed_record(client, monkeypatch):
    import main

    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    iid = graph_id("implementations", "hand-pump-afridev")
    held_review("hand-pump-afridev", LIFT_WRONG)
    [job] = rank_reviews_of(client, "pumping")
    # The record changes before the correction returns: nothing is applied.
    sql("UPDATE implementations SET revision = nextval('graph_revision') WHERE id = %s", iid)
    sql("DELETE FROM jobs WHERE status = 'queued' AND id <> %s", job["id"])
    out = review_out("revise")
    out["review"]["correction"] = {"description": "A corrected description of the pump."}
    _, r = run_job(client, "graph-review", out)
    assert r.status_code == 200, r.text
    assert sql("SELECT description FROM implementations WHERE id = %s", iid) == [("",)]
    # Three completed corrections: the fourth is the maintainer's.
    held_review("hand-pump-afridev", LIFT_WRONG)
    for n in range(main.CORRECTION_LIMIT - 1):
        sql("INSERT INTO jobs (job_type, status, unit_key, input) VALUES ('graph-review', "
            "'completed', %s, '{}'::jsonb)", f"graph-review:implementation:{iid}:{n}:correct")
    assert rank_reviews_of(client, "pumping") == []


def test_a_safety_critical_capability_is_corrected_and_reviewed_again(client, monkeypatch):
    """Maintainer 2026-12-29: a safety-critical capability whose review
    recommends revise gets a correcting review; the corrected revision is
    reviewed by another run, and approval stays the maintainer's."""
    import main

    seed_gap()
    monkeypatch.setenv("PAUSED_JOB_TYPES", "graph-review")  # as in production: focused ones run
    cid, other = graph_id("capabilities", "pumping"), graph_id("capabilities", "precision-turning")
    sql("UPDATE capabilities SET status = 'candidate', safety_critical = TRUE, "
        "failure_modes = '[\"Seals wear.\"]' WHERE id = %s", cid)
    sql("DELETE FROM capability_dependencies WHERE capability_id = %s", cid)
    sql("INSERT INTO capability_dependencies (capability_id, requires_id) VALUES (%s, %s)", cid, other)
    [(claim,)] = sql("INSERT INTO graph_assessments (subject_type, subject_id, attribute, value, state, "
                     "assessor, revision) VALUES ('capability', %s, 'hazard', '\"Old route\"', "
                     "'INFERRED', 't', 1) RETURNING id", cid)

    def reviewed(recommendation):
        [(revision,)] = sql("SELECT revision FROM capabilities WHERE id = %s", cid)
        [(job,)] = sql("INSERT INTO jobs (job_type, status, unit_key, input) VALUES ('graph-review', "
                       "'completed', 'test-review:' || gen_random_uuid(), '{}'::jsonb) RETURNING id")
        [(review,)] = sql(
            "INSERT INTO graph_reviews (subject_type, subject_id, revision, job_id, reviewer, "
            "recommendation, summary, findings, missing_hazards) VALUES ('capability', %s, %s, %s, "
            "'t', %s, 's', %s::jsonb, '[\"Backfeed.\"]') RETURNING id", cid, revision, job,
            recommendation, json.dumps([{"attribute": "requires", "claim": "needs turning",
                                         "verdict": "contradicted"}]))
        return review, revision

    def queued():
        ids = [j["id"] for j in discover(client)["graph_reviews"]]
        return sql("SELECT id, unit_key, input, priority FROM jobs WHERE id = ANY(%s) AND "
                   "input->>'subject_type' = 'capability' AND input->>'subject_id' = %s", ids, str(cid))

    reviewed("approve")
    assert queued() == []  # an approve waits for the maintainer
    review, revision = reviewed("revise")
    [(job, key, payload, priority)] = queued()
    assert key == f"graph-review:capability:{cid}:{revision}:correct-{review}"
    assert payload["correct"] is True and payload["previous_review"]["missing_hazards"] == ["Backfeed."]
    assert "drop_requires" in payload["instructions"] and '"drop_requires"' in payload["output_format"]
    assert "comparison" not in payload["output_format"] and "technology" not in payload["instructions"].split("Independently")[0]
    assert float(priority) == 0.88
    assert queued() == []  # one for each review
    sql("DELETE FROM jobs WHERE status = 'queued' AND id <> %s", job)
    out = review_out("approve")
    out["review"]["correction"] = {
        "failure_modes": ["Seals wear.", "Backfeed into the grid."], "comparison": {"capital": "x"},
        "withdraw": [claim], "drop_requires": ["precision-turning", "not-required"], "note": "Edge removed."}
    claimed, r = run_job(client, "graph-review", out)
    assert claimed["id"] == job and r.status_code == 200, r.text
    [(status, critical, modes, now, update)] = sql(
        "SELECT status, safety_critical, failure_modes, revision, update_id FROM capabilities WHERE id = %s", cid)
    assert (status, critical) == ("candidate", True) and now > revision
    assert modes == ["Seals wear.", "Backfeed into the grid."]
    assert sql("SELECT status FROM capability_dependencies WHERE capability_id = %s", cid) == [("rejected",)]
    assert sql("SELECT 1 FROM graph_assessments WHERE id = %s", claim) == []
    [(kept,)] = sql("SELECT payload FROM graph_updates WHERE id = %s", update)
    assert kept["before"]["failure_modes"] == ["Seals wear."] and kept["fields"] == ["failure_modes"]
    assert [d["requires"] for d in kept["dropped_requires"]] == ["precision-turning"]
    [(_, key, again, priority)] = queued()  # another run checks it; nothing is approved
    assert again["record"]["requires"] == []  # a dropped requirement is not shown
    sql("UPDATE capability_dependencies SET status = 'active' WHERE capability_id = %s", cid)
    sql("DELETE FROM jobs WHERE status = 'queued' AND unit_key <> %s", key)
    claimed, r = run_job(client, "graph-review", review_out("approve"))  # as it is when claimed
    assert [d["requires"] for d in claimed["input"]["record"]["requires"]] == ["precision-turning"]
    assert key == f"graph-review:capability:{cid}:{now}" and "correct" not in again
    assert again["previous_review"]["id"] > review and float(priority) == 0.88
    # After three corrections it waits for the maintainer.
    sql("DELETE FROM jobs WHERE status = 'queued'")
    reviewed("revise")
    for n in range(main.CORRECTION_LIMIT - 1):
        sql("INSERT INTO jobs (job_type, status, unit_key, input) VALUES ('graph-review', "
            "'completed', %s, '{}'::jsonb)", f"graph-review:capability:{cid}:{n}:correct")
    assert queued() == []


def test_a_capability_review_does_not_list_its_rejected_records(client):
    import graph
    from psycopg.rows import dict_row

    seed_gap()
    post_graph(client, {**MAINTAINER, "implementations": [{
        "code": "pump-model-library", "kind": "technology", "capability": "pumping",
        "name": "Pump model library", "pathway": "other"}]})
    r = client.post(f"/graph/implementations/{graph_id('implementations', 'pump-model-library')}"
                    "/decision", json={"decision": "rejected", "decided_by": "maintainer",
                                       "note": "a modelling tool, not a technology"})
    assert r.status_code == 200, r.text
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        [row] = cur.execute("SELECT * FROM capabilities WHERE code = 'pumping'").fetchall()
        record = graph.review_input(cur, "capability", row)["record"]
    assert [i["code"] for i in record["implementations"]] == ["hand-pump-afridev"]


def test_technology_research_follows_the_productive_systems():
    import research

    codes = ["water-acquisition", "mat-ceramics", "ws-forging", "food-seed-commons",
             "proc-aeration", "proc-fluid-handling", "soil-nutrient-acidity"]
    assert sorted(codes, key=research.rank_system) == [
        "proc-aeration", "food-seed-commons", "soil-nutrient-acidity", "ws-forging",
        "mat-ceramics", "water-acquisition", "proc-fluid-handling"]


def ranking_env(monkeypatch):
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    monkeypatch.setenv("APPLY_REVIEWS", "1")


def test_a_passing_review_leaves_the_technology_ready_for_the_maintainer(client, monkeypatch):
    """Approval review of 2026-12-26: technology approvals are held. A review
    that passes is applied (its sourced maturity and hazards) and the record
    waits for the maintainer, reviewed no further. RULE_APPROVES=1 restores
    the rule's approval."""
    ranking_env(monkeypatch)
    monkeypatch.delenv("RULE_APPROVES", raising=False)
    seed_gap()
    iid = graph_id("implementations", "hand-pump-afridev")
    returned_review("hand-pump-afridev", "approve", ("Seal wear in gritty water (RWSN 2010)",),
                    (4, 4))
    out = discover(client)
    assert out["technology_reviews"]["ready"] == ["hand-pump-afridev"]
    assert out["technology_reviews"]["approved"] == []
    [(status, failure_modes, lo)] = sql("SELECT status, failure_modes, claimed_maturity_min "
                                        "FROM implementations WHERE id = %s", iid)
    assert status == "candidate" and lo == 4
    assert "Seal wear in gritty water (RWSN 2010)" in failure_modes
    discover(client)
    assert sql("SELECT count(*) FROM jobs WHERE job_type = 'graph-review' "
               "AND unit_key LIKE %s", f"graph-review:implementation:{iid}:%") == [(0,)]
    monkeypatch.setenv("RULE_APPROVES", "1")
    returned_review("hand-pump-afridev", "approve")
    assert discover(client)["technology_reviews"]["approved"] == ["hand-pump-afridev"]


def test_an_external_review_asks_for_a_correction_and_is_never_applied(client, monkeypatch):
    """A review recorded for the maintainer without a job (the approval review
    of 2026-12-26) is not applied by the rule, even one that approves; its
    findings, unsupported ones too, are what the correction puts right."""
    ranking_env(monkeypatch)
    monkeypatch.setenv("RULE_APPROVES", "1")
    seed_gap()
    [(iid, revision)] = sql("SELECT id, revision FROM implementations "
                            "WHERE code = 'hand-pump-afridev'")
    finding = {"attribute": "description", "verdict": "unsupported",
               "claim": "Explain the lever and cylinder, and when to choose it over a rope pump."}
    [(review,)] = sql(
        "INSERT INTO graph_reviews (subject_type, subject_id, revision, reviewer, recommendation, "
        "summary, findings, missing_hazards, unchecked) VALUES ('implementation', %s, %s, "
        "'external approval review', 'revise', 'Develop the explanation.', %s::jsonb, "
        "'[]'::jsonb, '[]'::jsonb) RETURNING id", iid, revision, json.dumps([finding]))
    out = discover(client)
    assert out["technology_reviews"]["approved"] == []
    assert sql("SELECT status, revision FROM implementations WHERE id = %s", iid) == [
        ("candidate", revision)]
    ids = [r["id"] for r in out["ranked"]
           if r["capability"] == "pumping" and r["job_type"] == "graph-review"]
    [(key, payload)] = sql("SELECT unit_key, input FROM jobs WHERE id = ANY(%s)", ids)
    assert key == f"graph-review:implementation:{iid}:{revision}:correct-{review}"
    assert payload["correct"] is True and payload["previous_review"]["findings"] == [finding]


def test_a_correction_withdraws_the_records_own_statements_and_keeps_them(client, monkeypatch):
    """Approval review of 2026-12-26: public statements about the record rather
    than the technology are withdrawn by the correction; each is kept in its
    update. Another record's statement is never touched."""
    ranking_env(monkeypatch)
    seed_gap()
    iid = graph_id("implementations", "hand-pump-afridev")
    [(talk,)] = sql("INSERT INTO graph_assessments (subject_type, subject_id, attribute, value, "
                    "state, assessor, revision) VALUES ('implementation', %s, 'description.citation', "
                    "%s::jsonb, 'INFERRED', 'test', 1) RETURNING id",
                    iid, json.dumps("Description cites RWSN 2010."))
    [(elsewhere,)] = sql("INSERT INTO graph_assessments (subject_type, subject_id, attribute, "
                         "value, state, assessor, revision) VALUES ('capability', %s, "
                         "'description', %s::jsonb, 'INFERRED', 'test', 1) RETURNING id",
                         graph_id("capabilities", "pumping"), json.dumps("Moves water."))
    held_review("hand-pump-afridev", LIFT_WRONG)
    [job] = rank_reviews_of(client, "pumping")
    assert talk in [c["id"] for c in job["input"]["claims"]]
    assert '"withdraw": [0]' in job["input"]["output_format"]
    sql("DELETE FROM jobs WHERE status = 'queued' AND id <> %s", job["id"])
    out = review_out("revise")
    out["review"]["correction"] = {"withdraw": [talk, elsewhere, "x"],
                                   "note": "Removed a note about the record."}
    claimed, r = run_job(client, "graph-review", out)
    assert claimed["id"] == job["id"] and r.status_code == 200, r.text
    assert sql("SELECT id FROM graph_assessments WHERE id = ANY(%s)", [talk, elsewhere]) == [
        (elsewhere,)]
    [(update_id,)] = sql("SELECT update_id FROM implementations WHERE id = %s", iid)
    [(payload, counts)] = sql("SELECT payload, counts FROM graph_updates WHERE id = %s", update_id)
    assert [a["id"] for a in payload["withdrawn"]] == [talk] and payload["fields"] == []
    assert payload["withdrawn"][0]["value"] == "Description cites RWSN 2010."
    assert counts == {"corrected": 1, "withdrawn": 1}


def test_a_technology_review_asks_for_mechanism_choice_limitation_and_evidence(client):
    import graph
    from psycopg.rows import dict_row

    seed_gap()
    with psycopg.connect(DB_URL) as conn, conn.cursor(row_factory=dict_row) as cur:
        [row] = cur.execute("SELECT * FROM implementations "
                            "WHERE code = 'hand-pump-afridev'").fetchall()
        brief = graph.review_input(cur, "implementation", row)["instructions"]
    assert "how it works (the mechanism), when to choose it over the alternatives" in brief
    assert "build tests belong to designs" in brief


def test_the_risk_matrix_rates_a_record_from_the_maintainers_assessments(client):
    """Risk matrix (maintainer 2026-12-22): severity and likelihood are
    assessments; the record's rating is the maintainer's latest, and the
    class is their product. A worker's rating is kept and sets nothing."""
    import graph

    assert [graph.risk_class(s, l) for s, l in ((1, 3), (4, 1), (3, 2), (2, 4), (4, 2), (3, 3))] == [
        "low", "medium", "medium", "high", "high", "high"]
    assert graph.risk_level("S3", "S") == 3 and graph.risk_level(" l2 ", "L") == 2
    assert graph.risk_level("S5", "S") is None and graph.risk_level("high", "S") is None
    seed_gap()

    def rate(who, subject_type, subject, severity, likelihood, basis=""):
        return post_graph(client, {**who, "assessments": [
            {"subject_type": subject_type, "subject": subject, "attribute": "risk.severity",
             "value": severity, "basis": basis},
            {"subject_type": subject_type, "subject": subject, "attribute": "risk.likelihood",
             "value": likelihood, "basis": basis}]})

    r = rate(MAINTAINER, "capability", "pumping", "S4", "L1", "pathogens if the supply is unsafe")
    assert r["counts"]["assessments_created"] == 2 and r["skipped"] == []
    rate(MAINTAINER, "implementation", "hand-pump-afridev", 2, "L2")
    rate(AGENT, "implementation", "hand-pump-afridev", "S4", "L4")      # kept, sets nothing
    r = rate(MAINTAINER, "capability", "precision-turning", "severe", "L2")
    assert "unreadable value" in " | ".join(r["skipped"])                 # and one half is no rating
    g = client.get("/graph/export?candidates=true").json()
    risk = {c["code"]: c["risk"] for c in g["capabilities"]}
    assert risk["pumping"]["severity"] == 4 and risk["pumping"]["likelihood"] == 1
    assert risk["pumping"]["class"] == "medium" and risk["pumping"]["basis"] == (
        "pathogens if the supply is unsafe")
    assert risk["precision-turning"] is None
    pump = next(i for i in g["implementations"] if i["code"] == "hand-pump-afridev")
    assert (pump["risk"]["severity"], pump["risk"]["likelihood"], pump["risk"]["class"]) == (2, 2, "medium")
    assert set(g["scales"]["risk"]["severity"]) == {"S1", "S2", "S3", "S4"}
    # A later rating by the maintainer replaces the earlier one.
    rate(MAINTAINER, "capability", "pumping", "S4", "L3")
    g = client.get("/graph/export?candidates=true").json()
    assert next(c for c in g["capabilities"] if c["code"] == "pumping")["risk"]["class"] == "high"
    assert sql("SELECT count(*) FROM graph_assessments WHERE attribute LIKE 'risk.%%'")[0][0] == 8


def test_an_agent_never_clears_a_safety_flag(client):
    """Maintainer 2026-12-27: agents never lower a safety classification. An
    agent's correction that omits or clears the flag leaves it set, and says
    so; an agent may raise it; the maintainer may clear it."""
    seed_gap()
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pressure-vessel", "kind": "technology", "capability": "pumping",
         "name": "Pressure vessel", "safety_critical": True},
        {"code": "rope-pump", "kind": "technology", "capability": "pumping",
         "name": "Rope pump"}]})

    def flags():
        return dict(sql("SELECT code, safety_critical FROM implementations "
                        "WHERE code IN ('pressure-vessel', 'rope-pump')"))

    r = post_graph(client, {**AGENT, "implementations": [
        {"code": "pressure-vessel", "kind": "technology", "capability": "pumping",
         "name": "Pressure vessel", "description": "corrected"},
        {"code": "rope-pump", "kind": "technology", "capability": "pumping",
         "name": "Rope pump", "safety_critical": True}]})
    assert r["counts"]["implementations_updated"] == 2
    assert "pressure-vessel: stays safety-critical" in " | ".join(r["skipped"])
    assert flags() == {"pressure-vessel": True, "rope-pump": True}
    assert sql("SELECT description FROM implementations WHERE code = 'pressure-vessel'")[0][0] == "corrected"
    post_graph(client, {**AGENT, "implementations": [
        {"code": "rope-pump", "kind": "technology", "capability": "pumping",
         "name": "Rope pump", "safety_critical": False}]})
    assert flags()["rope-pump"] is True
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "rope-pump", "kind": "technology", "capability": "pumping",
         "name": "Rope pump", "safety_critical": False}]})
    assert flags()["rope-pump"] is False


def test_a_reviewer_is_told_what_the_record_is(client):
    """Follow-up audit 2026-12-22: an ordinary technology is not described to
    its reviewer as safety-critical, and a review reports what it changes or
    establishes, not every claim it confirmed."""
    import graph
    from psycopg.rows import dict_row

    seed_gap()
    post_graph(client, {**MAINTAINER, "implementations": [
        {"code": "pressure-vessel", "kind": "technology", "capability": "pumping",
         "name": "Pressure vessel", "safety_critical": True}]})
    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        cur = conn.cursor()
        brief = {}
        for code in ("hand-pump-afridev", "pressure-vessel"):
            cur.execute("SELECT * FROM implementations WHERE code = %s", (code,))
            row = cur.fetchone()
            brief[code] = (row["safety_critical"], graph.review_input(cur, "implementation", row)["instructions"])
        cur.execute("SELECT * FROM capabilities WHERE code = 'pumping'")
        capability = graph.review_input(cur, "capability", cur.fetchone())["instructions"]
    critical, text = brief["pressure-vessel"]
    assert critical and "It is safety-critical or medical: you are its independent check" in text
    critical, text = brief["hand-pump-afridev"]
    assert not critical and "It is not classified safety-critical or medical" in text
    assert "It is safety-critical or medical" not in text
    for text in (brief["hand-pump-afridev"][1], brief["pressure-vessel"][1], capability):
        assert "Give a finding only where it changes or establishes something" in text
        assert "one finding per claim" not in text and "one to three sentences" in text
    assert "Always give one evidence_maturity finding" in brief["hand-pump-afridev"][1]
    assert "evidence_maturity finding" not in capability


def test_a_gap_is_judged_without_a_map(client, monkeypatch):
    """The ranking step's gap is the capability's own: no approved technology
    with field evidence. A capability on no map is a gap like any other."""
    import main
    from psycopg.rows import dict_row

    seed_gap()
    post_graph(client, {**MAINTAINER, "capabilities": [
        {"code": "fuel-making", "name": "Produce and prepare fuels"},
        {"code": "feed-making", "name": "Produce and prepare animal feed"}],
        "links": [{"capability": "fuel-making", "category": "Shelter, comfort and rest"},
                  {"capability": "feed-making", "category": "Food and nutrition",
                   "relevance": "supporting"}]})
    for code in ("fuel-making", "feed-making"):
        assert approve(client, "capabilities", graph_id("capabilities", code)).status_code == 200
    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        cur = conn.cursor()
        ranked_caps = {c["code"]: c for c in main._rank_capabilities(cur)}
    # Required by a need and nothing proven for it: a gap, on a map or not. One
    # that only supports a need is worked, but is no gap.
    assert ranked_caps["fuel-making"]["gap"] and ranked_caps["pumping"]["gap"]
    assert not ranked_caps["feed-making"]["gap"]


def test_a_medical_technology_is_corrected_reviewed_again_then_held(client, monkeypatch):
    monkeypatch.setenv("APPLY_REVIEWS", "1")
    monkeypatch.setenv("RULE_APPROVES", "1")
    post_graph(client, WOUND_CARE)
    wound = graph_id("capabilities", "wound-care")
    r = approve(client, "capabilities", wound, independent_check="Red Cross first aid "
                "guidelines 2020, checked by the maintainer")
    assert r.status_code == 200, r.text
    dressing = graph_id("implementations", "pressure-dressing")
    [(revision,)] = sql("SELECT revision FROM implementations WHERE id = %s", dressing)
    returned_review("pressure-dressing", "revise", ["Infection if dressings are reused"], (4, 4))
    first = discover(client)
    assert first["technology_reviews"]["corrected"] == ["pressure-dressing"]
    assert first["graph_reviews"] == []
    [row] = sql("SELECT status, revision, failure_modes FROM implementations WHERE id = %s", dressing)
    assert row[0] == "candidate" and row[1] != revision
    assert row[2] == ["Infection if dressings are reused."]
    # Changed, so reviewed again; a second revise is the maintainer's.
    assert [j["unit_key"].split(":")[1] for j in discover(client)["graph_reviews"]] == [
        "implementation"]
    _, r = run_job(client, "graph-review", review_out("revise"))
    assert r.status_code == 200, r.text
    assert discover(client)["technology_reviews"]["held"] == ["pressure-dressing"]
    assert sql("SELECT status, failure_modes FROM implementations WHERE id = %s", dressing) == [
        ("candidate", ["Infection if dressings are reused."])]
    # A review that recommends approval is the independent check.
    returned_review("pressure-dressing", "approve", ["Infection if dressings are reused"], (4, 4))
    assert discover(client)["technology_reviews"]["approved"] == ["pressure-dressing"]
    [(status, check, modes)] = sql("SELECT status, independent_check, failure_modes FROM "
                                   "implementations WHERE id = %s", dressing)
    assert status == "approved" and "recommended approve" in check
    assert modes == ["Infection if dressings are reused."]


def test_sourced_maturity_within_the_reviews_range_is_supported(client):
    post_graph(client, WOUND_CARE)
    discover(client)
    _, r = run_job(client, "graph-review", review_out("approve"))  # the capability
    assert r.status_code == 200, r.text
    _, r = run_job(client, "graph-review", review_out("revise", {
        "attribute": "evidence_maturity", "claim": "Claimed E1", "verdict": "contradicted",
        "value": "E3", "source_url": "https://www.who.int/first-aid"}, {
        "attribute": "evidence_maturity", "claim": "Claimed E1", "verdict": "contradicted",
        "value": "E1", "source_url": "https://www.ifrc.org/first-aid"}, maturity="E3-E4"))
    assert r.status_code == 200, r.text
    assert sorted(sql("SELECT s.family, a.state FROM graph_assessments a JOIN graph_sources s "
                      "ON s.id = a.source_id WHERE a.subject_type = 'implementation' "
                      "AND a.attribute = 'evidence_maturity'")) == [
        ("ifrc-org", "CONFLICTED"), ("who-int", "SUPPORTED")]


def test_a_discovery_adds_no_technology_while_the_admission_lock_stands(client):
    seed_gap()
    sql("UPDATE implementations SET status = 'rejected' WHERE code = 'hand-pump-afridev'")
    discover(client, limit=1)  # queued before the lock, which stops scans of a capability with no technology
    client.post("/graph/admission-lock", json={"lock": True, "reason": "phase 2 pilot"})
    found = candidates("Rope Pump Kit", "Mystery Pump")
    found["candidates"][0].update(new_technology="Rope pump", new_technology_summary="A loop of rope.")
    job, r = run_job(client, "candidate-discovery", found)
    assert r.status_code == 200, r.text
    assert r.json().get("technologies") is None and r.json()["designs"] == 0
    assert r.json()["unplaced"] == ["Rope Pump Kit", "Mystery Pump"] and r.json()["candidates"] == 2
    assert sql("SELECT 1 FROM implementations WHERE code = 'pumping-rope-pump'") == []
    assert sql("SELECT counts->>'held_by_lock' FROM graph_updates WHERE job_id = %s", job["id"]) == [("1",)]


def test_a_discovery_proposes_technologies_for_a_capability_without_one(client):
    seed_gap()
    sql("UPDATE implementations SET status = 'rejected' WHERE code = 'hand-pump-afridev'")
    discover(client, limit=1)
    [(payload,)] = sql("SELECT input FROM jobs WHERE job_type = 'candidate-discovery'")
    assert payload["technologies"] == [] and "new_technology" in payload["output_format"]
    found = candidates("Rope Pump Kit", "Washer Rope Pump", "Mystery Pump")
    found["candidates"][0].update(new_technology="Rope pump",
                                  new_technology_summary="A loop of rope with washers.")
    found["candidates"][1]["new_technology"] = "rope pump"
    job, r = run_job(client, "candidate-discovery", found)
    assert r.status_code == 200, r.text
    assert r.json()["technologies"] == ["pumping-rope-pump"] and r.json()["designs"] == 2
    assert r.json()["unplaced"] == ["Mystery Pump"]
    assert sql("SELECT kind, status, name, description FROM implementations "
               "WHERE code = 'pumping-rope-pump'") == [
        ("technology", "candidate", "Rope pump", "A loop of rope with washers.")]
    assert sql("SELECT d.name, t.code FROM implementations d JOIN implementations t "
               "ON t.id = d.technology_id ORDER BY d.name") == [
        ("Rope Pump Kit", "pumping-rope-pump"), ("Washer Rope Pump", "pumping-rope-pump")]
    assert sql("SELECT origin FROM graph_updates WHERE job_id = %s ORDER BY id", job["id"]) == [
        ("applied-commons",), ("applied-commons",)]


# ---------------------------------------------------------------------------
# Technology articles (maintainer 2026-12-27: Phase 2 article pilot)
# ---------------------------------------------------------------------------

SOURCEBOOK = "https://www.energy.gov/pump-sourcebook.pdf"
HANDBOOK = "https://example.org/pump-handbook"


def article_text(k1="s1", k2="s2", cap="pumping", code="centrifugal-pump", extra=""):
    para = ("The impeller throws the liquid outwards and the casing turns its speed into pressure, so "
            f"the head rises with the square of the speed and efficiency peaks at 70 to 85 % [@{k1}, p. 31].")
    seal = f"Mechanical seals wear and are replaced every few years, sooner on dirty water [@{k2}]."
    sections = "".join(f"\n## {t}\n\n{para}\n\n{seal}\n" for t in (
        "How it works", "When to choose it", "Performance and limits", "Hazards and safe use", "Use",
        "Maintenance", "Variants"))
    return (f"---\ntechnology: {code}\nrevision: A\ndate: 2026-12-27\nfacts:\n"
            f"  use: {{text: \"Moving clean water at high flow.\", cite: \"{k1}, p. 4\"}}\n"
            f"  capacity: {{text: \"Efficiency peaks at 70 to 85 %.\", cite: \"{k1}, p. 31; {k2}\"}}\n"
            f"  maintenance: {{text: \"Seals are replaced every few years.\", cite: \"{k2}\"}}\n"
            "references:\n"
            f"  {k1}: {{title: \"Improving Pumping System Performance\", url: \"{SOURCEBOOK}\", type: manual}}\n"
            f"  {k2}: {{title: \"Pump handbook\", url: \"{HANDBOOK}\", type: book}}\n"
            "---\n"
            f"A centrifugal pump moves liquid with a spinning impeller; it serves [[cap:{cap}]] [@{k1}, p. 4].\n"
            f"{sections}{extra}")


def article_material():
    return {"technology": {"code": "centrifugal-pump", "name": "Centrifugal pump"},
            "sources": {"s1": {"title": "Improving Pumping System Performance", "url": SOURCEBOOK + "/"},
                        "s2": {"title": "Pump handbook", "url": HANDBOOK}},
            "claims": [{"text": "Efficiency peaks at 70 to 85 % near the best efficiency point.",
                        "source": "s1", "locator": "p. 31"}],
            "research": [{"about": "centrifugal-pump", "sources": ["s2"],
                          "findings": [{"id": 1, "text": "Mechanical seals are replaced every few years."}]}],
            "links": {"centrifugal-pump": "Centrifugal pump", "cap:pumping": "Pumping"}}


def test_an_article_is_checked_against_the_material_it_was_written_from(client):
    import articlecheck

    mat = article_material()
    good = articlecheck.check(article_text(), "centrifugal-pump", mat)
    assert good == {"errors": [], "warnings": []}
    # A number its cited sources do not hold, a statement with no citation: warnings, by file line.
    text = article_text(extra="\nAt 1,450 rpm it lifts 12 m [@s1].\n\n" + "It runs quietly " * 4 + "\n")
    lines = text.splitlines()
    warned = articlecheck.check(text, "centrifugal-pump", mat)
    assert warned["errors"] == []
    n = lines.index("At 1,450 rpm it lifts 12 m [@s1].") + 1
    assert warned["warnings"] == [
        f"line {n}: 12, 1450 not found in what the cited sources back; a value worked out here says so in words",
        f"line {n + 2}: a statement with no citation"]

    def errors(text, code="centrifugal-pump", material=mat, known=None):
        return articlecheck.check(text, code, material, known)["errors"]

    invented = article_text().replace(HANDBOOK, "https://invented.example/")
    assert errors(invented) == ["reference 's2' (https://invented.example/) is not a source in the material"]
    assert errors(article_text(extra="\nAs measured [@s9, p. 2].\n")) == [
        f"line {len(article_text().splitlines()) + 2}: citation of unknown reference 's9'"]
    assert errors(article_text(extra="\nThe record lists three failure modes [@s1].\n"))[0].endswith(
        "talks about records")
    assert errors(article_text(), "centrifugal-pump-magnetic")[0].startswith("technology is")
    assert errors(article_text(extra="\nSee [[centrifugal-pump-sealed]] [@s1].\n"))[0].endswith(
        "link to 'centrifugal-pump-sealed', which the material does not name")
    assert errors(article_text(extra="\n![A pump](figures/pump.svg)\n"))[0].endswith("not in this job")
    assert errors(article_text(cap="lifting"), material=None, known={"centrifugal-pump", "cap:pumping"}) == [
        "line 13: link to unknown 'cap:lifting'"]
    assert errors("no header") == ["no YAML header between --- lines"]
    # The header reader used where PyYAML is missing (the API) reads what an article header holds.
    head = article_text().split("---\n")[1] + "  s3: {source: doe-pumps}  # a record\n"
    assert articlecheck._mini_yaml(head) == {
        "technology": "centrifugal-pump", "revision": "A", "date": "2026-12-27",
        "facts": {"use": {"text": "Moving clean water at high flow.", "cite": "s1, p. 4"},
                  "capacity": {"text": "Efficiency peaks at 70 to 85 %.", "cite": "s1, p. 31; s2"},
                  "maintenance": {"text": "Seals are replaced every few years.", "cite": "s2"}},
        "references": {"s1": {"title": "Improving Pumping System Performance", "url": SOURCEBOOK,
                              "type": "manual"},
                       "s2": {"title": "Pump handbook", "url": HANDBOOK, "type": "book"},
                       "s3": {"source": "doe-pumps"}}}


def pilot(monkeypatch, code="centrifugal-pump"):
    import articles

    monkeypatch.setattr(articles, "PILOT", (code,))
    monkeypatch.setattr(articles, "MIN_SOURCED", 2)
    monkeypatch.setattr(articles, "MIN_SOURCES", 2)
    return articles


def research_read(*sources):
    """A completed research job that read the sources (url, title)."""
    from psycopg.types.json import Jsonb
    [(jid,)] = sql("INSERT INTO jobs (job_type, worker, status, input) VALUES "
                   "('literature-collection', 'apollo-hermes', 'completed', '{}') RETURNING id")
    for url, title in sources:
        sql("INSERT INTO evidence (source_uri, title, metadata) VALUES (%s, %s, %s)", url, title,
            Jsonb({"job_id": jid}))
    return jid


def test_a_thin_pilot_technology_is_asked_its_article_question_first(client, monkeypatch):
    articles = pilot(monkeypatch)
    pump_graph(client)
    sql("DELETE FROM graph_assessments")
    [asked] = discover(client)["articles"]
    assert asked["for"] == "material" and asked["job_type"] == "literature-collection"
    [(text, subject)] = sql("SELECT q.question, i.code FROM questions q "
                            "JOIN implementations i ON i.id = q.subject_implementation_id")
    assert text.startswith("Centrifugal pump: how it works, when to choose it") and subject == "centrifugal-pump"
    assert discover(client)["articles"] == []  # its question waits for its answer
    sql("UPDATE jobs SET status = 'completed' WHERE id = %s", asked["id"])
    [written] = discover(client)["articles"]  # answered: the article is written from what there is
    assert written["for"] == "article" and written["unit_key"] == f"{articles.KEY}:centrifugal-pump:1"


def test_an_article_job_is_queued_once_and_its_result_checked(client, monkeypatch):
    articles = pilot(monkeypatch)
    pump_graph(client)
    jid = research_read((SOURCEBOOK, "Improving Pumping System Performance"), (HANDBOOK, "Pump handbook"))
    finding_on("centrifugal-pump", "Efficiency peaks at 70 to 85 % near the best efficiency point.", jid)
    finding_on("centrifugal-pump", "Mechanical seals are replaced every few years.", jid)
    [queued] = discover(client)["articles"]
    assert queued["for"] == "article" and queued["job_type"] == "build-pack"
    assert discover(client)["articles"] == []
    job = claim(client, APOLLO, ["build-pack"]).json()["job"]
    assert job["id"] == queued["id"]
    inp = job["input"]
    assert inp["format"] == "ac-article/1" and inp["technology"] == "centrifugal-pump"
    assert inp["maintainer_focus"]["focus"] == "article pilot: centrifugal-pump"
    assert set(inp["tools"]) == {"check_article.py", "ARTICLE-GUIDE.md"}
    assert len(inp["instructions"]) <= 8000 and len(inp["output_format"]) <= 4000
    import articlecheck
    mat = inp["material"]
    by_url = {articlecheck._norm_url(s["url"]): k for k, s in mat["sources"].items()}
    keys = {u: by_url[articlecheck._norm_url(u)] for u in (SOURCEBOOK, HANDBOOK)}
    [group] = [g for g in mat["research"] if g["about"] == "centrifugal-pump"]
    assert {keys[SOURCEBOOK], keys[HANDBOOK]} <= set(group["sources"]) and len(group["findings"]) == 2
    cap = mat["technology"]["capability"]["code"]
    good = article_text(keys[SOURCEBOOK], keys[HANDBOOK], cap)
    bad = client.post(f"/jobs/{job['id']}/complete", json={"worker": APOLLO, "output": {
        "summary": "The pump article.", "article": good.replace(HANDBOOK, "https://invented.example/")}})
    assert bad.status_code == 422 and "is not a source in the material" in bad.text
    complete(client, job, {"summary": "The pump article.", "article": good.replace("\n", "\r\n"),
                           "gaps": ["Curves: no pump curve in the material."]})
    [(out,)] = sql("SELECT output FROM jobs WHERE id = %s", job["id"])
    assert out["article"] == good and out["warnings"] == [] and out["gaps"] == ["Curves: no pump curve in the material."]
    assert sql("SELECT count(*) FROM build_packs") == [(0,)]
    assert discover(client)["articles"] == []  # one article returned: no other
    # A technology whose article jobs fail ATTEMPTS times waits for the maintainer.
    sql("UPDATE jobs SET status = 'failed' WHERE id = %s", job["id"])
    [again] = discover(client)["articles"]
    assert again["unit_key"] == f"{articles.KEY}:centrifugal-pump:2"
    sql("UPDATE jobs SET status = 'failed' WHERE id = %s", again["id"])
    assert discover(client)["articles"] == []


def test_a_reviewed_article_is_corrected_by_a_job_that_keeps_what_it_has(client, monkeypatch):
    # maintainer 2026-12-29: Mistral checks articles once a day, AC's worker corrects them
    articles = pilot(monkeypatch)
    pump_graph(client)
    jid = research_read((SOURCEBOOK, "Improving Pumping System Performance"))
    finding_on("centrifugal-pump", "Efficiency peaks at 70 to 85 % near the best efficiency point.", jid)
    assert client.get("/articles/no-such/material").status_code == 404
    mat = client.get("/articles/centrifugal-pump/material").json()
    assert mat["technology"]["code"] == "centrifugal-pump"
    cap = mat["technology"]["capability"]["code"]
    # The published article has a source and a figure the material does not.
    text = article_text(cap=cap, extra="\n![Pump section](figures/pump.svg)\n")
    ask = {"reviewer": "Mistral, daily review", "article": text, "findings": [
        {"severity": "major", "location": "Hazards", "defect": "No word on running dry.", "correction": "Add it."}]}
    url = "/articles/centrifugal-pump/corrections"
    assert client.post(url, json={**ask, "findings": []}).status_code == 422
    got = client.post(url, json=ask).json()
    assert got["queued"] and got["job"]["job_type"] == "build-pack"
    again = client.post(url, json=ask).json()
    assert not again["queued"] and again["job"]["id"] == got["job"]["id"]
    [(inp,)] = sql("SELECT input FROM jobs WHERE id = %s", got["job"]["id"])
    assert inp["revision"] == "B" and inp["article"] == text and inp["corrects_sha256"] == articles.sha(text)
    assert inp["review"]["findings"][0]["defect"] == "No word on running dry."
    assert inp["material"]["figures"] == ["figures/pump.svg"]
    assert any(s["url"] == HANDBOOK for s in inp["material"]["sources"].values())
    assert "Finding not accepted" in inp["instructions"] and len(inp["instructions"]) <= 12000
    good = text.replace("revision: A", "revision: B").replace("date: 2026-12-27", f"date: {inp['date']}")
    out = articles.validate_article(inp, {"summary": "Corrected.", "article": good, "gaps": []})
    assert out["article"] == good
    with pytest.raises(ValueError, match="figure"):
        articles.validate_article(inp, {"summary": "x" * 20, "article": good + "\n![x](figures/new.svg)\n", "gaps": []})
    monkeypatch.setattr(articles, "KEEP", 1.5)
    with pytest.raises(ValueError, match="keep the rest"):
        articles.validate_article(inp, {"summary": "x" * 20, "article": good, "gaps": []})
    # Two corrections, then the maintainer.
    assert client.post(url, json={**ask, "article": good}).json()["queued"]
    third = client.post(url, json={**ask, "article": good + "\nMore.\n"}).json()
    assert not third["queued"] and "maintainer" in third["reason"]


def test_an_article_goes_ahead_of_a_more_urgent_research_job(client):
    # maintainer 2026-12-28: articles ahead of ordinary research (on 2026-12-27 they ranked with it)
    from psycopg.types.json import Jsonb
    focus = {"maintainer_focus": {"focus": "x", "pick": False}}
    sql("INSERT INTO jobs (job_type, worker, priority, input, unit_key) VALUES "
        "('build-pack', 'unassigned', 0.85, %s, 'build-pack:article:x:1'), "
        "('literature-collection', 'unassigned', 0.9, %s, 'literature-collection:x')",
        Jsonb({"format": "ac-article/1", **focus}), Jsonb(focus))
    order = [claim(client, APOLLO, ["build-pack", "literature-collection"]).json()["job"]["job_type"]
             for _ in range(2)]
    assert order == ["build-pack", "literature-collection"]


def test_the_admission_lock_stops_research_asking_for_new_technologies(client, monkeypatch):
    """While the lock stands nothing asks for technologies: no scan of a capability with none, by
    the gap step or the ranking step, and no capability question (maintainer 2026-12-27). Without
    the lock the same pass asks both."""
    monkeypatch.setenv("RANK_TARGET", "1000")
    monkeypatch.setenv("RANK_LOW", "1000")
    monkeypatch.setenv("RANK_SHARES", "exploratory=1")
    seed_gap()
    for n in range(5):  # enough on the lathe: its capability would be asked about
        finding_on("gingery-lathe", f"Lathe finding {n}")
    sql("UPDATE implementations SET status = 'rejected' WHERE code = 'hand-pump-afridev'")
    client.post("/graph/admission-lock", json={"lock": True, "reason": "phase 2 pilot"})
    asked = "SELECT count(*) FROM questions WHERE position('the technologies and designs' in question) > 0"
    scans = "SELECT count(*) FROM jobs WHERE job_type = 'candidate-discovery'"
    discover(client)
    discover(client)
    assert sql(asked) == [(0,)] and sql(scans) == [(0,)]
    client.post("/graph/admission-lock", json={"lock": False, "reason": "test"})
    discover(client)
    discover(client)
    assert sql(asked) != [(0,)] and sql(scans) != [(0,)]


# ---------------------------------------------------------------------------
# Evidence corrections (independent audit 2026-12-28)
# ---------------------------------------------------------------------------


def test_material_verification_keeps_its_overflow_and_puts_hazards_first(client):
    """24 quantitative findings and a hazard: the hazard goes in the first
    dispatch of 24, the 25th finding is queued behind them at the overflow
    priority, not dropped. A later stage queues none that is waiting; one whose
    verification job failed is queued again."""
    pump_graph(client)
    texts = [f"Head is {n} m at {n * 10} l/min." for n in range(1, 25)]
    qs = [finding_on("centrifugal-pump", t) for t in texts]
    h = finding_on("centrifugal-pump", "An open coupling entangles clothing.")
    brief = {"design": {"code": "afridev-hand-pump"}, "technology_knowledge": {"findings": [
        {"id": i, "finding": t, "quantitative": True} for i, t in zip(qs, texts)] + [
        {"id": h, "finding": "An open coupling entangles clothing.", "quantitative": False}]}}
    jobs = client.post("/packs/drafts/requests", json=draft_request(brief=brief)).json()["verification"]["jobs"]
    priority = dict(sql("SELECT id, priority FROM jobs WHERE id = ANY(%s)", [j["job"] for j in jobs]))
    assert [priority[j["job"]] for j in jobs] == [0.85, 0.85, 0.85, 0.6]
    assert h in [f for j in jobs[:3] for f in j["findings"]] and jobs[3]["findings"] == [qs[23]]
    later = client.post("/packs/drafts/requests", json=draft_request(brief=brief, stage="model")).json()
    assert later["verification"]["jobs"] == [] and len(later["verification"]["skipped"]) == 25
    sql("UPDATE jobs SET status = 'failed' WHERE id = %s", jobs[3]["job"])
    again = client.post("/packs/drafts/requests", json=draft_request(brief=brief, stage="materials")).json()
    assert [j["findings"] for j in again["verification"]["jobs"]] == [[qs[23]]]


def test_project_research_reaches_a_brief_only_through_the_evidence_rule(client):
    """A project's research findings reach a draft brief with their ids and
    verification, under the rule every knowledge block uses: disputed ones and
    ones a verification found not supported are left out, counted. Its
    unverified figures go to verification with the rest of the brief."""
    import importlib.util
    from psycopg.types.json import Jsonb
    import main
    spec = importlib.util.spec_from_file_location("draft_job", ROOT / "ops" / "packs" / "draft_job.py")
    dj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dj)
    pid = admitted_project(client)
    [(qid,)] = sql("SELECT id FROM questions WHERE project_id = %s ORDER BY id LIMIT 1", pid)

    def found(text, status="active", verification=None):
        [(fid,)] = sql("INSERT INTO findings (project_id, question_id, finding, confidence, status, "
                       "verification) VALUES (%s, %s, %s, 0.6, %s, %s) RETURNING id", pid, qid, text, status,
                       Jsonb(verification) if verification else None)
        return fid
    ok = found("The filter sustains 0.2 m/h.", verification={"status": "supported", "locator": "p. 4",
                                                             "source_url": "https://example.org/ssf"})
    figure = found("The sand bed is 1 m deep.")
    found("Filters never clog.", status="disputed")
    found("The filter removes 99.9 % of viruses.", verification={"status": "not-supported"})
    record = client.get(f"/projects/{pid}/record").json()
    [q] = [q for q in dj._research(record["questions"]) if q["findings"] or q.get("findings_disputed_or_unsupported")]
    assert [f["id"] for f in q["findings"]] == [ok, figure]
    assert q["findings"][0]["verification"]["status"] == "supported"
    assert q["findings_disputed_or_unsupported"].startswith("2 findings")
    assert main._material_findings({"research": [q]}) == [figure]


def test_a_pack_recheck_is_asked_again_after_a_failed_review_and_none_is_dropped(client):
    """Findings put to a pack review that failed or was cancelled are put to the
    next; past the six a review takes, one point names the rest."""
    from psycopg.types.json import Jsonb
    pump_graph(client)
    ids = [finding_on("centrifugal-pump", f"Claim {n}.") for n in range(9)]
    for i in ids:
        sql("UPDATE findings SET verification = %s WHERE id = %s",
            Jsonb({"status": "not-supported", "job_id": 1, "packs": ["AC-BP-WB"]}), i)
    first = client.post("/packs/reviews/requests", json=pack_request()).json()["job"]
    [(inp,)] = sql("SELECT input FROM jobs WHERE id = %s", first["id"])
    assert inp["recheck_findings"] == ids
    assert sum(f.startswith("finding ") for f in inp["focus"]) == 5
    assert any(f.startswith("4 more findings") and str(ids[-1]) in f for f in inp["focus"])
    sql("UPDATE jobs SET status = 'cancelled' WHERE id = %s", first["id"])
    second = client.post("/packs/reviews/requests", json=pack_request(manifest_sha256="b" * 64)).json()["job"]
    [(inp2,)] = sql("SELECT input FROM jobs WHERE id = %s", second["id"])
    assert inp2["recheck_findings"] == ids


def test_a_verification_keeps_the_ones_before_it_and_support_must_quote_a_figure(client):
    """A later verification keeps the earlier one in its history. "Supported"
    with a quoted passage that holds none of the finding's figures is recorded
    as partly supported, saying why."""
    pump_graph(client)
    a = finding_on("centrifugal-pump", "Efficiency peaks near 70 % at 1,450 rpm.")
    b = finding_on("centrifugal-pump", "Head is 12 m at 2,000 l/h.")
    doe = "https://www.energy.gov/pump-sourcebook.pdf"

    def verify(entries):
        client.post("/findings/verification-requests", json={"finding_ids": [a, b]})
        j = claim(client, APOLLO, ["literature-collection"]).json()["job"]
        complete(client, j, {"summary": "checked", "findings": [], "verifications": entries, "evidence": [
            {"source_uri": doe, "title": "Pump sourcebook", "source_type": "government"}]})
        return dict(sql("SELECT id, verification FROM findings WHERE id IN (%s, %s)", a, b))
    v = verify([{"finding_id": a, "status": "supported", "source_url": doe, "locator": "p. 12",
                 "excerpt": "efficiency is highest near the best efficiency point"},
                {"finding_id": b, "status": "supported", "source_url": doe, "locator": "p. 14",
                 "excerpt": "a head of 12 m at 2000 l/h"}])
    assert v[a]["status"] == "partly-supported" and "none of the finding's figures" in v[a]["limitations"]
    assert v[b]["status"] == "supported" and "history" not in v[b]
    v = verify([{"finding_id": a, "status": "supported", "source_url": doe, "locator": "p. 12",
                 "excerpt": "a peak efficiency of 70 % at 1450 rpm"},
                {"finding_id": b, "status": "source-unavailable", "limitations": "the address failed"}])
    assert v[a]["status"] == "supported" and [x["status"] for x in v[a]["history"]] == ["partly-supported"]
    assert v[b]["status"] == "source-unavailable" and v[b]["history"][0]["locator"] == "p. 14"


def test_a_queued_job_may_carry_a_record_with_dates(client):
    """A verified finding's follow-up review holds the finding's times: queuing it failed, and with it the
    finished verification job's result (jobs 2811 and 2812, 2026-12-29)."""
    import datetime
    import main
    when = datetime.datetime(2026, 12, 29, tzinfo=datetime.timezone.utc)
    with main.db() as conn, conn.cursor() as cur:
        made = main._enqueue(cur, unit_key="graph-review:dates", job_type="graph-review", priority=0.5,
                             payload={"known": [{"verified_at": when}], "maintainer_focus": {"focus": "test"}})
        conn.commit()
    assert sql("SELECT input->'known'->0->>'verified_at' FROM jobs WHERE id = %s", made["id"])[0][0].startswith("2026-12-29")
