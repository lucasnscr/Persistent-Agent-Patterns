import asyncio
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from persistent_agents import dreaming, goals, heartbeat, playbooks, swarms, watch_mode
from persistent_agents.store import database


class LocalPatterns(unittest.TestCase):
    def setUp(self):
        context = database(":memory:")
        self.conn = context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def new_goal(self):
        goals.register(self.conn, goals.Goal(
            "g", "team", "Migração", (("api", "ci"), ("api", "review")),
        ))

    def test_watch_ignores_out_of_scope_and_replay(self):
        event = watch_mode.Event("1", "team", "api", "staging_deployed")
        self.assertEqual(watch_mode.watch(
            self.conn, event, allowed_repositories=(), now=0,
        ).action, watch_mode.Action.IGNORE)
        self.assertEqual(watch_mode.watch(
            self.conn, event, allowed_repositories=("api",), now=0,
        ).due, 15)
        self.assertEqual(watch_mode.watch(
            self.conn, event, allowed_repositories=("api",), now=1,
        ).action, watch_mode.Action.IGNORE)
        self.assertEqual(watch_mode.follow_ups(
            self.conn, "team", now=14, inspect=lambda _: "validated",
        ), [])
        self.assertEqual(watch_mode.follow_ups(
            self.conn, "team", now=15, inspect=lambda _: "validated",
        ), [("api", "validated")])
        self.assertEqual(watch_mode.follow_ups(
            self.conn, "team", now=15, inspect=lambda _: "validated",
        ), [])

    def test_goal_scope_and_state(self):
        self.new_goal()
        self.assertFalse(goals.update_status(self.conn, "g", "paused", scope="other"))
        self.assertTrue(goals.update_status(self.conn, "g", "paused", scope="team"))
        with self.assertRaises(ValueError):
            goals.update_status(self.conn, "g", "completed", scope="team")
        self.assertTrue(goals.update_status(self.conn, "g", "active", scope="team"))

    def test_heartbeat_due_silence_and_evidence(self):
        self.new_goal()
        snapshot = {("api", "ci"): "run-1"}

        def tick(now):
            return heartbeat.tick(self.conn, "team", now=now, observe=lambda *keys: snapshot.get(keys))

        self.assertEqual(tick(0), {"g": "active"})
        self.assertEqual(tick(1), {})
        snapshot.clear()
        snapshot["api", "review"] = "approval-2"
        self.assertEqual(tick(60), {"g": "active"})
        self.assertIsNone(goals.describe(self.conn, "g", scope="team")["criteria"][0]["evidence"])
        self.assertEqual(tick(120), {})
        snapshot["api", "ci"] = "run-3"
        self.assertEqual(tick(180), {"g": "completed"})
        self.assertEqual(tick(240), {})

    def test_playbook_runs_once_per_slot(self):
        self.new_goal()
        adoption = playbooks.Adoption("team", "1.0.0", 60, 1)
        self.assertTrue(playbooks.run_due(self.conn, adoption, "g", now=60))
        self.assertIsNone(playbooks.run_due(self.conn, adoption, "g", now=61))
        self.assertTrue(playbooks.run_due(self.conn, adoption, "g", now=120))

    def test_dreaming_is_scoped_and_leaves_conflicts_in_buffer(self):
        for value, source in (("Records", "PR-1"), ("Records", "PR-2")):
            dreaming.note(self.conn, "a", "dto", value, source, confirmed=True)
        dreaming.note(self.conn, "a", "ci", "Fast", "guess")
        dreaming.note(self.conn, "b", "dto", "Classes", "PR-3", confirmed=True)
        self.assertEqual(dreaming.consolidate(self.conn, "a"), {"dto": "Records"})
        dreaming.note(self.conn, "a", "dto", "Classes", "PR-4", confirmed=True)
        self.assertEqual(dreaming.consolidate(self.conn, "a"), {})
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 3)


class SwarmTests(unittest.IsolatedAsyncioTestCase):
    async def test_swarm_is_bounded_and_preserves_partial_results(self):
        active = 0
        peak = 0

        async def run():
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.01)
            active -= 1
            return "report"

        async def error():
            raise ValueError("broken")

        task = swarms.start_swarm([
            swarms.Job("a", run), swarms.Job("b", run),
            swarms.Job("c", run), swarms.Job("failure", error),
        ], limit=2)
        self.assertFalse(task.done())
        result = await task
        self.assertEqual(peak, 2)
        self.assertEqual([r.evidence for r in result[:3]], ["report"] * 3)
        self.assertEqual(result[3].error, "ValueError: broken")


class MigrationTest(unittest.TestCase):
    def test_migration_resumes_across_processes(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "state.sqlite3"
            prefix = [sys.executable, "-m", "persistent_agents", "migration", "--db", str(db)]
            for step in ("start", "review", "validate"):
                subprocess.run([*prefix, step], check=True, capture_output=True)
                status = "completed" if step == "validate" else "active"
                with database(db) as conn:
                    goal = goals.describe(conn, "java-25", scope="plataforma")
                    self.assertEqual(goal["status"], status)
            self.assertTrue(all(item["evidence"] for item in goal["criteria"]))
