import asyncio
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from drama import checkpoint, context, learning, local, memory, retrieval
from drama.routing import ROOT, read_json


def example(name):
    return read_json(ROOT / "examples" / (name + ".json"))


class LocalConfig(unittest.TestCase):
    def test_files_until_enabled_then_no_silent_fallback(self):
        with TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=True), \
                patch.object(local, "CONFIG", Path(temp) / "local.env"):
            self.assertFalse(local.enabled())
            local.CONFIG.touch()
            self.assertTrue(local.enabled())
            with self.assertRaises(ValueError), local.store("demo"):
                self.fail("Must not create a separate history after a configuration error")
            os.environ["DRAMA_BACKEND"] = "files"
            with local.store("demo") as path:
                self.assertEqual(path, memory.journal("demo"))

    def test_context_size_and_priority(self):
        hits = [{"kind": k, "body": "a" * 260} for k in ("experience", "lesson")]
        with patch.object(retrieval, "search", return_value=hits):
            result = context.pack(None, "film", "model", "word", budget=512)
        self.assertEqual(result["omitted"], 1)
        self.assertEqual(result["sources"][0]["kind"], "lesson")
        self.assertLessEqual(len(json.dumps(result)), 512)

    def test_backup_recovery_rejects_external_paths(self):
        with self.assertRaises(ValueError):
            local.manage("recover", "../drama-invalid.dump")


@unittest.skipUnless(os.getenv("DRAMA_TEST_POSTGRES") == "1", "requires disposable local database")
class LocalDatabase(unittest.TestCase):
    def setUp(self):
        self.owner = "test_" + uuid4().hex
        self.scope = ("spare-key", "demo")

    def session(self):
        return local.store(self.owner, postgres=True)

    def test_owner_guard_and_append_only(self):
        with self.session() as pg:
            memory.record(pg, example("experience"))
        with local.store(self.owner + "x", postgres=True) as other:
            self.assertFalse(list(other.history()))
            self.assertFalse(other.db.execute("select * from drama.events").fetchall())
        with self.assertRaisesRegex(ValueError, "42501"), self.session() as pg:
            pg.db.execute("delete from drama.events")

    def test_personalization_refresh_and_revoke(self):
        pref = dict(id="light", project="spare-key", model="demo", decision="approve",
                    reviewer="demo", body="zebrablue skylight", reason="fixture")
        with self.session() as pg:
            pg.set_preference(pref)
            self.assertEqual(retrieval.search(pg, *self.scope, "zebrablue")[0]["kind"], "preference")
            self.assertFalse(retrieval.search(pg, "other", "demo", "zebrablue"))
            pg.set_preference(dict(pref, decision="revoke"))
            self.assertFalse(retrieval.search(pg, *self.scope, "zebrablue"))
            pg.set_preference(dict(pref, scope="personal"))
            self.assertTrue(retrieval.search(pg, "other", "demo", "zebrablue"))
            self.assertFalse(retrieval.search(pg, "other", "else", "zebrablue"))

    def test_decision_invalidated_after_failure(self):
        row = dict(example("experience"), result="worked", human="approved", feedback="yes",
                   attempt="zebrakey")
        with self.session() as pg:
            memory.record(pg, row)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                memory.record(pg, row)
            report = learning.candidates(pg, *self.scope, "blocking")[0]
            learning.decide(pg, dict(project=row["project"], model="demo", problem="blocking",
                            attempt=row["attempt"], reviewer="demo", decision="approve",
                            reason="demo", regression="demo", route="repair/hands",
                            evidence_version=report["evidence_version"]))
            self.assertEqual(context.pack(pg, *self.scope, "zebrakey")["sources"][0]["kind"], "lesson")
            memory.record(pg, dict(row, id="bad", result="failed", human="rejected"))
            self.assertEqual({r["kind"] for r in retrieval.search(pg, *self.scope, "zebrakey")},
                             {"experience"})
            self.assertEqual(learning.metrics(pg, *self.scope)["failures"], 1)

    def test_version_graph_and_legacy_import(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "experiences.jsonl"
            memory.record(path, example("experience"))
            state = example("checkpoint")
            state["1.2"] = dict(status="running", job="j", borrowed={"1.1": "demo-a"})
            payload = checkpoint.snapshot(example("project"), state)
            checkpoint.save(path.with_name("runs.sqlite"), "film", payload, 1)
            with self.session() as pg:
                self.assertEqual(pg.import_files(path)["revisions"], 1)
                self.assertEqual(pg.restore("film")["payload"], payload)
                self.assertEqual(pg.graph("film", "1.2")[0]["take"], "demo-a")
                self.assertEqual(memory.recall(pg, *self.scope, "blocking"), [example("experience")])
                with self.assertRaisesRegex(ValueError, "empty"):
                    pg.import_files(path)
                with self.assertRaisesRegex(ValueError, "Stale"):
                    pg.save("film", payload, 1)
                pg.save("film", payload, 2)
                self.assertEqual(pg.restore("film")["revision"], 2)

    def test_vector_refresh_reuses_unchanged_rows(self):
        from array import array

        class FixtureEncoder:
            def __init__(self):
                self.encoded = 0

            def passage_embed(self, texts):
                for text in texts:
                    self.encoded += 1
                    yield array("f", [1] + [0] * 383)

        engine = FixtureEncoder()
        with self.session() as pg:
            count = pg.refresh(*self.scope, engine)["documents"]
            self.assertEqual(engine.encoded, count)
            vector = [1] + [0] * 383
            self.assertTrue(pg.search(*self.scope, "unmatchedword", engine, vector, 2))
            self.assertEqual(engine.encoded, count)
            memory.record(pg, example("experience"))
            pg.refresh(*self.scope, engine)
            self.assertEqual(engine.encoded, count + 1)

    def test_stdio_scope_and_permissions(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        async def check():
            config = StdioServerParameters(
                command=sys.executable, args=["-m", "drama.mcp_server", self.owner, *self.scope],
                cwd=str(ROOT), env={k: v for k, v in os.environ.items() if k.startswith("DRAMA_")})
            async with stdio_client(config) as (reader, writer), ClientSession(reader, writer) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                self.assertEqual({t.name for t in tools}, {"guide", "context", "outcomes", "progress", "advice", "handoff"})
                for tool in tools:
                    self.assertNotIn("owner", tool.inputSchema["properties"])
                result = await client.call_tool("context", {"query": "wardrobe", "budget": 1600})
                self.assertFalse(result.isError, result.content)
                self.assertLessEqual(len(result.content[0].text), 1600)
                self.assertTrue(json.loads(result.content[0].text)["sources"])
                self.assertFalse((await client.call_tool("outcomes", {})).isError)
                self.assertFalse((await client.call_tool("progress", {})).isError)
                self.assertFalse((await client.call_tool("handoff", {"clip": "1"})).isError)
                self.assertFalse((await client.call_tool("advice", {"problem": "hands"})).isError)
                self.assertFalse((await client.call_tool("guide", {"route": "repair/hands"})).isError)
        asyncio.run(check())
