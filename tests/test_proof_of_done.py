"""v0.36 proof of done: criteria, commit-bound evidence, findings, owner waivers and upgrades.

Disposable git repositories and databases only; no host agent runs.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source" / "runtime"))
import orbit_autopilot_runner
import orbit_mcp
import orbit_proof
import orbit_session_context
import orbit_write_guard

SHA = "a" * 64


@unittest.skipIf(shutil.which("git") is None, "git unavailable")
class ProofFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = (Path(self.tmp.name) / "project").resolve()
        (self.root / "src").mkdir(parents=True)
        self.git("init", "-q")
        self.write("src/base.py", "base\n")
        self.commit()
        env = mock.patch.dict(os.environ, {"ORBIT_LOCAL_DB": str(Path(self.tmp.name) / "orbit.sqlite3")})
        env.start()
        self.addCleanup(env.stop)
        self.db = orbit_mcp.db_connect()
        self.addCleanup(self.db.close)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True,
            env=dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                     GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")).stdout.strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "change")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def call(self, tool, **args):
        return orbit_mcp.execute(self.db, tool, {
            "project_root": str(self.root), "project": "proof", **args})

    def plan(self, criteria=("Unit tests pass", "The page loads"), key="alpha", confirm=True, **more):
        args = {"task_key": key, "step": key, "role": "backend",
                "goal": "Build the proof of done fixture task", "write_paths": ["src/"],
                "reason": "Exercise acceptance criteria end to end", "confirm_write": confirm, **more}
        if criteria is not None:
            args["acceptance_criteria"] = list(criteria)
        return self.call("orbit_task_plan", **args)

    def start(self, key="alpha"):
        self.call("orbit_task_reserve", task_key=key, expected_revision=1,
                  approval_reference="owner-approved-" + key, confirm_write=True)
        out = self.call("orbit_task_started", task_key=key, expected_revision=2,
                        host_session="session-" + key, confirm_write=True)
        self.assertEqual(out["status"], "RUNNING_REPORTED")

    def evidence(self, criterion="c1", exit_code=0, revision=3, **more):
        return self.call("orbit_task_evidence", **{
            "task_key": "alpha", "expected_revision": revision, "criterion_id": criterion,
            "command": "python -m unittest", "exit_code": exit_code, "output_sha256": SHA,
            "commit": self.git("rev-parse", "HEAD"), "confirm_write": True, **more})

    def finding(self, action, text, revision=3, **more):
        return self.call("orbit_task_finding", task_key="alpha", expected_revision=revision,
                         action=action, text=text, **{"confirm_write": True, **more})

    def report(self, paths=("src/",), key="alpha", confirm=True):
        return self.call("orbit_task_report", task_key=key, expected_revision=3,
                         outcome="REPORTED_DONE", evidence="Fixture task finished",
                         observed_host_session="session-" + key, host_state="COMPLETED",
                         changed_paths=list(paths), confirm_write=confirm)

    def review(self, verdict="ACCEPT", key="alpha", revision=4):
        return self.call("orbit_task_review", task_key=key, expected_revision=revision,
                         verdict=verdict, review_evidence="Reviewer inspected the fixture",
                         confirm_write=True)

    def open_lines(self):
        task = self.db.execute("SELECT * FROM orbit_agent_tasks WHERE task_key='alpha'").fetchone()
        return orbit_proof.missing(orbit_proof.summary(self.db, dict(task), check_source=True))

    def waive(self, item, reason="Checked by hand on the owner's phone", typed=None, tty=True, key="alpha"):
        out, err = io.StringIO(), io.StringIO()
        answer = f"WAIVE {key} {item}" if typed is None else typed
        with redirect_stdout(out), redirect_stderr(err), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: tty)), \
                mock.patch.object(out, "isatty", lambda: tty, create=True), \
                mock.patch("builtins.input", return_value=answer):
            code = orbit_proof.main(["--project-root", str(self.root), "--project", "proof",
                                     "--task", key, "--waive", item, "--reason", reason])
        return code, out.getvalue() + err.getvalue()


class PlanTests(ProofFixture):
    def test_preview_writes_nothing_and_shows_the_criteria(self):
        out = self.plan(confirm=False)
        self.assertEqual(out["status"], "PREVIEW_ONLY")
        self.assertEqual(out["proposed_task"]["acceptance_criteria"], ["Unit tests pass", "The page loads"])
        self.assertEqual(self.db.execute("SELECT count(*) FROM orbit_task_criteria").fetchone()[0], 0)
        self.assertIn("NO_ACCEPTANCE_CRITERIA", self.plan(criteria=None, confirm=False)["proof_of_done"])

    def test_criteria_are_part_of_the_specification(self):
        self.assertEqual(self.plan()["status"], "PLANNED")
        self.assertEqual(self.plan()["status"], "ALREADY_REGISTERED")
        self.assertEqual(self.plan(criteria=None)["status"], "ALREADY_REGISTERED")
        self.assertEqual(self.plan(criteria=["Something easier"])["status"], "CONFLICT")
        self.assertEqual(self.plan(criteria=[])["status"], "CONFLICT")

    def test_criteria_are_bounded_plain_text(self):
        for bad in (["short"], ["x" * 241], ["Same statement"] * 2,
                    [f"Statement number {n}" for n in range(11)]):
            with self.subTest(bad=bad[0][:20]), self.assertRaises(ValueError):
                self.plan(criteria=bad)

    def test_handoff_and_list_carry_the_criteria(self):
        self.plan()
        self.call("orbit_task_reserve", task_key="alpha", expected_revision=1,
                  approval_reference="owner-approved-alpha", confirm_write=True)
        packet = self.call("orbit_task_handoff", task_key="alpha", host="claude-code",
                           available_host_tools=["Task"])
        self.assertIn("Unit tests pass", json.dumps(packet))
        [task] = self.call("orbit_task_list")["tasks"]
        self.assertEqual(task["proof_of_done"]["open"], ["c1", "c2"])


class GateTests(ProofFixture):
    def test_done_is_refused_until_every_criterion_is_proven(self):
        self.plan()
        self.start()
        self.write("src/a.py", "a\n")
        out = self.report()
        self.assertEqual(out["status"], "HOLD_OPEN_CRITERIA")
        self.assertIn("c1: NO_EVIDENCE, c2: NO_EVIDENCE", out["reason"])
        self.assertEqual(self.evidence("c1")["status"], "EVIDENCE_RECORDED")
        self.evidence("c2", exit_code=1)
        self.assertEqual(self.report(confirm=False)["status"], "HOLD_OPEN_CRITERIA")
        self.assertEqual(self.open_lines(), ["c2: CHECK_FAILED"])
        self.evidence("c2")
        self.assertEqual(self.report()["status"], "REPORTED_DONE")
        self.assertEqual(self.review()["status"], "REVIEW_ACCEPTED")
        with self.assertRaisesRegex(ValueError, "already REVIEW_ACCEPTED"):
            self.evidence("c1", revision=5)

    def test_failing_or_stopping_a_task_needs_no_proof(self):
        self.plan()
        self.start()
        out = self.call("orbit_task_report", task_key="alpha", expected_revision=3, outcome="FAILED",
                        evidence="The worker failed", observed_host_session="session-alpha",
                        host_state="FAILED", confirm_write=True)
        self.assertEqual(out["status"], "FAILED")

    def test_task_without_criteria_works_as_before(self):
        self.plan(criteria=None)
        self.start()
        self.write("src/a.py", "a\n")
        self.assertEqual(self.report()["status"], "REPORTED_DONE")
        out = self.review()
        self.assertEqual(out["status"], "REVIEW_ACCEPTED")
        self.assertNotIn("proof_of_done", out["task"])

    def test_changing_the_files_after_the_check_reopens_the_criterion(self):
        self.plan(criteria=["Unit tests pass"])
        self.start()
        self.write("src/a.py", "a\n")
        out = self.evidence()
        self.assertFalse(out["proof_of_done"]["criteria"][0]["evidence"]["commit_contains_tested_files"])
        self.commit()  # the same content, now committed
        self.assertEqual(self.open_lines(), [])
        self.write("README.md", "outside this task's files\n")
        self.assertEqual(self.open_lines(), [])
        self.write("src/a.py", "changed\n")
        self.assertEqual(self.open_lines(), ["c1: SOURCE_CHANGED"])
        self.commit()
        self.assertEqual(self.report()["status"], "HOLD_OPEN_CRITERIA")
        out = self.evidence()
        self.assertTrue(out["proof_of_done"]["criteria"][0]["evidence"]["commit_contains_tested_files"])
        self.assertEqual(self.report()["status"], "REPORTED_DONE")
        self.write("src/b.py", "new file after the report\n")
        with self.assertRaisesRegex(ValueError, "SOURCE_CHANGED"):
            self.review()

    def test_deleting_or_reverting_a_file_counts_as_a_change(self):
        self.plan(criteria=["Unit tests pass"])
        self.evidence(revision=1)
        (self.root / "src" / "base.py").unlink()
        self.assertEqual(self.open_lines(), ["c1: SOURCE_CHANGED"])
        self.git("checkout", "--", "src/base.py")
        self.assertEqual(self.open_lines(), [])

    def test_read_only_task_is_tied_to_the_whole_project(self):
        self.plan(criteria=["Review covers the project"], write_paths=[])
        self.evidence(revision=1)
        self.write("docs/x.md", "x\n")
        self.assertEqual(self.open_lines(), ["c1: SOURCE_CHANGED"])

    def test_project_in_a_subfolder_ignores_the_rest_of_the_repository(self):
        inner = self.root / "app"
        self.write("app/src/a.py", "a\n")
        before = orbit_write_guard.source_state(inner, ["src/"])
        self.assertEqual(before[1:], (True, None))
        self.write("src/base.py", "changed elsewhere\n")
        self.assertEqual(orbit_write_guard.source_state(inner, ["src/"]), before)
        whole = orbit_write_guard.source_state(inner, [])
        self.assertEqual(whole[0], before[0])

    def test_evidence_must_name_the_checked_out_commit(self):
        self.plan()
        old = self.git("rev-parse", "HEAD")
        self.commit()
        out = self.evidence(revision=1, commit=old)
        self.assertEqual(out["status"], "HOLD_COMMIT_MISMATCH")
        self.assertEqual(out["head"], self.git("rev-parse", "HEAD"))
        for bad in ({"commit": "HEAD"}, {"commit": old[:12]}, {"output_sha256": "x" * 64},
                    {"criterion_id": "c9"}, {"command": " "}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.evidence(revision=1, **bad)
        self.assertEqual(self.evidence(revision=9)["status"], "STALE_REVISION")
        self.assertEqual(self.evidence(revision=1, confirm_write=False)["status"], "PREVIEW_ONLY")
        self.assertEqual(self.open_lines(), ["c1: NO_EVIDENCE", "c2: NO_EVIDENCE"])

    def test_unreadable_git_state_never_counts_as_proof(self):
        self.plan(criteria=["Unit tests pass"])
        self.evidence(revision=1)
        with mock.patch.object(orbit_write_guard, "source_state", return_value=(None, None, "GIT_TIMEOUT")):
            self.assertEqual(self.open_lines(), ["c1: SOURCE_CHANGED"])
            self.assertEqual(self.evidence(revision=1)["status"], "HOLD_SOURCE_UNREADABLE")


class FindingTests(ProofFixture):
    def test_open_finding_blocks_done_and_acceptance(self):
        self.plan(criteria=["Unit tests pass"])
        self.start()
        self.write("src/a.py", "a\n")
        self.evidence()
        self.assertEqual(self.report()["status"], "REPORTED_DONE")
        added = self.finding("add", "The test skips the error path", revision=4, criterion_id="c1")
        self.assertEqual((added["status"], added["finding_id"]), ("FINDING_ADDED", "f1"))
        with self.assertRaisesRegex(ValueError, "c1: FINDING_OPEN"):
            self.review()
        self.assertEqual(self.finding("resolve", "Added a test for the error path", revision=4,
                                      finding_id="f1")["status"], "FINDING_RESOLVED")
        self.assertEqual(self.review()["status"], "REVIEW_ACCEPTED")

    def test_finding_inputs_are_checked(self):
        self.plan(criteria=["Unit tests pass"])
        for action, more in (("add", {"criterion_id": "c2"}), ("resolve", {"finding_id": "f1"})):
            with self.subTest(action=action), self.assertRaises(ValueError):
                self.finding(action, "Some finding text", revision=1, **more)
        with self.assertRaises(ValueError):
            self.finding("waive", "An agent tries to waive", revision=1, finding_id="f1")
        self.assertEqual(self.finding("add", "Only a preview here", revision=1, criterion_id="c1",
                                      confirm_write=False)["status"], "PREVIEW_ONLY")
        self.assertEqual(self.open_lines(), ["c1: NO_EVIDENCE"])


class WaiverTests(ProofFixture):
    def test_no_tool_can_waive(self):
        for tool in orbit_mcp.TOOLS:
            self.assertNotIn("waive", json.dumps(tool["inputSchema"]).casefold(), tool["name"])

    def test_owner_waives_in_a_terminal_and_the_reason_is_kept(self):
        self.plan()
        self.start()
        self.write("src/a.py", "a\n")
        self.evidence("c1")
        code, shown = self.waive("c2")
        self.assertEqual(code, 0, shown)
        self.assertIn("The page loads", shown)
        out = self.report()
        self.assertEqual(out["status"], "REPORTED_DONE")
        accepted = self.review()["task"]["proof_of_done"]["criteria"][1]
        self.assertEqual(accepted["state"], "WAIVED")
        self.assertEqual(accepted["waiver"]["reason"], "Checked by hand on the owner's phone")

    def test_waiver_needs_a_terminal_the_phrase_and_a_reason(self):
        self.plan()
        for kwargs in ({"tty": False}, {"typed": "yes"}, {"reason": "short"}):
            with self.subTest(**kwargs):
                code, shown = self.waive("c1", **kwargs)
                self.assertEqual(code, 2)
                self.assertIn("BLOCKED", shown)
        self.assertEqual(self.waive("c7")[0], 2)
        self.assertEqual(self.open_lines(), ["c1: NO_EVIDENCE", "c2: NO_EVIDENCE"])

    def test_a_finding_is_waived_on_its_own(self):
        self.plan(criteria=["Unit tests pass"])
        self.finding("add", "Wording could be clearer", revision=1, criterion_id="c1")
        self.assertEqual(self.waive("c1")[0], 0)
        self.assertEqual(self.open_lines(), ["c1: FINDING_OPEN"])
        self.assertEqual(self.waive("f1")[0], 0)
        self.assertEqual(self.open_lines(), [])


class ResumeTests(ProofFixture):
    def test_session_note_and_resume_show_what_is_missing(self):
        self.plan()
        self.evidence("c1", revision=1)
        summary = orbit_session_context.summarize(self.db, str(self.root))
        note = orbit_session_context.session_start_context(summary)
        self.assertIn("alpha (PLANNED, 1 of 2 criteria open)", note)
        self.assertNotIn("The page loads", note)  # counts only, never caller text
        resume = self.call("orbit_project_resume", compact=True)
        self.assertEqual(resume["open_acceptance_criteria"],
                         [{"task_key": "alpha", "status": "PLANNED", "open": ["c2: NO_EVIDENCE"]}])
        self.start()
        self.assertIn("alpha (RUNNING, 1 of 2 criteria open)",
                      orbit_session_context.stop_reminder(self.db, str(self.root)))
        active = self.call("orbit_task_list")["host_reconciliation"]["active"]
        self.assertEqual(active[0]["open_criteria"], ["c2: NO_EVIDENCE"])


class AutopilotTests(ProofFixture):
    def test_local_runner_stops_before_a_run_it_cannot_prove(self):
        self.plan(criteria=["Unit tests pass"])
        item = {"task_key": "alpha", "revision": 1, "write_paths": ["src/"]}
        runner = orbit_autopilot_runner
        with mock.patch.object(runner.orbit_autopilot, "_load", return_value={"charter_json": '{"branch":"feat/x"}'}), \
                mock.patch.object(runner.orbit_autopilot, "_guard", return_value=(
                    {"branch": "feat/x", "task_keys": ["alpha"], "max_attempts_per_task": 1}, None, None)), \
                mock.patch.object(runner, "_source_branch", return_value="feat/x"), \
                mock.patch.object(runner, "_job", return_value=None), \
                mock.patch.object(runner, "_local_launch_budget", return_value={"used": 0, "limit": 1}), \
                mock.patch.object(runner.orbit_swarm, "preview", return_value={
                    "status": "READY_FOR_HOST_REVIEW", "ready_now": [item]}):
            out = runner.preview(self.db, self.root, "proof", "m1", 1)
        self.assertEqual(out["status"], "HOLD_TASK_NEEDS_CRITERION_EVIDENCE")

    def test_every_path_to_done_passes_the_gate(self):
        self.plan(criteria=["Unit tests pass"])
        task = dict(self.db.execute("SELECT * FROM orbit_agent_tasks").fetchone())
        for status in ("REPORTED_DONE", "REVIEW_ACCEPTED"):
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, "open acceptance criteria"):
                orbit_mcp.orbit_tasks._update(self.db, task, status)


class UpgradeTests(ProofFixture):
    """A database written by the v0.35.2 runtime keeps working (fixtures/v0.35.2/ledger.sql)."""

    def setUp(self):
        super().setUp()
        self.db.close()
        path = Path(os.environ["ORBIT_LOCAL_DB"])
        for old in path.parent.glob(path.name + "*"):
            old.unlink()
        sql = (ROOT / "tests" / "fixtures" / "v0.35.2" / "ledger.sql").read_text(encoding="utf-8")
        raw = sqlite3.connect(path)
        raw.executescript(sql.replace("@PROJECT_ROOT@", str(self.root).replace("'", "''")))
        self.before = raw.execute("SELECT * FROM orbit_agent_tasks ORDER BY task_key").fetchall()
        self.assertFalse(raw.execute("SELECT 1 FROM sqlite_master WHERE name='orbit_task_criteria'").fetchone())
        raw.close()

    def upgrade(self):
        self.db = orbit_mcp.db_connect()
        self.addCleanup(self.db.close)

    def test_opening_adds_tables_and_leaves_every_task_as_it_was(self):
        self.upgrade()
        rows = [tuple(r) for r in self.db.execute("SELECT * FROM orbit_agent_tasks ORDER BY task_key")]
        self.assertEqual(rows, self.before)
        listed = {t["task_key"]: t for t in self.call("orbit_task_list", project="legacy")["tasks"]}
        self.assertEqual({k: t["status"] for k, t in listed.items()},
                         {"accepted": "REVIEW_ACCEPTED", "reported": "REPORTED_DONE",
                          "running": "RUNNING", "planned": "PLANNED"})
        self.assertFalse(any("proof_of_done" in t for t in listed.values()))

    def test_tasks_from_before_the_upgrade_can_be_finished(self):
        self.upgrade()
        self.write("src/reported.py", "reported")
        self.write("src/running.py", "running")
        self.assertEqual(self.call("orbit_task_review", project="legacy", task_key="reported",
                                   expected_revision=4, verdict="ACCEPT", confirm_write=True,
                                   review_evidence="Reviewed after the upgrade")["status"], "REVIEW_ACCEPTED")
        out = self.call("orbit_task_report", project="legacy", task_key="running", expected_revision=3,
                        outcome="REPORTED_DONE", evidence="Finished after the upgrade",
                        observed_host_session="session-running", host_state="COMPLETED",
                        changed_paths=["src/running.py"], confirm_write=True)
        self.assertEqual(out["status"], "REPORTED_DONE")

    def test_new_criteria_work_in_the_upgraded_database(self):
        self.upgrade()
        self.assertEqual(self.plan(project="legacy", key="fresh")["status"], "PLANNED")
        [fresh] = [t for t in self.call("orbit_task_list", project="legacy")["tasks"] if t["task_key"] == "fresh"]
        self.assertEqual(fresh["proof_of_done"]["open"], ["c1", "c2"])

    def test_read_only_hook_reads_a_database_that_was_not_upgraded_yet(self):
        path = Path(os.environ["ORBIT_LOCAL_DB"])
        ro = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(ro.close)
        note = orbit_session_context.session_start_context(
            orbit_session_context.summarize(ro, str(self.root)))
        self.assertIn("running (RUNNING)", note)


class TransferTests(ProofFixture):
    def transfer(self, root, **more):
        return orbit_mcp.execute(self.other if root != self.root else self.db, "orbit_project_transfer",
                                 {"project_root": str(root), "project": "proof", **more})

    def test_criteria_and_open_findings_travel_but_proof_does_not(self):
        self.plan()
        self.evidence("c1", revision=1)
        self.waive("c2")
        self.finding("add", "Check the empty state too", revision=1, criterion_id="c2")
        bundle = self.transfer(self.root, action="export")["bundle"]
        target = Path(self.tmp.name).resolve() / "other"
        target.mkdir()
        self.other = sqlite3.connect(":memory:")
        self.other.row_factory = sqlite3.Row
        self.addCleanup(self.other.close)
        seen = self.transfer(target, action="import", bundle=bundle)
        self.assertEqual(seen["status"], "PREVIEW_ONLY")
        done = self.transfer(target, action="import", bundle=bundle, confirm_write=True,
                             expected_revision=seen["bundle_revision"])
        self.assertEqual(done["status"], "IMPORTED")
        task = dict(self.other.execute("SELECT * FROM orbit_agent_tasks").fetchone())
        self.assertEqual(orbit_proof.missing(orbit_proof.summary(self.other, task)),
                         ["c1: NO_EVIDENCE", "c2: FINDING_OPEN"])

        data = json.loads(bundle)
        for bad in ([{"task_key": "ghost", "criteria": ["Unit tests pass"], "open_findings": []}],
                    [{"task_key": "alpha", "criteria": ["Unit tests pass"], "open_findings": [["c4", "text"]]}],
                    [{"task_key": "alpha", "criteria": "text", "open_findings": []}], "text"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.transfer(target, action="import", bundle=json.dumps({**data, "proof": bad}))

    def test_bundle_without_criteria_keeps_the_old_format(self):
        self.plan(criteria=None)
        self.assertNotIn("proof", json.loads(self.transfer(self.root, action="export")["bundle"]))


if __name__ == "__main__":
    unittest.main()
