import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from drama import checkpoint, delivery, insights, learning, local, media, memory, pilot, production
from drama.routing import ROOT, read_json


class ManagedRun(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "frame.png"
        self.file.write_bytes(b"fixture")
        self.path = Path(temp.name) / "experiences.jsonl"
        self.project, self.card, self.linked = pilot.fixture()
        self.data, _ = production.apply(None, dict(action="begin", project=self.project))
        for ref in self.card["images"]:
            self.send("asset", id=ref["id"], role=ref["role"], file=str(self.file), approval="demo")

    def send(self, action, **fields):
        next_data, result = production.apply(self.data, dict(action=action, **fields))
        checkpoint.transition(self.data, next_data)
        self.data = next_data
        return result

    def start(self, request="demo", credits=3, **fields):
        return self.send("reserve", request=request, credits=credits, authorization="fixture",
                         card=self.card, **fields)

    def finish(self, request="demo", take="v1", charged=2):
        self.send("sync", request=request, provider_job="p-"+request, phase="succeeded", charged=charged,
                  take=take, file=str(self.file))

    def review(self, request="demo", take="v1", failed=None, action="review", **fields):
        observed = dict(read_json(ROOT / "examples/checkpoint.json")["1.1"],
                        world=self.linked["start_world"])
        with patch.object(media, "evaluate", return_value={"duration_s": 8, "findings": []}):
            self.send(action, request=request, take=take, reviewer="fixture", evidence="reviewed",
                      failed=failed or [], observed=observed, **fields)

    def test_reservation_and_void(self):
        self.start()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.start()
        with self.assertRaisesRegex(ValueError, "running"):
            self.start("another")
        self.send("void", request="demo", never_submitted=True, reason="fixture cancelled")
        self.assertEqual(self.data["credits"], 0)
        self.start("another")
        self.send("sync", request="another", provider_job="j", phase="running")
        with self.assertRaisesRegex(ValueError, "Reconcile"):
            self.send("void", request="another", never_submitted=True, reason="no")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.finish("another")

    def test_budget_includes_pending_and_charged(self):
        with self.assertRaisesRegex(ValueError, "budget"):
            self.start(credits=9)
        self.start()
        self.finish(charged=10)
        self.assertEqual(self.data["credits"], 10)
        self.review(failed=[1])
        with self.assertRaisesRegex(ValueError, "budget"):
            self.start("retry", credits=1, shots=[1])

    def test_changed_content_is_blocked(self):
        self.file.write_bytes(b"replacement")
        with self.assertRaisesRegex(ValueError, "Media changed"):
            self.start()
        report = production.status({"payload": self.data, "revision": 4}, audit=True)
        self.assertIn("key", report["media_problems"])

    def test_relink_requires_original_bytes(self):
        moved = self.file.with_name("moved.png")
        self.file.rename(moved)
        self.send("relink", assets={r["id"]: str(moved) for r in self.card["images"]})
        self.start()
        self.file.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "content changed"):
            self.send("relink", assets={"key": str(self.file)})

    def test_observed_world_and_take_specific_approval(self):
        self.start()
        self.finish()
        with self.assertRaisesRegex(ValueError, "exact take"):
            self.review(take="unknown")
        self.review()
        self.assertNotIn("approval", self.data["state"]["1.1"])
        self.card = self.linked
        with self.assertRaisesRegex(ValueError, "waiting"):
            self.start("next")
        self.send("approve", clip="1.1", take="v1", reviewer="demo")
        self.send("asset", id="wide-a", role="setup", approval="synthetic", file=str(self.file),
                  source={"request": "demo", "second": 1})
        self.card["start_world"] = {"Jo": {"hand": "left"}}
        with self.assertRaisesRegex(ValueError, "world"):
            self.start("next")
        self.card["start_world"] = self.data["state"]["1.1"]["world"]
        self.start("next")
        with self.assertRaisesRegex(ValueError, "dependent"):
            self.send("reject", clip="1.1", take="v1", reviewer="demo", failed=[1], reason="change")

    def test_repair_cap_and_retain(self):
        self.start()
        self.finish()
        self.review()
        self.send("reject", clip="1.1", take="v1", reviewer="demo", failed=[1], reason="hand")
        with self.assertRaisesRegex(ValueError, "failed shots"):
            self.start("retry", shots=[2])
        for n in (2, 3):
            request = f"retry{n}"
            take = f"v{n}"
            self.start(request, credits=1, shots=[1])
            self.finish(request, take, 1)
            self.review(request, take, failed=[1])
        with self.assertRaisesRegex(ValueError, "report"):
            self.start("extra", credits=1, shots=[1])
        self.review(action="retain", unresolved="hand needs manual fix")
        self.assertEqual(self.data["state"]["1.1"]["take"], "v1")
        self.assertNotIn("approval", self.data["state"]["1.1"])
        self.assertEqual(self.data["credits"], 4)

    def test_provider_failure_and_duplicate_receipt(self):
        self.start()
        data = dict(request="demo", provider_job="j", phase="failed", charged=0, reason="timeout")
        self.send("sync", **data)
        with self.assertRaisesRegex(ValueError, "reconciled"):
            self.send("sync", **data)
        self.start("fix", shots=[1])
        with self.assertRaisesRegex(ValueError, "another request"):
            self.send("sync", request="fix", provider_job="j", phase="running")

    def test_no_raw_checkpoint_overwrite(self):
        with self.assertRaisesRegex(ValueError, "managed"):
            checkpoint.transition(self.data, checkpoint.snapshot(self.project, {}))


class Rehearsal(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_rehearsal_and_linked_evidence(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "fixture"
            result = pilot.rehearsal(root)
            self.assertEqual(result["status"]["spent"], 6)
            self.assertEqual(result["manifest"]["export_seconds"], 15)
            self.assertEqual(result["manifest"]["clips"][1]["unused"], ["b"])
            captions = (root / "output/captions.srt").read_text(encoding="utf-8")
            self.assertIn("00:00:08,000 --> 00:00:10,000\nYou never stopped looking.", captions)
            path = root / "experiences.jsonl"
            record = production.link_experience(path, dict(project="rehearsal", request="fix"))
            self.assertEqual(record["credits"], 1)
            self.assertEqual(record["take"], "c")
            memory.record(path, dict(read_json(ROOT / "examples/experience.json"), **record))
            with self.assertRaisesRegex(ValueError, "already recorded"):
                production.link_experience(path, dict(project="rehearsal", request="fix"))
            row = production.load(path, "rehearsal")
            edit = read_json(root / "edit.json")
            edit["clips"]["1.2"]["take"] = "b"
            with self.assertRaisesRegex(ValueError, "stale take"):
                delivery.timeline(row, edit)
            self.assertEqual(media.compare_frames(root / "reference.png", root / "reference.png")
                             ["mean_absolute_difference"], 0)
            if os.getenv("DRAMA_TEST_POSTGRES") == "1":
                with local.store("trial_" + uuid4().hex, postgres=True) as pg:
                    self.assertEqual(pg.import_files(path)["revisions"], 16)
                    self.assertEqual(production.load(pg, "rehearsal"), row)
                    self.assertEqual(pg.graph("rehearsal", "1.2")[0]["take"], "a")


class Reflection(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "journal.jsonl"
        self.scope = (self.path, "spare-key", "demo")
        self.cases = read_json(ROOT / "examples/regression.json")
        self.entry = dict(read_json(ROOT / "examples/experience.json"), human="approved",
                          problem="identity", feedback="looks right", result="worked",
                          attempt="Restore the checked face", credits=2, tokens=100, scene="shop",
                          evaluation={"flagged": True, "human": "clear"}, changes=["light", "angle"])
        memory.record(self.path, self.entry)
        self.decision = dict(project="spare-key", model="demo", problem="identity",
                             attempt=self.entry["attempt"], reviewer="fixture", reason="demo",
                             route="repair/identity", decision="approve", regression="fixture passed",
                             evidence_version=learning.candidates(*self.scope, "identity")[0]["evidence_version"])

    def test_routes_and_proposal_withdrawal(self):
        version = learning.decide(self.path, self.decision)["version"]
        draft = insights.proposal(*self.scope, version, self.cases)
        self.assertTrue(draft["replay"]["passed"])
        with self.assertRaisesRegex(ValueError, "targeted"):
            insights.proposal(*self.scope, version, self.cases[1:])
        learning.decide(self.path, dict(self.decision, decision="revoke"))
        with self.assertRaisesRegex(ValueError, "active"):
            insights.proposal(*self.scope, version, self.cases)

    def test_contradictions_and_calibration(self):
        memory.record(self.path, dict(self.entry, id="second", result="failed", human="rejected",
                    evaluation={"flagged": False, "human": "defect"}))
        report = insights.reflect(*self.scope, "identity")
        self.assertIn("pop-up", report["next"])
        self.assertIn("second", report["multiple_changes"])
        stats = insights.benchmark(*self.scope)["unlabeled"]
        self.assertEqual(stats["misses"], 1)
        self.assertEqual(stats["false_alarms"], 1)
        self.assertEqual(stats["agreement"], 0)
        self.assertEqual(stats["credits_per_approved_scene"], 4)

    def test_unknown_defect_and_missing_observations(self):
        self.assertIn("learning/discover", insights.reflect(*self.scope, "new")["next"])
        self.assertIsNone(insights.measure([])["first_pass_rate"])
        with self.assertRaises(ValueError):
            insights.replay(*self.scope, [dict(query="repair/identity", expected="repair/identity")])
