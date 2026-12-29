"""Tests of the review and hand-off in draft_autoexport.py: python3 -I test_handoff.py (beside the script)."""
import importlib.util
import hashlib
import json
import os
import tempfile
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ops", "packs")
spec = importlib.util.spec_from_file_location("dae", os.path.join(HERE, "draft_autoexport.py"))
dae = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dae)
REPO_JOB = os.path.join(HERE, "draft_job.py")
KEY = "AC-BP-XX/A"


def job(i, stage, status="completed", files=True, **kw):
    j = {"id": i, "stage": stage, "status": status, "pack": "AC-BP-XX", "revision": "A", "title": "Thing",
         "design": "ac-bp-xx", "project": None, "hazard": "low", "draft": True}
    if status == "completed":
        j["files"] = files
    j.update(kw)
    return j


def finding(severity, file, issue="it is wrong", **kw):
    return dict({"severity": severity, "file": file, "location": "", "issue": issue, "suggestion": ""}, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        dae.WT = self.tmp.name
        dae.STATE = os.path.join(self.tmp.name, "state", "state.json")
        os.makedirs(os.path.dirname(dae.STATE))
        self.folder = os.path.join(self.tmp.name, "packs", "AC-BP-XX", "A")
        os.makedirs(os.path.join(self.folder, "engineering"))
        self.outputs = {}
        dae.job_detail = lambda i: {"output": self.outputs.get(i, {})}
        self.calls, self.posts, self.findings = [], [], ""
        self.answer = (200, {"queued": True, "job": {"id": 900}})
        self.stored = []

        def run(*argv, check=True):
            self.calls.append(list(argv))
            if "--findings" in argv:
                self.findings = open(argv[argv.index("--findings") + 1], encoding="utf-8").read()
            return type("R", (), {"returncode": 0, "stdout": "200 queued", "stderr": ""})()

        def post(path, body):
            self.posts.append((path, body))
            return self.answer
        dae.run, dae.post = run, post
        dae.get = lambda path: self.stored

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, text):
        f = os.path.join(self.folder, path)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(text)

    def state(self, jobs, asked=None):
        return {KEY: [j["id"] for j in jobs if j["status"] == "completed" and j.get("files")],
                "_reviews": {KEY: asked or {}}}

    def reviewed(self, draft, stage, recommendation="approve", findings=(), job_id=900, review=7):
        return {str(draft): {"job": job_id, "stage": stage, "review": review, "recommendation": recommendation,
                             "findings": list(findings), "summary": "A summary.", "date": "2026-12-27T01:00:00"}}


class NextJob(Base):
    def plan(self, jobs, asked=None, reviews=None, state=None):
        return dae.next_job(KEY, jobs, state or self.state(jobs, asked), reviews if reviews is not None else {900: "completed"})

    def test_a_returned_draft_with_no_review_asked_gets_its_stage_review(self):
        self.assertEqual(self.plan([job(1, "basis")])["review"]["id"], 1)

    def test_a_job_in_hand_means_nothing_happens(self):
        self.assertIsNone(self.plan([job(1, "basis"), job(2, "model", "queued")]))
        self.assertIsNone(self.plan([job(1, "basis"), job(2, "model", "running")]))
        asked = {"1": {"job": 900, "stage": "basis"}}
        self.assertIsNone(self.plan([job(1, "basis")], asked, {900: "queued"}))
        self.assertIsNone(self.plan([job(1, "basis")], asked, {900: "running"}))

    def test_an_approved_stage_is_handed_to_the_next_with_reviews_and_gaps(self):
        self.outputs[1] = {"gaps": ["the seat height has no source", {"file": "x", "why": "y"}]}
        self.write("engineering/review.md",
                   "# Review record\n\n**Status: x**\n\n## Stage reviews\n\n### Basis, job 1\n\n| Field | Value |\n|---|---|\n"
                   "| a | b |\n\n1. **The load is missing.** For the calculations stage.\n\n## Required before release\n\n1. Checks.\n")
        p = self.plan([job(1, "basis")], self.reviewed(1, "basis"))
        self.assertEqual((p["draft"], p["redraft"], p["last"]["id"]), ("model", None, 1))
        self.assertIn("GAP raised by the basis stage (job 1): the seat height has no source", p["findings"])
        self.assertTrue(any("The load is missing" in f for f in p["findings"]))
        self.assertFalse(any(f.startswith("|") for f in p["findings"]))
        self.assertFalse(any("Required before release" in f or "Checks." in f for f in p["findings"]))
        self.assertIn("pack review 7: approve", p["status"])
        self.assertIn("the model stage is being drafted", p["status"])

    def test_a_model_whose_own_checks_fail_is_corrected_once_before_any_review(self):
        self.outputs[2] = {"model": {"failing": ["C10: nothing projects more than 200 mm"]}, "gaps": ["g2"]}
        p = self.plan([job(1, "basis"), job(2, "model")])
        self.assertEqual((p["draft"], p["redraft"]), ("model", 2))
        self.assertIn("C10: nothing projects more than 200 mm", p["findings"][0])
        self.assertIn("Do not loosen a check", p["findings"][0])
        self.outputs[3] = {"model": {"failing": ["C10: still"]}, "gaps": ["g3"]}
        jobs = [job(1, "basis"), job(2, "model"), job(3, "model")]
        self.assertEqual(self.plan(jobs)["review"]["id"], 3)  # the correction is reviewed, not corrected again
        p = self.plan(jobs, self.reviewed(3, "model"))
        self.assertEqual((p["draft"], p["redraft"]), ("calculations", None))
        self.assertTrue(any("still fails (job 3)" in f and "C10: still" in f for f in p["findings"]))
        self.assertIn("GAP raised by the model stage (job 3): g3", p["findings"])
        self.assertFalse(any("g2" in f for f in p["findings"]))  # only the newest job of a stage speaks for it

    def test_a_review_that_asks_for_changes_sends_the_stage_back_with_its_findings(self):
        asked = self.reviewed(2, "model", "revise", [
            finding("major", "design/model.json", "the cleat pair does not hook", location="C1", suggestion="one layer"),
            finding("minor", "design/model.json", "check C18 is worded wrongly"),
            finding("note", "design/model.json", "tidy")])
        p = self.plan([job(1, "basis"), job(2, "model")], asked)
        self.assertEqual((p["draft"], p["redraft"]), ("model", 2))
        self.assertEqual(len(p["findings"]), 2)
        self.assertIn("REVIEW FINDING (major), design/model.json C1: the cleat pair does not hook Suggested: one layer",
                      p["findings"][0])
        self.assertIn("(minor)", p["findings"][1])
        self.assertIn("is being redrafted on its findings", p["status"])

    def test_a_finding_in_a_stage_not_drafted_yet_or_in_a_file_the_export_writes_sends_nothing_back(self):
        asked = self.reviewed(2, "model", "revise", [finding("blocker", "materials/bom.csv", "there is no bill of materials"),
                                                     finding("major", "manifest.json", "the manifest lists blockers"),
                                                     finding("major", "tools/model.py", "the tool is long")])
        p = self.plan([job(1, "basis"), job(2, "model")], asked)
        self.assertEqual((p["draft"], p["redraft"]), ("calculations", None))

    def test_a_finding_in_an_earlier_stages_file_sends_that_stage_back(self):
        asked = self.reviewed(3, "calculations", "revise", [finding("major", "design-basis.md", "49 N per kilogram")])
        p = self.plan([job(1, "basis"), job(2, "model"), job(3, "calculations")], asked)
        self.assertEqual((p["draft"], p["redraft"]), ("basis", 1))
        # and once the basis is back and passes, drafting goes on after the furthest stage, not after the basis
        jobs = [job(1, "basis"), job(2, "model"), job(3, "calculations", paths=["engineering/risk-assessment.md"]),
                job(4, "basis")]  # an earlier format's calculations job wrote the risk assessment too
        p = self.plan(jobs, self.reviewed(4, "basis"))
        self.assertEqual((p["draft"], p["redraft"]), ("materials", None))

    def test_a_finding_with_no_file_falls_to_the_stage_under_review(self):
        asked = self.reviewed(2, "model", "revise", [finding("major", "", "the handle is a tower")])
        self.assertEqual(self.plan([job(1, "basis"), job(2, "model")], asked)["redraft"], 2)

    def test_each_rejection_of_a_stage_escalates_and_the_fourth_blocks_it(self):
        bad = [finding("major", "design-basis.md", "the clamp cannot close")]
        for n in range(1, 5):
            self.outputs[n] = {"files": {"design-basis.md": f"draft {n}"}}
        seen = []
        for n in (1, 2, 3):
            jobs = [job(i, "basis") for i in range(1, n + 1)]
            p = self.plan(jobs, self.reviewed(n, "basis", "revise", bad))
            self.assertEqual((p["draft"], p["redraft"], p["rejection"]), ("basis", n, n))
            dae.queue_draft(KEY, p, False)
            seen.append(" ".join(self.calls[-1]))
        self.assertNotIn("root cause", seen[0])
        self.assertNotIn("reassess", seen[0])
        self.assertIn("the second substantive rejection of this stage", seen[1])
        self.assertIn("root cause", seen[1])
        self.assertIn("unless a finding says the concept itself cannot work", seen[1])
        self.assertNotIn("another approach", " ".join(seen))
        self.assertIn("the third substantive rejection of this stage", seen[2])
        self.assertIn("keep the design unless a finding says the concept cannot work", seen[2])
        jobs = [job(i, "basis") for i in range(1, 5)]
        p = self.plan(jobs, self.reviewed(4, "basis", "revise", bad))
        self.assertTrue(p["hold"].startswith("blocked: "))
        self.assertIn("4 substantive rejections", p["hold"])
        self.assertIn("takes no development place", p["hold"])
        # a fourth draft that passes goes on
        self.assertEqual(self.plan(jobs, self.reviewed(4, "basis"))["draft"], "model")
        self.assertIn("root cause", self.plan(jobs[:2], self.reviewed(2, "basis", "revise", bad))["status"])

    def test_the_models_correction_of_its_own_checks_is_not_a_rejection(self):
        bad = [finding("major", "design/model.json", "the arm does not reach")]
        jobs = [job(1, "basis"), job(2, "model"), job(3, "model")]
        asked = dict(self.reviewed(1, "basis"), **self.reviewed(3, "model", "revise", bad))  # job 2 never reviewed
        self.assertEqual(self.plan(jobs, asked)["rejection"], 1)
        asked = dict(self.reviewed(1, "basis"), **self.reviewed(2, "model", "revise", bad),
                     **self.reviewed(3, "model", "revise", bad))
        self.assertEqual(self.plan(jobs, asked)["rejection"], 2)

    def test_a_correction_that_returns_the_same_files_blocks_the_stage(self):
        bad = [finding("major", "design-basis.md", "the clamp cannot close")]
        self.outputs[1] = self.outputs[2] = {"files": {"design-basis.md": "same", "ATTRIBUTION.md": "x"}}
        p = self.plan([job(1, "basis"), job(2, "basis")], self.reviewed(2, "basis", "revise", bad))
        self.assertIn("returned the same files as draft job 1", p["hold"])
        self.assertTrue(p["hold"].startswith("blocked: "))
        self.outputs[2] = {"files": {"design-basis.md": "changed", "ATTRIBUTION.md": "x"}}
        self.assertEqual(self.plan([job(1, "basis"), job(2, "basis")],
                                   self.reviewed(2, "basis", "revise", bad))["rejection"], 2)

    def test_a_review_that_fails_or_cannot_be_asked_does_not_stop_the_pack(self):
        asked = {"1": {"job": 900, "stage": "basis"}}
        p = self.plan([job(1, "basis")], asked, {900: "failed"})
        self.assertEqual(p["draft"], "model")
        self.assertIn("so it is not reviewed", p["status"])
        p = self.plan([job(1, "basis")], {"1": {"job": None, "stage": "basis", "problem": "409 paused"}}, {})
        self.assertEqual(p["draft"], "model")
        self.assertIn("could not be requested", p["status"])

    def test_when_every_stage_is_drafted_and_reviewed_it_waits_for_the_maintainer(self):
        jobs = [job(n + 1, s) for n, s in enumerate(dae.STAGES)]
        self.assertEqual(self.plan(jobs)["review"]["stage"], "readme")
        p = self.plan(jobs, self.reviewed(12, "readme"))
        self.assertIn("every stage is drafted", p["done"])
        self.assertIn("Release is the maintainer's decision", p["done"])
        asked = self.reviewed(12, "readme", "revise", [finding("major", "materials/bom.csv", "no screws listed")])
        self.assertEqual(self.plan(jobs, asked)["draft"], "materials")

    def test_a_cancelled_job_or_two_failures_hold_the_revision(self):
        self.assertIn("cancelled", self.plan([job(1, "basis"), job(2, "model", "cancelled")])["hold"])
        jobs = [job(1, "basis"), job(2, "model", "failed"), job(3, "model", "failed")]
        self.assertIn("the model stage has failed 2 times", self.plan(jobs, self.reviewed(1, "basis"))["hold"])
        self.assertEqual(self.plan(jobs[:2], self.reviewed(1, "basis"))["draft"], "model")

    def test_nothing_is_handed_on_from_files_that_are_not_exported(self):
        state = self.state([job(1, "basis")])
        state[KEY] = []
        self.assertIn("not exported", self.plan([job(1, "basis")], state=state)["wait"])

    def test_at_most_sixty_findings_go_to_a_draft_the_newest_review_first(self):
        self.outputs[1] = {"gaps": [f"gap {n}" for n in range(12)]}
        body = "".join(f"### Stage {s}\n\n" + "".join(f"finding {s}.{n}\n\n" for n in range(40)) for s in (1, 2))
        self.write("engineering/review.md", f"# Review record\n\n**Status: x**\n\n## Stage reviews\n\n{body}{dae.MARK}\n")
        p = self.plan([job(1, "basis")], self.reviewed(1, "basis"))
        self.assertEqual(len(p["findings"]), 60)
        self.assertIn("STAGE REVIEWS so far", p["findings"][0])
        self.assertEqual(p["findings"][1:3], ["### Stage 2", "finding 2.0"])


class Record(Base):
    def test_a_review_is_written_before_what_release_requires_and_the_status_is_replaced(self):
        entry = Base.reviewed(self, 2, "model", "revise", [finding("major", "design/model.json", "it does not hook")])["2"]
        entry["unchecked"] = ["the hinge against a product"]
        text = dae.with_section(dae.NOT_REVIEWED, dae.section_of("2", entry))
        self.assertEqual(text.count("## Stage reviews"), 1)
        self.assertLess(text.index("### Model stage, as returned by draft job 2: pack review 7"), text.index(dae.MARK))
        self.assertIn("| Recommendation (approve, revise, reject) | revise |", text)
        self.assertIn("1. (major), design/model.json: it does not hook", text)
        self.assertIn("Not checked in this review: the hinge against a product.", text)
        self.assertIn("not the drafting run, on the same model", text)
        text = dae.with_status(text, "held for the maintainer: because.")
        self.assertEqual(text.count("**Status:"), 1)
        self.assertIn("**Status: held for the maintainer: because.** Nothing in this revision is released", text)
        bare = dae.with_section("# Review record\n\nno headings\n", "### S\n\nbody\n")
        self.assertIn("## Stage reviews\n\n### S", bare)
        self.assertIn("**Status: s.**", dae.with_status("# Review record\n\ntext\n", "s."))

    def test_each_recorded_finding_is_carried_to_the_next_stage_as_its_own_paragraph(self):
        entry = Base.reviewed(self, 1, "basis", "approve", [finding("minor", "design-basis.md", "a" * 2000),
                                                            finding("note", "design-basis.md", "second")])["1"]
        self.write("engineering/review.md", dae.with_section(dae.NOT_REVIEWED, dae.section_of("1", entry)))
        carried = dae.review_paragraphs(KEY)
        self.assertTrue(any(p.startswith("1. (minor), design-basis.md: aaa") for p in carried))
        self.assertTrue(any(p.startswith("2. (note), design-basis.md: second") for p in carried))
        self.assertTrue(all(len(p) <= 1500 for p in carried))

    def test_a_review_by_mistral_is_recorded_as_mistrals(self):
        state = {"_reviews": {KEY: {"1": {"job": 900, "stage": "basis", "worker": "mistral-review"}}}}
        who = "Mistral 5 Nano (mistral5-nano, reasoning effort low): a different model (pack-review job 900)"
        self.stored = [{"id": 7, "job_id": 900, "recommendation": "approve", "summary": "S",
                        "created_at": "2026-12-27", "findings": [], "unchecked": [], "reviewer": who}]
        [(draft, entry)] = dae.record_reviews(KEY, {900: "completed"}, state)
        text = dae.section_of(draft, entry)
        self.assertIn(f"| Reviewer identity and type | {who}; queued by the pipeline |", text)
        self.assertNotIn("on the same model", text)

    def test_a_returned_review_is_read_once_into_the_state(self):
        state = {"_reviews": {KEY: {"2": {"job": 900, "stage": "model"}, "1": {"job": 899, "stage": "basis", "review": 6}}}}
        self.stored = [{"id": 7, "job_id": 900, "recommendation": "revise", "summary": "S", "created_at": "2026-12-27T01:02:03",
                        "findings": [{"severity": "major", "file": "design/model.json", "issue": "x" * 5000}],
                        "unchecked": ["u"]}]
        self.assertEqual(dae.record_reviews(KEY, {900: "running"}, state), [])
        new = dae.record_reviews(KEY, {900: "completed", 899: "completed"}, state)
        self.assertEqual([d for d, _ in new], ["2"])
        entry = state["_reviews"][KEY]["2"]
        self.assertEqual((entry["review"], entry["recommendation"]), (7, "revise"))
        self.assertEqual(len(entry["findings"][0]["issue"]), 1500)
        self.assertEqual(dae.record_reviews(KEY, {900: "completed"}, state), [])


class Ask(Base):
    def test_the_request_holds_the_manifest_the_stage_files_and_what_to_look_at(self):
        self.write("manifest.json", "{}")
        self.write("design-basis.md", "basis")
        self.write("design/model.json", "{\"m\": 1}")
        self.write("design/model-report.md", "report")
        self.write("design/drawings/x.svg", "<svg/>")
        jobs = [job(1, "basis"), job(2, "model", hazard="moderate")]
        state = {}
        self.assertIsNone(dae.ask_review(KEY, jobs[-1], jobs, state, False))
        path, body = self.posts[0]
        self.assertEqual(path, "/packs/reviews/requests")
        self.assertEqual(sorted(body["files"]), ["design-basis.md", "design/model-report.md", "design/model.json",
                                                 "manifest.json"])  # no drawing, no tool
        self.assertEqual((body["pack_id"], body["revision"], body["hazard"]), ("AC-BP-XX", "A", "moderate"))
        self.assertRegex(body["manifest_sha256"], "^[0-9a-f]{64}$")
        self.assertTrue(all(len(f) <= 400 for f in body["focus"]))
        self.assertIn("The model stage has just been drafted (draft job 2)", body["focus"][0])
        self.assertIn("calculations, risk, materials, tools, costs", body["focus"][1])
        self.assertEqual(state["_reviews"][KEY]["2"]["job"], 900)

    def test_a_file_that_does_not_fit_is_left_out_and_named(self):
        dae.REVIEW_CHARS = 100
        try:
            self.write("manifest.json", "{}")
            self.write("design-basis.md", "b" * 200)
            self.write("design/model.json", "m")
            jobs = [job(1, "basis"), job(2, "model")]
            dae.ask_review(KEY, jobs[-1], jobs, {}, False)
        finally:
            dae.REVIEW_CHARS = 150_000
        body = self.posts[0][1]
        self.assertNotIn("design-basis.md", body["files"])
        self.assertIn("left out of 'files' for size: design-basis.md", body["focus"][-1])

    def test_when_every_stage_is_drafted_the_whole_pack_is_reviewed(self):
        self.write("manifest.json", "{}")
        jobs = [job(n + 1, s) for n, s in enumerate(dae.STAGES)]
        dae.ask_review(KEY, jobs[-1], jobs, {}, False)
        self.assertIn("every stage is now drafted: this is the final check of the whole pack", self.posts[0][1]["focus"][0])
        self.assertEqual(self.posts[0][1]["worker"], "mistral-review")

    def test_a_stage_review_goes_to_mistral_unless_the_file_says_qwen(self):
        self.write("manifest.json", "{}")
        jobs, state = [job(1, "basis")], {}
        dae.ask_review(KEY, jobs[-1], jobs, state, False)
        self.assertEqual(self.posts[0][1]["worker"], "mistral-review")
        self.assertEqual(state["_reviews"][KEY]["1"]["worker"], "mistral-review")
        open(os.path.join(os.path.dirname(dae.STATE), "review-on-qwen"), "w").close()
        dae.ask_review(KEY, jobs[-1], jobs, {}, False)
        self.assertEqual(self.posts[1][1]["worker"], "unassigned")

    def test_a_request_refused_twice_is_given_up_so_the_pack_goes_on(self):
        self.write("manifest.json", "{}")
        self.answer = (409, {"detail": "pack-review jobs are paused"})
        jobs, state = [job(1, "basis")], {}
        self.assertIn("could not be requested", dae.ask_review(KEY, jobs[-1], jobs, state, False))
        self.assertNotIn("1", state.get("_reviews", {}).get(KEY, {}))
        dae.ask_review(KEY, jobs[-1], jobs, state, False)
        self.assertIsNone(state["_reviews"][KEY]["1"]["job"])

    def test_a_dry_run_asks_nothing(self):
        self.write("manifest.json", "{}")
        jobs = [job(1, "basis")]
        dae.ask_review(KEY, jobs[-1], jobs, {}, True)
        self.assertEqual(self.posts, [])


class HandOff(Base):
    def go(self, jobs, state, reviews=None, dry=False):
        self.write("manifest.json", "{}")
        dae.hand_off({KEY: jobs}, reviews or {}, state, dry)

    def test_a_returned_draft_is_sent_for_review_and_the_record_says_so(self):
        jobs = [job(1, "basis")]
        state = self.state(jobs)
        self.go(jobs, state)
        self.assertEqual(len(self.posts), 1)
        self.assertIn("**Status: the basis stage (draft job 1) is drafted; its review by Mistral in the daily review "
                      "window is queued.**", dae.read_review(KEY))
        self.assertFalse(any("draft_job.py" in " ".join(c) for c in self.calls))

    def test_a_returned_review_is_recorded_and_the_next_stage_queued(self):
        jobs = [job(1, "basis")]
        state = self.state(jobs, {"1": {"job": 900, "stage": "basis"}})
        self.stored = [{"id": 7, "job_id": 900, "recommendation": "approve", "summary": "Sound.", "findings": [],
                        "unchecked": [], "created_at": "2026-12-27T01:02:03"}]
        self.go(jobs, state, {900: "completed"})
        text = dae.read_review(KEY)
        self.assertIn("### Basis stage, as returned by draft job 1: pack review 7", text)
        self.assertIn("pack review 7: approve); the model stage is being drafted.**", text)
        queued = [c for c in self.calls if any("draft_job.py" in a for a in c)]
        self.assertEqual(len(queued), 1)
        self.assertEqual(queued[0][queued[0].index("--stage") + 1], "model")
        self.assertNotIn("--redraft", queued[0])
        self.assertIn("Sound.", self.findings)
        self.assertEqual(self.posts, [])
        self.assertTrue(any("export_draft.py" in " ".join(c) for c in self.calls))  # the manifest counts the record

    def test_the_hold_file_stops_every_request_but_reviews_are_still_recorded(self):
        open(os.path.join(os.path.dirname(dae.STATE), "hold"), "w").close()
        jobs = [job(1, "basis")]
        state = self.state(jobs, {"1": {"job": 900, "stage": "basis"}})
        self.stored = [{"id": 7, "job_id": 900, "recommendation": "approve", "summary": "Sound.", "findings": [],
                        "unchecked": [], "created_at": "2026-12-27"}]
        self.go(jobs, state, {900: "completed"})
        self.assertIn("pack review 7", dae.read_review(KEY))
        self.assertFalse(any("draft_job.py" in " ".join(c) for c in self.calls))
        self.assertEqual(self.posts, [])

    def test_a_dry_run_writes_and_asks_nothing(self):
        jobs = [job(1, "basis")]
        self.go(jobs, self.state(jobs), dry=True)
        self.assertEqual(self.posts, [])
        self.assertFalse(os.path.exists(os.path.join(self.folder, "engineering", "review.md")))

    def test_a_job_that_cannot_be_queued_is_said_in_the_status(self):
        jobs = [job(1, "basis")]
        state = self.state(jobs, self.reviewed(1, "basis"))
        run = dae.run

        def failing(*argv, check=True):
            r = run(*argv, check=check)
            if any("draft_job.py" in a for a in argv):
                r.returncode, r.stdout = 1, "sizes: total 170000 limit 150000"
            return r
        dae.run = failing
        self.go(jobs, state)
        self.assertIn("**Status: held for the maintainer: the model job could not be queued:", dae.read_review(KEY))


class Export(Base):
    def setUp(self):
        super().setUp()
        self.export = (0, "AC-BP-XX/A: 3 files; blockers 0\nok   revision.files\n")
        run = dae.run

        def exporting(*argv, check=True):
            r = run(*argv, check=check)
            if any("export_draft.py" in a for a in argv):
                r.returncode, r.stdout = self.export
            return r
        dae.run = exporting

    def git(self, word):
        return [c for c in self.calls if c[:1] == ["git"] and word in c]

    def test_a_draft_whose_pack_check_fails_is_still_published_and_the_check_becomes_a_finding(self):
        self.export = (1, "job 1 basis: 2 files; gaps 0\nx: 3 files; blockers 2\nok   revision.files   fine\n"
                          "FAIL citations.resolve          design-basis.md cites AC-BP-ZZ revision C, which is not in packs/\n")
        jobs, state = [job(1, "basis")], {}
        dae.export({KEY: jobs}, state, False)
        self.assertEqual(state[KEY], [1])
        self.assertEqual(state["_checks"][KEY]["job"], 1)
        self.assertIn("FAIL citations.resolve design-basis.md cites AC-BP-ZZ revision C", state["_checks"][KEY]["failing"][0])
        self.assertTrue(self.git("add"))
        carried = dae.failing_checks(KEY, state)
        self.assertIn("PACK CHECK that fails on the exported draft", carried[0])
        state["_reviews"] = {KEY: self.reviewed(1, "basis")}
        p = dae.next_job(KEY, jobs, state, {900: "completed"})
        self.assertIn(carried[0], p["findings"])
        self.write("manifest.json", "{}")
        dae.ask_review(KEY, jobs[-1], jobs, {"_checks": state["_checks"]}, False)
        self.assertIn("FAIL citations.resolve", self.posts[0][1]["check_report"])
        # the next export that passes clears it
        self.export = (0, "x: 3 files; blockers 0\n")
        jobs.append(job(2, "basis"))
        dae.export({KEY: jobs}, state, False)
        self.assertNotIn(KEY, state["_checks"])

    def test_an_export_that_fails_outright_commits_nothing_and_is_counted(self):
        self.export = (1, "")
        jobs, state = [job(1, "basis"), job(2, "model")], {KEY: [1]}
        for n in (1, 2):
            dae.export({KEY: jobs}, state, False)
            self.assertEqual(state["_export_failed"][KEY]["runs"], n)
        self.assertEqual(state[KEY], [1])
        self.assertFalse(self.git("commit"))
        self.assertTrue(self.git("checkout") and self.git("clean"))
        self.export = (0, "x: 3 files; blockers 0\n")
        dae.export({KEY: jobs}, state, False)
        self.assertEqual(state[KEY], [1, 2])
        self.assertNotIn(KEY, state["_export_failed"])

    def test_two_hours_of_failed_exports_are_said_in_the_packs_status_once(self):
        jobs = [job(1, "basis"), job(2, "model")]
        state = {KEY: [1], "_export_failed": {KEY: {"job": 2, "detail": "no design ac-bp-xx in the graph",
                                                     "runs": dae.STALE_RUNS - 1}}}
        self.write("manifest.json", "{}")
        dae.hand_off({KEY: jobs}, {}, state, False)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "engineering", "review.md")))
        state["_export_failed"][KEY]["runs"] = dae.STALE_RUNS
        dae.hand_off({KEY: jobs}, {}, state, False)
        text = dae.read_review(KEY)
        self.assertIn("**Status: held for the maintainer: draft job 2 has returned and cannot be exported: "
                      "no design ac-bp-xx in the graph.**", text)
        exports = [c for c in self.calls if any("export_draft.py" in a for a in c)]
        self.assertEqual(exports[-1][exports[-1].index("--jobs") + 1:], ["1"])  # over what is exported, not the new job
        self.assertTrue(state["_export_failed"][KEY]["said"])
        n = len(self.calls)
        dae.hand_off({KEY: jobs}, {}, state, False)
        self.assertEqual(len(self.calls), n)
        self.assertEqual(self.posts, [])

    def test_a_record_whose_export_fails_outright_is_not_committed(self):
        self.export = (1, "Traceback")
        self.assertFalse(dae.edit_review(KEY, [job(1, "basis")], "# Review record\n", "status"))
        self.assertFalse(self.git("commit"))
        self.assertTrue(self.git("checkout"))

    def test_a_pack_revision_a_reviewer_names_that_is_not_in_packs_is_not_a_citation(self):
        text = dae.plain("As AC-BP-XX revision A does; unlike AC-BP-ZZ revision C, and AC-BP-XX, AC-BP-ZZ revision A; "
                         "see packs/AC-BP-XX/A and packs/AC-BP-ZZ/C.")
        self.assertIn("AC-BP-XX revision A does", text)
        self.assertIn("AC-BP-ZZ rev. C", text)
        self.assertIn("AC-BP-XX, AC-BP-ZZ rev. A", text)
        self.assertIn("packs/AC-BP-XX/A", text)
        self.assertIn("packs / AC-BP-ZZ/C", text)
        self.assertIsNone(dae.CITE.search(text.replace("AC-BP-XX revision A", "")))

    def test_a_link_in_a_reviewers_words_is_not_a_link_in_the_record(self):
        entry = self.reviewed(1, "basis", "approve", [finding("note", "design-basis.md", "see [the table](../x.md)")])["1"]
        entry["summary"] = "Good, see [this](http://example.org/x)."
        text = dae.section_of("1", entry)
        self.assertNotIn("](", text)
        self.assertIn("[the table] (../x.md)", text)


    def test_a_record_that_cannot_be_written_is_written_by_the_next_run(self):
        self.write("manifest.json", "{}")
        jobs = [job(1, "basis")]
        state = {KEY: [1], "_reviews": {KEY: {"1": {"job": 900, "stage": "basis"}}}}
        self.stored = [{"id": 7, "job_id": 900, "recommendation": "approve", "summary": "Sound.", "findings": [],
                        "unchecked": [], "created_at": "2026-12-27"}]
        self.export = (1, "Traceback")
        dae.hand_off({KEY: jobs}, {900: "completed"}, state, False)
        self.assertNotIn("review", state["_reviews"][KEY]["1"])
        self.assertIn("Sound.", self.findings)  # the next stage is queued with the review all the same
        self.export = (0, "x: 3 files; blockers 0\n")
        jobs.append(job(2, "model", "running"))
        dae.hand_off({KEY: jobs}, {900: "completed"}, state, False)
        self.assertEqual(state["_reviews"][KEY]["1"]["review"], 7)
        self.assertIn("pack review 7", dae.read_review(KEY))
        self.assertEqual(len([c for c in self.calls if any("draft_job.py" in a for a in c)]), 1)


class Retry(Base):
    def test_a_stage_whose_job_failed_is_asked_again_as_a_new_attempt(self):
        jobs = [job(1, "basis"), job(2, "model", "failed")]
        p = dae.next_job(KEY, jobs, self.state(jobs, self.reviewed(1, "basis")), {900: "completed"})
        self.assertEqual((p["draft"], p["attempt"]), ("model", 2))
        self.assertIsNone(dae.queue_draft(KEY, p, False))
        focus = [c[n + 1] for c in self.calls for n, a in enumerate(c) if a == "--focus"]
        self.assertIn("attempt 2: the earlier job of this request ended without a result", focus)
        first = dae.next_job(KEY, jobs[:1], self.state(jobs[:1], self.reviewed(1, "basis")), {900: "completed"})
        self.assertEqual(first["attempt"], 1)

    def test_a_request_the_api_already_holds_and_is_not_running_is_a_problem_not_a_success(self):
        jobs = [job(1, "basis")]
        p = dae.next_job(KEY, jobs, self.state(jobs, self.reviewed(1, "basis")), {900: "completed"})
        run = dae.run

        def answer(status):
            def held(*argv, check=True):
                r = run(*argv, check=check)
                if any("draft_job.py" in a for a in argv):
                    r.stdout = 'sizes: x\n200 {"queued": false, "job": {"id": 77, "status": "%s"}}\n' % status
                return r
            return held
        dae.run = answer("failed")
        self.assertIn("already holds this request as job 77 (failed)", dae.queue_draft(KEY, p, False))
        dae.run = answer("running")
        self.assertIsNone(dae.queue_draft(KEY, p, False))

    def test_a_pack_whose_first_job_failed_is_started_once_more_then_given_up(self):
        jobs = [job(5, "basis", "failed")]
        state = {"_started": {"ac-bp-xx": {"pack": "AC-BP-XX", "licence": "share-alike"}}}
        p = dae.next_job(KEY, jobs, state, {})
        self.assertEqual((p["draft"], p["attempt"], p["redraft"]), ("basis", 2, None))
        self.assertIn("'share-alike'", p["focus"][1])
        self.assertEqual(dae.hand_off({KEY: jobs}, {}, state, False), set())
        queued = [c for c in self.calls if any("draft_job.py" in a for a in c)]
        self.assertEqual(queued[0][queued[0].index("--stage") + 1], "basis")
        self.assertIn("attempt 2: the earlier job of this request ended without a result", queued[0])
        jobs.append(job(6, "basis", "failed"))
        self.assertIn("given up", dae.next_job(KEY, jobs, state, {})["hold"])
        self.assertEqual(dae.hand_off({KEY: jobs}, {}, state, False), {KEY})
        self.assertIsNone(dae.next_job(KEY, [job(5, "basis", "running")], state, {}))

    def test_a_job_that_cannot_be_queued_rests_the_pack_and_is_tried_again_without_a_second_commit(self):
        self.write("manifest.json", "{}")
        jobs = [job(1, "basis")]
        state = self.state(jobs, self.reviewed(1, "basis"))
        run = dae.run

        def failing(*argv, check=True):
            r = run(*argv, check=check)
            if any("draft_job.py" in a for a in argv):
                r.returncode, r.stdout = 1, "sizes: total 170000 limit 150000"
            return r
        dae.run = failing
        self.assertEqual(dae.hand_off({KEY: jobs}, {900: "completed"}, state, False), {KEY})
        text = dae.read_review(KEY)
        self.assertIn("held for the maintainer: the model job could not be queued", text)
        self.assertNotIn("is being drafted", text)
        exports = len([c for c in self.calls if any("export_draft.py" in a for a in c)])
        dae.hand_off({KEY: jobs}, {900: "completed"}, state, False)
        self.assertEqual(len([c for c in self.calls if any("export_draft.py" in a for a in c)]), exports)
        self.assertEqual(len([c for c in self.calls if any("draft_job.py" in a for a in c)]), 2)

    def test_a_pack_that_is_held_or_finished_rests_and_one_in_hand_does_not(self):
        self.write("manifest.json", "{}")
        done = [job(n + 1, s) for n, s in enumerate(dae.STAGES)]
        state = self.state(done, self.reviewed(12, "readme"))
        state["AC-BP-YY/A"] = [1]
        resting = dae.hand_off({KEY: done, "AC-BP-YY/A": [job(1, "basis", pack="AC-BP-YY"), job(2, "model", "running", pack="AC-BP-YY")]},
                               {900: "completed"}, state, True)
        self.assertEqual(resting, {KEY})


class Status(Base):
    def log(self, text):
        dae.PUBLISH_LOG = os.path.join(self.tmp.name, "publish-stage.log")
        with open(dae.PUBLISH_LOG, "w") as f:
            f.write(text)

    def test_how_the_last_publish_ended_is_read_from_its_log(self):
        dae.PUBLISH_LOG = os.path.join(self.tmp.name, "absent.log")
        self.assertIsNone(dae.last_publish())
        self.log("== 2026-12-26T00:15:24Z\nAC-BP-TC/A: draft of ac-bp-tc\nDONE 2026-12-26T00:18:13Z\n"
                 "== 2026-12-26T00:30:24Z\nnothing new: production is at 69ceea3\n")
        self.assertEqual(dae.last_publish(), {"at": "2026-12-26T00:30:24Z", "ok": True, "text": "published"})
        self.log("== 2026-12-25T23:40:44Z\nDONE x\n== 2026-12-25T23:55:24Z\nAC-BP-TC/A: draft of ac-bp-tc\n"
                 "== The site, built with these drafts before production moves\n"
                 "the site does not build with these drafts; production stays at e80267a:\n"
                 "ac-publish: refused: private text in the site\n")
        p = dae.last_publish()
        self.assertEqual((p["at"], p["ok"]), ("2026-12-25T23:55:24Z", False))
        self.assertIn("production stays at e80267a", p["text"])
        self.log("== 2026-12-25T23:55:24Z\nAC-BP-TC/A: draft of ac-bp-tc\nSTOPPED at line 61 (exit 1)\n")
        self.assertEqual(dae.last_publish()["text"], "STOPPED at line 61 (exit 1)")

    def test_the_status_file_says_where_each_pack_stands(self):
        self.log("== 2026-12-26T00:30:24Z\nnothing new: production is at 69ceea3\n")
        packs = os.path.join(self.tmp.name, "packs")

        def pack(code, status, release="draft"):
            folder = os.path.join(packs, "AC-BP-" + code, "A")
            os.makedirs(os.path.join(folder, "engineering"), exist_ok=True)
            with open(os.path.join(folder, "manifest.json"), "w") as f:
                json.dump({"status": {"release": release}}, f)
            with open(os.path.join(folder, "engineering", "review.md"), "w") as f:
                f.write(dae.with_status(dae.NOT_REVIEWED, status))
            return "AC-BP-%s/A" % code
        keys = [pack("HA", "held for the maintainer: the basis stage has been drafted 3 times."),
                pack("FA", "every stage is drafted; reviewed. Release is the maintainer's decision."),
                pack("DA", "the model stage (draft job 2) is drafted; its review by AC's worker is queued."),
                pack("RA", "every stage is drafted; reviewed.", release="released"),
                pack("EA", "the model stage is being drafted."), "AC-BP-NA/A", "AC-BP-GA/A"]
        dae.write_status({k: [] for k in keys}, {keys[0], keys[1], keys[4], "AC-BP-GA/A"})
        with open(os.path.join(os.path.dirname(dae.STATE), "status.json")) as f:
            doc = json.load(f)
        self.assertEqual({k: v["state"] for k, v in doc["packs"].items()},
                         {"AC-BP-HA/A": "held", "AC-BP-FA/A": "finished", "AC-BP-DA/A": "in development",
                          "AC-BP-RA/A": "released", "AC-BP-EA/A": "held", "AC-BP-NA/A": "in development",
                          "AC-BP-GA/A": "held"})
        self.assertEqual(doc["packs"]["AC-BP-HA/A"]["status"],
                         "held for the maintainer: the basis stage has been drafted 3 times.")
        self.assertEqual(doc["packs"]["AC-BP-GA/A"]["status"], "its first job ended with nothing")
        self.assertEqual(doc["publish"]["ok"], True)
        self.assertLess(abs(doc["at"] - __import__("time").time()), 60)


def tech(code, capability, level, **kw):
    return dict({"code": code, "kind": "technology", "status": "approved", "capability": capability,
                 "primary_capability": capability, "evidence_maturity": {"level": level}, "name": code}, **kw)


def design(code, technology, level=1, **kw):
    return dict({"code": code, "kind": "design", "status": "approved", "pathway": "fabricate", "licence_class": "open",
                 "technology": technology, "primary_capability": None, "capability": None, "project_id": 9,
                 "evidence_maturity": {"level": level}, "name": "The %s thing" % code.replace("-", " ")}, **kw)


class StartBase(Base):
    def setUp(self):
        super().setUp()
        caps = {"t-food": "food-cap", "t-ws": "ws-woodworking", "t-low": "food-cap", "t-sc": "food-cap", "t-dom": "dom-cap",
                "t-taken": "ws-woodworking", "t-ac": "ws-woodworking"}
        designs = [design("d-food-a", "t-food", 0), design("d-food-b", "t-food", 4, licence_class="share-alike"),
                   design("d-ws", "t-ws"), design("d-nc", "t-ws", licence_class="non-commercial"),
                   design("d-unknown", "t-ws", licence_class="unknown"), design("d-buy", "t-ws", pathway="purchase"),
                   design("d-cand", "t-ws", status="candidate"), design("d-low", "t-low"), design("d-sc", "t-sc"),
                   design("d-scd", "t-ws", safety_critical=True), design("d-dom", "t-dom"), design("d-taken", "t-taken"),
                   design("d-sibling", "t-taken"), design("ac-bp-zz", "t-ac", status="candidate"),
                   design("d-ac-sibling", "t-ac")]
        for d in designs:
            d["primary_capability"] = caps[d["technology"]]
        self.doc = {
            "categories": [{"name": "Food", "layer": 1, "track": "need"}, {"name": "Workshop", "layer": 4, "track": "need"},
                           {"name": "Domain", "layer": 1, "track": "domain"}],
            "links": [{"capability": "food-cap", "category": "Food"}, {"capability": "ws-woodworking", "category": "Workshop"},
                      {"capability": "ws-woodworking", "category": "Domain"}, {"capability": "dom-cap", "category": "Domain"}],
            "capabilities": [{"code": c, "status": "approved"} for c in ("food-cap", "ws-woodworking", "dom-cap")],
            "implementations": [tech("t-food", "food-cap", 3), tech("t-ws", "ws-woodworking", 4), tech("t-low", "food-cap", 2),
                                tech("t-sc", "food-cap", 4, safety_critical=True), tech("t-dom", "dom-cap", 4),
                                tech("t-taken", "ws-woodworking", 4), tech("t-ac", "ws-woodworking", 4)] + designs}
        dae.get = lambda path: self.doc if path.startswith("/graph/export") else self.stored

    def revisions(self, n, design_code="d-taken"):
        return {"AC-BP-%s/A" % c: [job(1, "basis", "running", pack="AC-BP-%s" % c, design=design_code)] for c in "QRSTUVWXY"[:n]}

    def queued(self):
        return [c for c in self.calls if any("draft_job.py" in a for a in c)]


class Start(StartBase):
    def test_the_designs_that_are_ready_best_first(self):
        # the woodworking workshop comes before food production, which serves a more basic need
        ready = dae.ready_designs(self.doc, {"d-taken"})
        self.assertEqual([d["code"] for d, _ in ready], ["d-ws", "d-food-b", "d-food-a"])
        self.assertEqual(ready[1][1]["code"], "t-food")
        self.assertEqual([d["code"] for d, _ in dae.ready_designs(self.doc, {"d-taken", "d-food-b"})], ["d-ws"])
        self.assertEqual([d["code"] for d, _ in dae.ready_designs(self.doc, {"d-taken"}, {"d-food-b"})], ["d-ws", "d-food-a"])

    def test_the_productive_systems_of_section_12_3_in_order(self):
        codes = ["ws-woodworking", "timber-drying", "food-aquaculture", "food-harvesting", "ws-machining", "water-supply"]
        self.assertEqual([dae.system_of(c) for c in codes], [0, 1, 2, 3, 4, 5])

    def test_a_pack_id_is_two_letters_from_the_name_that_no_pack_has(self):
        self.assertEqual(dae.new_pack_id("ESP32 greenhouse tower (ZanzyTHEbar)", set()), "AC-BP-EG")
        self.assertEqual(dae.new_pack_id("ESP32 greenhouse tower (ZanzyTHEbar)", {"AC-BP-EG"}), "AC-BP-ET")
        self.assertEqual(dae.new_pack_id("L'Atelier Paysan open designs", set()), "AC-BP-AP")
        self.assertEqual(dae.new_pack_id("Pump", {"AC-BP-PU"}), "AC-BP-PM")
        self.assertEqual(dae.new_pack_id("7", set()), "AC-BP-AA")

    def test_nothing_is_started_while_every_place_is_taken(self):
        dae.start_packs(self.revisions(dae.MAX_PACKS), set(), {}, False)
        self.assertEqual(self.queued(), [])

    def test_a_free_place_starts_the_best_ready_design_one_a_run(self):
        revisions, state = self.revisions(3), {}
        os.makedirs(os.path.join(self.tmp.name, "packs", "AC-BP-PB", "B"))
        with open(os.path.join(self.tmp.name, "packs", "AC-BP-PB", "B", "manifest.json"), "w") as f:
            json.dump({"graph": {"design": "d-ws"}}, f)
        dae.start_packs(revisions, {"AC-BP-Q/A"}, state, False)
        q = self.queued()
        self.assertEqual(len(q), 1)
        arg = lambda name: q[0][q[0].index(name) + 1]
        self.assertEqual((arg("--stage"), arg("--design"), arg("--revision"), arg("--hazard"), arg("--project")),
                         ("basis", "d-food-b", "A", "moderate", "9"))
        self.assertEqual(arg("--pack"), "AC-BP-TF")  # "The d food b thing": the words of more than one letter
        self.assertEqual(arg("--title"), "The d food b thing")
        self.assertNotIn("--redraft", q[0])
        self.assertNotIn("--findings", q[0])
        self.assertTrue(any("'share-alike'" in a for a in q[0]))
        self.assertEqual(state["_started"]["d-food-b"], {"pack": "AC-BP-TF", "licence": "share-alike", "technology": "t-food"})
        # the next run, the new pack's job is in hand and its design is taken; a pack in packs/ takes d-ws
        revisions["AC-BP-TF/A"] = [job(2, "basis", "running", pack="AC-BP-TF", design="d-food-b")]
        dae.start_packs(revisions, {"AC-BP-Q/A"}, state, False)
        self.assertEqual(len(self.queued()), 1)
        dae.start_packs(revisions, {"AC-BP-Q/A", "AC-BP-R/A"}, state, False)
        self.assertEqual(len(self.queued()), 1)  # t-food is realised by the new pack; d-ws has a pack: nothing is ready

    def test_the_skip_file_and_the_hold_file_are_respected(self):
        folder = os.path.dirname(dae.STATE)
        with open(os.path.join(folder, "skip"), "w") as f:
            f.write("d-food-b  # not this one\n\nd-food-a\n")
        dae.start_packs(self.revisions(1), set(), {}, False)
        self.assertEqual(self.queued()[0][self.queued()[0].index("--design") + 1], "d-ws")
        open(os.path.join(folder, "hold"), "w").close()
        dae.start_packs(self.revisions(1), set(), {}, False)
        self.assertEqual(len(self.queued()), 1)

    def test_a_design_whose_first_job_cannot_be_queued_is_passed_over_and_tried_twice_in_all(self):
        run = dae.run

        def failing(*argv, check=True):
            r = run(*argv, check=check)
            if any("draft_job.py" in a for a in argv) and "d-ws" in argv:
                r.returncode, r.stdout = 1, "sizes: total 170000 limit 150000"
            return r
        dae.run = failing
        state = {}
        dae.start_packs(self.revisions(1), set(), state, False)
        self.assertEqual(state["_start_failed"], {"d-ws": 1})
        self.assertEqual(list(state["_started"]), ["d-food-b"])  # the next design, in the same run
        with open(os.path.join(os.path.dirname(dae.STATE), "skip"), "w") as f:
            f.write("d-food-a\nd-food-b\n")
        state = {"_start_failed": {"d-ws": 1}}
        dae.start_packs(self.revisions(1), set(), state, False)
        self.assertEqual(state["_start_failed"], {"d-ws": 2})
        n = len(self.queued())
        dae.start_packs(self.revisions(1), set(), state, False)
        self.assertEqual(len(self.queued()), n)  # twice in all
        self.assertEqual(state.get("_started"), {})

    def test_a_dry_run_starts_nothing(self):
        state = {}
        dae.start_packs(self.revisions(1), set(), state, True)
        self.assertIn("--dry-run", self.queued()[0])
        self.assertEqual(state.get("_started"), {})


class Backlog(StartBase):
    """The ten packs of section 18 come first."""
    def setUp(self):
        super().setUp()
        self.doc["implementations"].append(design("ac-bp-ch", "t-ac", status="candidate", safety_critical=True,
                                                  project_id=None, name="Mobile chicken house:  floorless"))
        self.reviews = {"AC-BP-CH": [{"id": 13, "recommendation": "revise", "created_at": "2026-12-17T15:26:00",
                                      "findings": [finding("major", "design-basis.md", "the usable area is wrong")],
                                      "unchecked": ["the end wall model"]},
                                     {"id": 9, "recommendation": "approve", "findings": []}],
                        "AC-BP-DR": [{"id": 10, "recommendation": "approve", "findings": []}]}

        def get(path):
            if path.startswith("/graph/export"):
                return self.doc
            if path.startswith("/packs/reviews?pack_id="):
                return self.reviews.get(path.split("=")[1].split("&")[0], [])
            return self.stored
        dae.get = get
        for code, release in (("CH", "draft"), ("WB", "released"), ("DR", "draft"), ("SH", "draft")):
            folder = os.path.join(self.tmp.name, "packs", "AC-BP-" + code, "B")
            os.makedirs(folder)
            with open(os.path.join(folder, "manifest.json"), "w") as f:
                json.dump({"status": {"release": release}}, f)
        os.makedirs(os.path.join(self.tmp.name, "packs", "AC-BP-CH", "A"))  # an older revision with no manifest
        self.mv = {"AC-BP-MV/A": [job(1, "basis", "running", pack="AC-BP-MV", design="ac-bp-mv")]}
        self.hs = {"AC-BP-HS/A": [job(2, "basis", pack="AC-BP-HS", design="ac-bp-hs")]}

    def test_where_each_pack_stands(self):
        state = dae.backlog_state(dict(self.mv, **self.hs), {"AC-BP-HS/A"})
        got = {p[6:]: (what, where) for p, what, where, _ in state}
        self.assertEqual(got, {"WB": ("released", "AC-BP-WB/B"), "PB": ("absent", ""), "SH": ("unreviewed", "AC-BP-SH/B"),
                               "ST": ("absent", ""), "DR": ("approved", "AC-BP-DR/B"),
                               "MV": ("in development", "AC-BP-MV/A"), "TC": ("absent", ""), "HS": ("rests", "AC-BP-HS/A"),
                               "HP": ("absent", ""), "CH": ("revise", "AC-BP-CH/B")})
        self.assertEqual([p for p, *_ in state], list(dae.BACKLOG))
        self.assertEqual(next(r for p, _, _, r in state if p == "AC-BP-CH")["id"], 13)  # the newest review

    def test_a_backlog_pack_whose_review_asks_for_changes_gets_its_next_revision_first(self):
        state = {}
        dae.start_packs({}, set(), state, False, dae.backlog_state({}, set()))
        q = self.queued()
        self.assertEqual(len(q), 1)
        arg = lambda name: q[0][q[0].index(name) + 1]
        self.assertEqual((arg("--pack"), arg("--revision"), arg("--stage"), arg("--design"), arg("--template"),
                          arg("--hazard"), arg("--title")),
                         ("AC-BP-CH", "C", "basis", "ac-bp-ch", "AC-BP-CH/B", "high", "Mobile chicken house: floorless"))
        self.assertNotIn("--project", q[0])
        self.assertIn("the usable area is wrong", self.findings)
        self.assertIn("UNCHECKED by that review: the end wall model", self.findings)
        self.assertTrue(any("a new revision of an existing pack" in a for a in q[0]))
        self.assertTrue(any("pack review 13 of revision B (2026-12-17)" in a for a in q[0]))
        self.assertEqual(state["_started"]["ac-bp-ch"]["template"], "AC-BP-CH/B")
        # the next run, before its job is listed: not started twice; the place kept for new work starts one
        dae.start_packs({}, set(), state, False, dae.backlog_state({}, set()))
        self.assertEqual(len(self.queued()), 2)
        self.assertIn(self.queued()[1][self.queued()[1].index("--design") + 1], {"d-ws", "d-sibling"})

    def test_a_backlog_pack_in_development_does_not_hold_back_new_packs(self):
        self.reviews["AC-BP-CH"][0]["recommendation"] = "approve"
        dae.start_packs(self.mv, set(), {}, False, dae.backlog_state(self.mv, set()))
        self.assertIn(self.queued()[0][self.queued()[0].index("--design") + 1], {"d-ws", "d-sibling"})  # woodworking

    def test_backlog_revisions_leave_one_place_for_new_work(self):
        self.addCleanup(setattr, dae, "MAX_PACKS", dae.MAX_PACKS)
        dae.MAX_PACKS = 3  # two backlog revisions fill the backlog's share of three places
        busy = dict(self.mv, **{"AC-BP-TC/A": [job(3, "basis", "running", pack="AC-BP-TC", design="ac-bp-tc")]})
        state = {}
        dae.start_packs(busy, set(), state, False, dae.backlog_state(busy, set()))
        q = self.queued()
        self.assertEqual(len(q), 1)
        self.assertNotEqual(q[0][q[0].index("--pack") + 1], "AC-BP-CH")  # CH's next revision waits
        self.assertNotIn("ac-bp-ch", state["_started"])
        # with one backlog revision in development, CH's next revision takes a place
        dae.start_packs(self.mv, set(), {}, False, dae.backlog_state(self.mv, set()))
        self.assertEqual(self.queued()[1][self.queued()[1].index("--pack") + 1], "AC-BP-CH")

    def test_a_backlog_revision_that_cannot_be_queued_twice_does_not_hold_back_new_packs(self):
        state = {"_start_failed": {"ac-bp-ch": 2}}
        dae.start_packs({}, set(), state, False, dae.backlog_state({}, set()))
        self.assertIn(self.queued()[0][self.queued()[0].index("--design") + 1], {"d-ws", "d-sibling"})

    def test_every_stage_of_the_new_revision_is_drafted_from_the_packs_own_last_revision(self):
        key = "AC-BP-CH/C"
        jobs = [job(1, "basis", pack="AC-BP-CH", revision="C", design="ac-bp-ch")]
        state = {key: [1], "_reviews": {key: self.reviewed(1, "basis")},
                 "_started": {"ac-bp-ch": {"pack": "AC-BP-CH", "template": "AC-BP-CH/B"}}}
        p = dae.next_job(key, jobs, state, {900: "completed"})
        self.assertEqual((p["draft"], p["template"]), ("model", "AC-BP-CH/B"))
        dae.queue_draft(key, p, False)
        self.assertEqual(self.calls[-1][self.calls[-1].index("--template") + 1], "AC-BP-CH/B")
        p = dae.next_job(KEY, [job(1, "basis")], self.state([job(1, "basis")], self.reviewed(1, "basis")), {900: "completed"})
        self.assertEqual(p["template"], dae.TEMPLATE)

    def test_a_backlog_pack_reviewed_approve_waits_for_the_maintainer_on_the_console(self):
        dae.PUBLISH_LOG = os.path.join(self.tmp.name, "absent.log")
        dae.write_status({}, set(), dae.backlog_state({}, set()))
        with open(os.path.join(os.path.dirname(dae.STATE), "status.json")) as f:
            packs = json.load(f)["packs"]
        self.assertEqual(packs["AC-BP-DR/B"]["state"], "finished")
        self.assertIn("pack review 10: approve", packs["AC-BP-DR/B"]["status"])
        self.assertEqual(set(packs), {"AC-BP-DR/B"})


class Original(StartBase):
    """Original packs from approved technologies, where no open design is ready (maintainer 2026-12-27)."""
    def setUp(self):
        super().setUp()
        self.doc = {
            "categories": [{"name": "Food", "layer": 1, "track": "need"}, {"name": "Workshop", "layer": 4, "track": "need"}],
            "links": [{"capability": "food-cap", "category": "Food"}, {"capability": "ws-woodworking", "category": "Workshop"},
                      {"capability": "ws-metrology", "category": "Workshop"}],
            "capabilities": [{"code": c, "status": "approved"} for c in ("food-cap", "ws-woodworking", "ws-metrology")]
                            + [{"code": "cand-cap", "status": "candidate"}],
            "dependencies": [{"capability": "a", "requires": "ws-metrology"}, {"capability": "b", "requires": "ws-metrology"}],
            "implementations": [
                tech("t-orig", "ws-woodworking", 4, pathway="fabricate", name="Bench hooks", risk={"class": "low"}),
                tech("t-gauge", "ws-metrology", 4, pathway="fabricate", name="Fixed gauges"),
                tech("t-food2", "food-cap", 4, pathway="fabricate", name="Seed trays"),
                tech("t-nosrc", "ws-woodworking", 4, pathway="fabricate"),
                tech("t-said", "ws-woodworking", 4, pathway="fabricate", description="Benches. No source attached."),
                tech("t-buy", "ws-woodworking", 4, pathway="purchase"),
                tech("t-e2", "ws-woodworking", 2, pathway="fabricate"),
                tech("t-sc2", "ws-woodworking", 4, pathway="fabricate", safety_critical=True),
                tech("t-cand", "ws-woodworking", 4, pathway="fabricate", status="candidate"),
                tech("t-ccap", "cand-cap", 4, pathway="fabricate"),
                tech("t-done", "ws-woodworking", 4, pathway="fabricate"),
                design("ac-bp-dn", "t-done", status="candidate", primary_capability="ws-woodworking")],
            "assessments": [{"subject": c, "source": "s"} for c in
                            ("t-orig", "t-gauge", "t-food2", "t-said", "t-buy", "t-e2", "t-sc2", "t-cand", "t-ccap", "t-done")]}
        self.answer = (200, {"counts": {"implementations_created": 1}, "skipped": []})

    def test_the_technologies_ready_for_an_original_pack_best_first(self):
        # the woodworking workshop's systems first; within it, the capability more others depend on first
        self.assertEqual([t["code"] for t in dae.ready_technologies(self.doc, set())], ["t-gauge", "t-orig", "t-food2"])
        self.assertEqual([t["code"] for t in dae.ready_technologies(self.doc, set(), {"t-gauge"})], ["t-orig", "t-food2"])
        # a design recorded by an original start that was not queued realises nothing yet
        self.assertIn("t-done", [t["code"] for t in dae.ready_technologies(self.doc, set(), set(), {"ac-bp-dn"})])
        self.assertEqual(len(dae.technologies_ready(self.doc)), 6)  # readiness does not ask for sources or packs

    def test_a_ready_open_design_comes_before_an_original_in_its_capability(self):
        self.doc["implementations"].append(design("d-hook", "t-orig", primary_capability="ws-woodworking"))
        work = dae.new_work(self.doc, set())
        self.assertEqual([(k, (d or t)["code"]) for k, d, t in work],
                         [("original", "t-gauge"), ("design", "d-hook"), ("original", "t-food2")])

    def test_a_free_place_records_the_design_and_starts_the_original_pack(self):
        state = {}
        dae.start_packs({}, set(), state, False, ())
        self.assertEqual(len(self.posts), 1)
        path, body = self.posts[0]
        self.assertEqual((path, body["origin"]), ("/graph/updates", "applied-commons"))
        rec = body["implementations"][0]
        self.assertEqual((rec["code"], rec["kind"], rec["technology"], rec["capability"], rec["licence_class"],
                          rec["pathway"], rec["name"]),
                         ("ac-bp-fg", "design", "t-gauge", "ws-metrology", "share-alike", "fabricate",
                          "Fixed gauges (AC original)"))
        q = self.queued()
        self.assertEqual(len(q), 1)
        arg = lambda name: q[0][q[0].index(name) + 1]
        self.assertEqual((arg("--pack"), arg("--revision"), arg("--stage"), arg("--design"), arg("--hazard")),
                         ("AC-BP-FG", "A", "basis", "ac-bp-fg", "moderate"))
        self.assertNotIn("--project", q[0])
        self.assertTrue(any("original Applied Commons design" in a for a in q[0]))
        self.assertTrue(all(len(a) <= 400 for a in dae.original_focus()))
        self.assertEqual(state["_originals"], {"t-gauge": "ac-bp-fg"})
        self.assertTrue(state["_started"]["ac-bp-fg"]["original"])
        # its first job, if it ends with nothing, is queued again with the original's focus
        p = dae.next_job("AC-BP-FG/A", [job(5, "basis", "failed", pack="AC-BP-FG", design="ac-bp-fg")], state, {})
        self.assertIn("original Applied Commons design", p["focus"][0])

    def test_an_original_whose_job_cannot_be_queued_keeps_its_design_record_for_the_next_try(self):
        run = dae.run

        def failing(*argv, check=True):
            r = run(*argv, check=check)
            if any("draft_job.py" in a for a in argv):
                r.returncode, r.stdout = 1, "no design ac-bp-fg in the graph"
            return r
        dae.run = failing
        state = {}
        with open(os.path.join(os.path.dirname(dae.STATE), "skip"), "w") as f:
            f.write("t-orig\nt-food2\n")
        dae.start_packs({}, set(), state, False, ())
        self.assertEqual(state["_start_failed"], {"t-gauge": 1})
        self.assertEqual(state["_originals"], {"t-gauge": "ac-bp-fg"})
        self.doc["implementations"].append(design("ac-bp-fg", "t-gauge", status="candidate", primary_capability="ws-metrology"))
        dae.start_packs({}, set(), state, False, ())
        self.assertEqual(len(self.posts), 1)  # the record is used again, not made twice
        self.assertEqual(state["_start_failed"], {"t-gauge": 2})
        dae.start_packs({}, set(), state, False, ())
        self.assertEqual(len(self.queued()), 2)  # twice in all

    def test_a_design_record_that_is_not_made_starts_nothing_for_it(self):
        self.answer = (200, {"counts": {}, "skipped": ["implementation ac-bp-fg: no"]})
        state = {}
        with open(os.path.join(os.path.dirname(dae.STATE), "skip"), "w") as f:
            f.write("t-orig\nt-food2\n")
        dae.start_packs({}, set(), state, False, ())
        self.assertEqual(self.queued(), [])
        self.assertEqual(state["_start_failed"], {"t-gauge": 1})
        self.assertNotIn("_originals", {k: v for k, v in state.items() if v})

    def test_a_dry_run_records_nothing(self):
        state = {}
        dae.start_packs({}, set(), state, True, ())
        self.assertEqual((self.posts, self.queued(), state.get("_originals") or {}), ([], [], {}))

    def test_the_status_file_says_what_is_ready_and_what_starts_next(self):
        self.stored = [{"id": 1, "job_type": "build-pack", "status": "completed", "completed_at": "2999-01-01T00:00:00+00:00"},
                       {"id": 2, "job_type": "build-pack", "status": "completed", "completed_at": "2020-01-01T00:00:00+00:00"},
                       {"id": 3, "job_type": "pack-review", "status": "completed", "completed_at": "2999-01-01T00:00:00+00:00"}]
        p = dae.pipeline_status(self.doc, self.revisions(1), set(), {})
        self.assertEqual((p["technologies_ready"], p["designs_eligible"], p["originals_eligible"]), (6, 0, 3))
        self.assertEqual(p["next"], ["t-gauge (original)", "t-orig (original)", "t-food2 (original)"])
        self.assertEqual(p["places"], {"in_development": 1, "of": dae.MAX_PACKS, "kept_for_new_work": 1,
                                       "free": dae.MAX_PACKS - 1})
        self.assertEqual((p["drafts_returned_7d"], p["pack_reviews_7d"]), (1, 1))
        dae.PUBLISH_LOG = os.path.join(self.tmp.name, "absent.log")
        dae.write_status({}, set(), (), p)
        with open(os.path.join(os.path.dirname(dae.STATE), "status.json")) as f:
            self.assertEqual(json.load(f)["pipeline"]["originals_eligible"], 3)


class Blocked(Base):
    def test_a_blocked_stage_says_why_and_rests_with_its_own_state(self):
        bad = [finding("blocker", "design-basis.md", "the linkage does not close"),
               finding("major", "design/parameters.json", "no coordinates")]
        asked = {}
        for n in range(1, 5):
            self.outputs[n] = {"files": {"design-basis.md": f"draft {n}"}, "gaps": ["the four-bar link cannot be "
                                                                                     "dimensioned from the reference"]}
            asked.update(self.reviewed(n, "basis", "revise", bad if n != 2 else bad[:1], review=10 + n))
        jobs = [job(i, "basis") for i in range(1, 5)]
        p = dae.next_job(KEY, jobs, self.state(jobs, asked), {900: "completed"})
        self.assertTrue(p["hold"].startswith("blocked: "))
        self.assertIn("its reviews kept finding fault in design-basis.md (4 reviews), design/parameters.json (3 reviews)",
                      p["hold"])
        self.assertIn("its newest draft says: the four-bar link cannot be dimensioned", p["hold"])
        self.write("manifest.json", json.dumps({"status": {"release": "draft"}}))
        self.write("engineering/review.md", dae.with_status(dae.NOT_REVIEWED, p["hold"]))
        dae.PUBLISH_LOG = os.path.join(self.tmp.name, "absent.log")
        dae.write_status({KEY: jobs}, {KEY})
        with open(os.path.join(os.path.dirname(dae.STATE), "status.json")) as f:
            self.assertEqual(json.load(f)["packs"][KEY]["state"], "blocked")


class SmallJobs(NextJob):
    """Smaller jobs, reviews that converge and a final check (maintainer 2026-12-29)."""

    def jobs(self, *stages, start=1):
        return [job(n, s, paths=[dae.STAGE_FILES[s][0]]) for n, s in enumerate(stages, start)]

    def test_the_stages_of_a_group_are_reviewed_together(self):
        jobs = self.jobs("basis", "model", "calculations")
        p = self.plan(jobs, self.reviewed(2, "model"))
        self.assertEqual((p["draft"], p["redraft"]), ("risk", None))
        self.assertIn("reviewed together", p["status"])
        self.assertEqual(self.plan(self.jobs("basis", "model", "calculations", "risk"), self.reviewed(2, "model"))["review"]["id"], 4)

    def test_every_stage_a_review_faults_is_corrected_before_the_next_review(self):
        bad = [finding("major", "materials/bom.csv", "no screws"), finding("major", "materials/prices.csv", "wrong unit")]
        jobs = self.jobs("basis", "model", "calculations", "risk", "materials", "tools", "costs", "economics")
        asked = self.reviewed(8, "economics", "revise", bad)
        self.assertEqual(self.plan(jobs, asked)["draft"], "materials")
        jobs.append(job(9, "materials", paths=["materials/bom.csv"]))
        p = self.plan(jobs, asked)
        self.assertEqual((p["draft"], p["redraft"], p["rejection"]), ("costs", 7, 1))
        jobs.append(job(10, "costs", paths=["materials/prices.csv"]))
        self.assertEqual(self.plan(jobs, asked)["review"]["id"], 10)

    def test_a_new_major_finding_in_a_file_the_correction_did_not_touch_waits_for_the_end(self):
        jobs = [job(1, "basis", paths=["design-basis.md", "sources/sources.md"]),
                job(2, "basis", paths=["design-basis.md", "sources/sources.md"])]
        self.outputs = {1: {"files": {"design-basis.md": "a", "sources/sources.md": "s"}},
                        2: {"files": {"design-basis.md": "b", "sources/sources.md": "s"}}}
        found = [finding("major", "sources/sources.md", "a quote is short"), finding("major", "design-basis.md", "still wrong")]
        asked = dict(self.reviewed(1, "basis", "revise", [finding("major", "design-basis.md", "wrong")]),
                     **self.reviewed(2, "basis", "revise", found, review=8))
        state = self.state(jobs, asked)
        entry = asked["2"]
        entry["late"] = dae.late_findings(state, KEY, "2", entry, jobs)
        self.assertEqual([f["file"] for f in entry["late"]], ["sources/sources.md"])
        p = self.plan(jobs, state=state)
        self.assertEqual(len(p["findings"]), 1)
        self.assertIn("still wrong", p["findings"][0])
        entry["findings"] = found[:1]
        p = self.plan(jobs, state=state)  # nothing else is open: the pack goes on
        self.assertEqual(p["draft"], "model")
        self.assertIn("waits for the final review", p["status"])
        blocker = dict(entry, findings=[finding("blocker", "sources/sources.md", "unsafe")])
        self.assertEqual(dae.late_findings(state, KEY, "2", blocker, jobs), [])

    def test_a_stage_written_from_files_that_changed_in_substance_is_brought_up_to_date(self):
        old = {"design/parameters.json": '{"leg": {"value": 700, "unit": "mm", "source": "a"}, "top": {"value": "oak", "unit": "-", "source": "b"}}'}
        details = {2: {"input": {"earlier": old}, "output": {}}}
        dae.job_detail = lambda i: details.get(i, {"output": {}})
        jobs = self.jobs("basis", "model") + [job(3, "basis")]
        asked = self.reviewed(3, "basis")
        self.write("design/parameters.json", old["design/parameters.json"].replace("700", "720").replace('"a"', '"c"')[:-1]
                   + ', "foot": {"value": 1, "unit": "mm", "source": "d"}}')
        self.assertEqual(self.plan(jobs, asked)["draft"], "calculations")  # numbers and additions flow by themselves
        self.write("design/parameters.json", old["design/parameters.json"].replace("oak", "pine"))
        p = self.plan(jobs, asked)
        self.assertEqual((p["draft"], p["redraft"], p["refresh"]), ("model", 2, True))
        self.assertIn("design/parameters.json", p["findings"][0])
        # It counts as no rejection, and happens at most MAX_REFRESH times.
        details[4] = details[5] = details[2]
        jobs += [job(4, "model"), job(5, "model")]
        state = dict(self.state(jobs, dict(asked, **self.reviewed(2, "model"), **self.reviewed(5, "model"))), _refreshed={KEY: [4, 5]})
        self.assertEqual(self.plan(jobs, state=state)["draft"], "calculations")
        state["_reviews"][KEY]["5"].update(recommendation="revise", findings=[finding("major", "design/model.json", "x")])
        self.assertEqual(self.plan(jobs, state=state)["rejection"], 1)

    def test_the_final_review_gets_one_confirmation_and_then_the_maintainer_decides(self):
        jobs = self.jobs(*dae.STAGES)
        bad = [finding("major", "README.md", "says 3 shelves, the model has 2")]
        asked = self.reviewed(12, "readme", "revise", bad)
        asked["12"]["whole"] = True
        self.assertEqual(self.plan(jobs, asked)["draft"], "readme")
        jobs.append(job(13, "readme"))
        self.assertEqual(self.plan(jobs, asked)["review"]["id"], 13)
        asked.update(self.reviewed(13, "readme", "revise", bad, review=8))
        asked["13"]["whole"] = True
        p = self.plan(jobs, asked)
        self.assertTrue(p["hold"].startswith("held for the maintainer: every stage is drafted"))
        self.assertIn("says 3 shelves", p["hold"])

    def test_a_revision_a_complete_later_one_replaces_is_not_drafted_further(self):
        later = os.path.join(dae.WT, "packs", KEY.split("/")[0], "B")
        os.makedirs(later)
        for pending, found in ((["build"], None), ([], "B")):
            with open(os.path.join(later, "manifest.json"), "w") as f:
                json.dump({"status": {"stages_pending": pending}}, f)
            self.assertEqual(dae.newer_revision(KEY), found)
        self.assertEqual(dae.newer_revision(KEY[:-1] + "B"), None)
        self.assertEqual(dae.hand_off({KEY: [job(1, "basis")]}, {}, {KEY: [1]}, False), {KEY})
        self.assertEqual(self.posts, [])

    def test_a_basis_with_no_existing_design_to_start_from_rests_and_says_so(self):
        self.outputs[1] = {"files": {"sources/sources.md": "searched"}, "gaps": ["No reference design: none with dimensions"]}
        self.assertIn("no existing design to start from", self.plan([job(1, "basis")])["hold"])

    def test_the_final_review_reads_what_was_left_for_it_and_what_code_noticed(self):
        self.write("manifest.json", "{}")
        jobs = self.jobs(*dae.STAGES)
        asked = self.reviewed(1, "basis")
        asked["1"]["late"] = [finding("major", "sources/sources.md", "a quote is short")]
        state = dict(self.state(jobs, asked), _look={KEY: ["README.md: numbers nobody holds: 13 kg"]})
        dae.ask_review(KEY, jobs[-1], jobs, state, False)
        body = self.posts[0][1]
        self.assertIn("LEFT FINDING (major), sources/sources.md", body["check_report"])
        self.assertIn("LOOK README.md: numbers nobody holds: 13 kg", body["check_report"])
        self.assertTrue(all(len(f) <= 400 for f in body["focus"]), [f for f in body["focus"] if len(f) > 400])
        self.assertTrue(state["_reviews"][KEY]["12"]["whole"])

    def test_the_final_review_opens_with_what_code_has_settled(self):
        self.write("manifest.json", "{}")
        jobs, asked = self.jobs(*dae.STAGES), self.reviewed(1, "basis")
        asked["1"]["late"] = [finding("major", "sources/sources.md", "a quote is short")]
        tool = os.path.join(dae.WT, "packs", "review_report.py")
        for code, opens in (("print('DONE BY CODE on it, ' + ' '.join(json.load(sys.stdin)))", True), ("raise SystemExit('broken')", False)):
            with open(tool, "w") as f:
                f.write("import json, sys\n" + code + "\n")
            self.posts.clear()
            dae.ask_review(KEY, jobs[-1], jobs, self.state(jobs, asked), False)
            report = self.posts[0][1]["check_report"]
            self.assertEqual("DONE BY CODE on it, manifest.json" in report, opens)
            self.assertIn("LEFT FINDING (major), sources/sources.md", report)


class Files(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(REPO_JOB), "the drafting worktree is not here")
    def test_the_stage_files_are_those_of_the_repository(self):
        s = importlib.util.spec_from_file_location("draft_job", REPO_JOB)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        self.assertEqual({k: tuple(v) for k, v in m.STAGES.items()},
                         {k: v[:len(m.STAGES[k])] for k, v in dae.STAGE_FILES.items()})
        self.assertEqual([s for g in dae.GROUPS for s in g], list(dae.STAGES))
        self.assertEqual(tuple(m.STAGES), dae.STAGES)

    def test_a_file_goes_to_the_stage_that_writes_it(self):
        self.assertEqual(dae.stage_of("design-basis.md"), "basis")
        self.assertEqual(dae.stage_of("materials/bom.csv"), "materials")
        self.assertEqual(dae.stage_of("design/drawings/AC-BP-XX-01.svg"), "model")
        self.assertEqual(dae.stage_of("./engineering/calculations/calc.py"), "calculations")
        self.assertIsNone(dae.stage_of("manifest.json"))
        self.assertIsNone(dae.stage_of("tools/model.py"))
        self.assertIsNone(dae.stage_of("somewhere/else.md"))


class Articles(Base):
    """The article pilot (2026-12-27): a returned article is exported once, if it passes
    articles/check_articles.py against the live graph."""

    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.tmp.name, "articles"))
        self.path = os.path.join(self.tmp.name, "articles", "t-ws.md")
        self.check = (0, "1 articles, 0 with errors\n")
        run = dae.run

        def checking(*argv, check=True):
            r = run(*argv, check=check)
            if any("check_articles.py" in a for a in argv):
                r.returncode, r.stdout = self.check
            return r
        dae.run = checking

    def jobs(self, *ids, code="t-ws"):
        return {"_jobs": {str(i): {"draft": False, "article": code, "files": True} for i in ids}}

    def commits(self):
        return [c for c in self.calls if c[:1] == ["git"] and "commit" in c]

    def test_a_returned_article_is_written_checked_and_committed_once(self):
        self.outputs[5] = {"article": "TEXT\n"}
        state = self.jobs(5)
        dae.export_articles(state, False)
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "TEXT\n")
        [checked] = [c for c in self.calls if c[:1] == ["python3"]]
        self.assertEqual(checked[-2:], [f"--api={dae.API}", self.path])
        [commit] = self.commits()
        self.assertIn("Article t-ws revision A (job 5)", commit)
        self.assertEqual(commit[-2:], ["--", "articles/t-ws.md"])
        self.assertEqual(state["_articles"], {"t-ws": 5})
        self.calls.clear()
        dae.export_articles(state, False)
        self.assertEqual(self.calls, [])

    def test_an_article_that_fails_its_check_is_removed_and_not_tried_again(self):
        self.outputs[5] = {"article": "TEXT\n"}
        self.check = (1, "ERROR t-ws.md: line 3: link to unknown 'x'\n1 articles, 1 with errors\n")
        state = self.jobs(5)
        dae.export_articles(state, False)
        self.assertFalse(os.path.exists(self.path))
        self.assertIn("link to unknown 'x'", state["_article_failed"]["5"])
        self.assertEqual(self.commits(), [])
        self.calls.clear()
        dae.export_articles(state, False)
        self.assertEqual(self.calls, [])

    def test_a_check_that_could_not_run_is_tried_by_the_next_run(self):
        self.outputs[6] = {"article": "TEXT\n"}
        self.check = (1, "Traceback (most recent call last):\nURLError: connection refused\n")
        state = self.jobs(6)
        dae.export_articles(state, False)
        self.assertFalse(os.path.exists(self.path))
        self.assertNotIn("6", state["_article_failed"])
        self.check = (0, "1 articles, 0 with errors\n")
        dae.export_articles(state, False)
        self.assertEqual(state["_articles"], {"t-ws": 6})

    def test_an_article_already_in_the_repository_is_left_for_the_maintainer(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("MINE\n")
        self.outputs[5] = {"article": "NEW\n"}
        state = self.jobs(5)
        dae.export_articles(state, False)
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "MINE\n")
        self.assertIn("there already", state["_article_failed"]["5"])
        self.assertEqual(self.commits(), [])

    def correction(self, jid, reviewed, rev="B"):
        self.outputs[jid] = {"article": "BETTER\n"}
        return {"draft": False, "article": "t-ws", "files": True, "revision": rev,
                "corrects": hashlib.sha256(reviewed.encode()).hexdigest()}

    def put(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def text(self):
        with open(self.path, encoding="utf-8") as f:
            return f.read()

    def test_a_correction_replaces_the_text_that_was_reviewed(self):
        self.put("MINE\n")
        state = {"_articles": {"t-ws": 4}, "_jobs": {"5": self.correction(5, "MINE\n")}}
        dae.export_articles(state, False)
        self.assertEqual(self.text(), "BETTER\n")
        [commit] = self.commits()
        self.assertIn("Article t-ws revision B (job 5)", commit)
        self.assertEqual(state["_articles"], {"t-ws": 5})
        self.calls.clear()
        dae.export_articles(state, False)
        self.assertEqual(self.calls, [])

    def test_a_correction_of_an_article_changed_since_is_left_out(self):
        self.put("EDITED\n")
        state = {"_jobs": {"5": self.correction(5, "MINE\n")}}
        dae.export_articles(state, False)
        self.assertEqual(self.text(), "EDITED\n")
        self.assertIn("not the text that was reviewed", state["_article_failed"]["5"])
        self.assertEqual(self.commits(), [])

    def test_a_correction_that_fails_its_check_leaves_the_published_text(self):
        self.put("MINE\n")
        self.check = (1, "ERROR t-ws.md: line 3: link to unknown 'x'\n")
        state = {"_jobs": {"5": self.correction(5, "MINE\n")}}
        dae.export_articles(state, False)
        self.assertEqual(self.text(), "MINE\n")
        self.assertEqual(self.commits(), [])

    def test_a_dry_run_writes_nothing(self):
        self.outputs[5] = {"article": "TEXT\n"}
        state = self.jobs(5)
        dae.export_articles(state, True)
        self.assertFalse(os.path.exists(self.path))
        self.assertEqual(self.calls, [])
        self.assertEqual(state["_articles"], {})

    def test_an_article_job_is_recorded_with_its_technology_and_whether_it_returned_text(self):
        self.stored = [{"id": 3000, "job_type": "build-pack", "status": "completed"},
                       {"id": 3001, "job_type": "build-pack", "status": "queued"}]
        details = {3000: {"input": {"format": "ac-article/1", "technology": "t-ws"}, "output": {"article": "x"}},
                   3001: {"input": {"format": "ac-article/1", "technology": "t-wb"}}}
        dae.job_detail = lambda i: details[i]
        state = {}
        jobs, _ = dae.draft_jobs(state)
        self.assertEqual(jobs, [])
        self.assertEqual((state["_jobs"]["3000"]["article"], state["_jobs"]["3000"]["files"]), ("t-ws", True))
        self.assertEqual(state["_jobs"]["3001"]["article"], "t-wb")
        self.assertNotIn("files", state["_jobs"]["3001"])


class Targeted(Base):
    """A new revision of an existing pack redrafts only the stages its review names (maintainer 2026-12-28)."""
    KEYC = "AC-BP-XX/C"
    CARRIED = ["model", "materials", "costs", "build", "operation"]  # as recorded before 2026-12-29
    ALL = ["model", "risk", "materials", "tools", "costs", "economics", "build", "tests", "operation", "readme"]

    def setUp(self):
        super().setUp()
        self.c = os.path.join(self.tmp.name, "packs", "AC-BP-XX", "C")
        os.makedirs(os.path.join(self.c, "engineering"))
        self.b = os.path.join(self.tmp.name, "packs", "AC-BP-XX", "B")
        for path in ("manifest.json", "engineering/calculations/calc.py", "materials/prices.csv"):
            os.makedirs(os.path.dirname(os.path.join(self.b, path)), exist_ok=True)
            open(os.path.join(self.b, path), "w").close()

    def started(self, carried=None):
        return {"ac-bp-xx": {"pack": "AC-BP-XX", "revision": "C", "template": "AC-BP-XX/B",
                             "carried": list(self.CARRIED if carried is None else carried)}}

    def jobc(self, i, stage, **kw):
        return job(i, stage, revision="C", **kw)

    def test_the_stages_redrafted_are_those_the_review_names_and_those_that_follow(self):
        t = lambda *f: dae.targeted(list(f), self.b)
        self.assertEqual(t(finding("major", "design-basis.md")), ["basis", "calculations"])  # results answer the basis
        self.assertEqual(t(finding("minor", "materials/bom.csv")), ["materials", "costs"])  # prices answer the BOM
        self.assertEqual(t(finding("major", "construction/instructions.md"), finding("note", "design-basis.md")),
                         ["build"])  # a note is not one
        self.assertEqual(t(finding("major", "manifest.json")), list(dae.STAGES))  # none named: every stage
        self.assertEqual(t(finding("major", "")), ["basis", "calculations"])  # no file: the basis
        self.assertEqual(dae.targeted([finding("major", "design-basis.md")], os.path.join(self.tmp.name, "none")),
                         ["basis"])  # no earlier calculations to follow

    def test_the_next_revision_carries_the_other_stages_before_its_first_job_is_queued(self):
        review = {"id": 13, "created_at": "2026-12-17T15:26:00", "recommendation": "revise",
                  "findings": [finding("major", "design-basis.md"), finding("major", "engineering/calculations/calc.py")]}
        export = {"implementations": [{"code": "ac-bp-xx", "name": "Thing", "safety_critical": False}]}
        started = {}
        self.assertIsNone(dae.start_revision("AC-BP-XX", "B", review, export, started, False))
        carry = next(c for c in self.calls if "--carry" in c)
        self.assertEqual(carry[carry.index("--carried-from") + 1], "B")
        self.assertEqual(carry[carry.index("--carried-stages") + 1:], self.ALL)
        self.assertLess(self.calls.index(carry), next(n for n, c in enumerate(self.calls) if any("draft_job.py" in a for a in c)))
        q = next(c for c in self.calls if any("draft_job.py" in a for a in c))
        self.assertEqual((q[q.index("--revision") + 1], q[q.index("--stage") + 1]), ("C", "basis"))
        self.assertTrue(any(", ".join(self.ALL) + " are carried" in a for a in q))
        self.assertEqual(started["ac-bp-xx"]["carried"], self.ALL)

    def test_a_revision_whose_first_named_stage_is_later_starts_there(self):
        jobs = [self.jobc(1, "build", status="failed")]
        state = {"_started": self.started(["basis", "model", "calculations", "materials", "costs", "operation"])}
        self.assertEqual(dae.next_job(self.KEYC, jobs, state, {})["draft"], "build")

    def test_carried_stages_are_skipped_and_the_revision_is_done_when_the_named_ones_are_drafted(self):
        jobs = [self.jobc(1, "basis")]
        state = {self.KEYC: [1], "_reviews": {self.KEYC: self.reviewed(1, "basis")}, "_started": self.started()}
        p = dae.next_job(self.KEYC, jobs, state, {900: "completed"})
        self.assertEqual((p["draft"], p["template"]), ("calculations", "AC-BP-XX/B"))
        jobs.append(self.jobc(2, "calculations"))
        state[self.KEYC] = [1, 2]
        self.assertEqual(dae.next_job(self.KEYC, jobs, state, {900: "completed"})["draft"], "risk")  # not carried
        jobs.append(self.jobc(3, "risk"))
        state[self.KEYC] = [1, 2, 3]
        state["_reviews"][self.KEYC].update(self.reviewed(3, "risk"))
        p = dae.next_job(self.KEYC, jobs, state, {900: "completed"})
        self.assertIn("every stage is drafted or carried from revision B", p["done"])

    def test_a_finding_in_a_carried_file_reopens_its_stage(self):
        jobs = [self.jobc(1, "basis"), self.jobc(2, "calculations", paths=["engineering/risk-assessment.md"])]
        state = {self.KEYC: [1, 2], "_started": self.started(),
                 "_reviews": {self.KEYC: dict(self.reviewed(1, "basis"), **self.reviewed(
                     2, "calculations", "revise", [finding("major", "materials/bom.csv", "the BOM lists the old studs")]))}}
        p = dae.next_job(self.KEYC, jobs, state, {900: "completed"})
        self.assertEqual((p["draft"], p["redraft"]), ("materials", None))
        self.assertIn("reopen the materials stage", p["status"])
        self.assertEqual(state["_started"]["ac-bp-xx"]["carried"], [x for x in self.ALL if x not in ("materials", "risk")])

    def test_the_export_says_which_stages_are_carried(self):
        cmd = dae.export_cmd(self.KEYC, [self.jobc(1, "basis")], {"_started": self.started()})
        self.assertEqual(cmd[cmd.index("--carried-from") + 1:], ["B", "--carried-stages", *[
            x for x in self.ALL if x != "risk"]])
        self.assertNotIn("--carried-from", dae.export_cmd(KEY, [job(1, "basis")], {"_started": self.started()}))

    def test_the_last_named_stage_gets_the_whole_pack_review(self):
        with open(os.path.join(self.c, "manifest.json"), "w") as f:
            f.write("{}")
        jobs = [self.jobc(1, "basis"), self.jobc(2, "calculations"), self.jobc(3, "risk")]
        dae.ask_review(self.KEYC, jobs[-1], jobs, {"_started": self.started()}, False)
        body = self.posts[0][1]
        self.assertEqual(body["worker"], "mistral-review")
        self.assertIn("every stage is now drafted: this is the final check of the whole pack", body["focus"][0])
        self.assertTrue(any("carried unchanged from revision B" in f for f in body["focus"]))
        self.assertIn("(carried unchanged: " + ", ".join(x for x in self.ALL if x != "risk") + ")", body["check_report"])

    def test_a_review_naming_the_packs_own_earlier_revision_is_not_a_citation_in_its_record(self):
        os.makedirs(os.path.join(self.tmp.name, "packs", "AC-BP-WB", "B"))
        text = dae.plain("AC-BP-XX revision B held 2.0 kN/m2, as AC-BP-WB revision B does", self.KEYC)
        self.assertEqual(text, "AC-BP-XX rev. B held 2.0 kN/m2, as AC-BP-WB revision B does")
        self.assertIn("AC-BP-XX revision C", dae.plain("AC-BP-XX revision C", self.KEYC))


class RedraftReview(Base):
    """A correction is reviewed against its earlier review's findings first (maintainer 2026-12-28)."""

    def test_a_correction_is_checked_against_the_earlier_findings_and_new_faults_are_minor_unless_fatal(self):
        self.write("manifest.json", "{}")
        self.write("design-basis.md", "AC-BP-XX revision A")
        bad = [finding("major", "design-basis.md", "the clamp cannot close"), finding("minor", "design-basis.md", "a typo")]
        state = {"_reviews": {KEY: self.reviewed(1, "basis", "revise", bad)}}
        jobs = [job(1, "basis"), job(2, "basis")]
        self.assertIsNone(dae.ask_review(KEY, jobs[-1], jobs, state, False))
        body = self.posts[-1][1]
        self.assertTrue(any("corrects draft job 1" in f and "pack review 7" in f for f in body["focus"]))
        self.assertTrue(any("only where the design would not work" in f for f in body["focus"]))
        self.assertIn("EARLIER FINDING (major), design-basis.md: the clamp cannot close", body["check_report"])
        self.assertNotIn("a typo", body["check_report"])
        self.assertTrue(any("absence here is not a finding" in f for f in body["focus"]))
        self.assertTrue(all(len(f) <= 400 for f in body["focus"]) and len(body["focus"]) <= 20)

    def test_a_first_draft_is_reviewed_in_full(self):
        self.write("manifest.json", "{}")
        jobs = [job(1, "basis"), job(3, "model")]
        state = {"_reviews": {KEY: self.reviewed(1, "basis", "approve")}}
        dae.ask_review(KEY, jobs[-1], jobs, state, False)
        body = self.posts[-1][1]
        self.assertFalse(any("corrects draft job" in f for f in body["focus"]))
        self.assertFalse(any("absence here is not a finding" in f for f in body["focus"]))
        self.assertNotIn("EARLIER FINDING", body["check_report"])


if __name__ == "__main__":
    unittest.main()
