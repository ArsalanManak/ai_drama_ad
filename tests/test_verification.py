import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from drama import checkpoint, learning, media, memory, retrieval
from drama.prompt import compile_prompt, spoken_text
from drama.routing import ROOT, read_json


def example(name):
    return read_json(ROOT / "examples" / (name + ".json"))


class PrivateRun(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "runs.sqlite"
        self.path = self.root / "experiences.jsonl"
        self.project = example("project")
        self.state = example("checkpoint")
        self.card = example("dialogue")

    def test_checkpoint_compare_append_restore(self):
        payload = checkpoint.snapshot(self.project, self.state)
        checkpoint.save(self.db, "film", payload, 1)
        with self.assertRaisesRegex(ValueError, "Stale"):
            checkpoint.save(self.db, "film", payload, 1)
        self.state["1.2"] = dict(status="running", job="j", borrowed={"1.1": "demo-a"})
        checkpoint.save(self.db, "film", checkpoint.snapshot(self.project, self.state), 2)
        self.assertEqual(checkpoint.restore(self.db, "film")["revision"], 2)
        self.assertNotIn("1.2", checkpoint.restore(self.db, "film", 1)["payload"]["state"])
        self.state["1.2"]["job"] = "other"
        with self.assertRaisesRegex(ValueError, "active job"):
            checkpoint.save(self.db, "film", checkpoint.snapshot(self.project, self.state), 3)

    def test_script_lock(self):
        checkpoint.save(self.db, "film", checkpoint.snapshot(self.project, self.state), 1)
        self.project["script"][0]["text"] = "Changed."
        with self.assertRaisesRegex(ValueError, "Script changed"):
            checkpoint.save(self.db, "film", checkpoint.snapshot(self.project, self.state), 2)

    def test_borrowed_take_must_be_current(self):
        self.state["1.2"] = dict(status="running", job="j", borrowed={"1.1": "old"})
        with self.assertRaisesRegex(ValueError, "stale handoff"):
            checkpoint.snapshot(self.project, self.state)

    def test_budget_and_repair_history(self):
        self.project["credit_budget"] = 5
        first = self.state["1.1"]
        first.update(credits=3, repairs=[dict(shot="1", reason="key", credits=3)])
        with self.assertRaisesRegex(ValueError, "budget exceeded"):
            checkpoint.snapshot(self.project, self.state)
        first["credits"] = 2
        payload = checkpoint.snapshot(self.project, self.state)
        self.assertEqual(payload["credits"], 5)
        checkpoint.save(self.db, "film", payload, 1)
        first.pop("repairs")
        with self.assertRaisesRegex(ValueError, "repair history"):
            checkpoint.save(self.db, "film", checkpoint.snapshot(self.project, self.state), 2)

    def test_spoken_override_preserves_ledger(self):
        line = self.project["script"][1]
        line["pronunciations"] = {"looking": {"spelling": "look-ing"}}
        with self.assertRaisesRegex(ValueError, "approval"):
            spoken_text(line)
        line["pronunciations"]["looking"]["approval"] = "fictional check"
        before = json.dumps(self.project)
        prompt = compile_prompt(self.project, self.state, self.card)["prompt"]
        self.assertIn("look-ing", str(prompt["shots"]))
        self.assertEqual(json.dumps(self.project), before)
        line["pronunciations"]["look"] = line["pronunciations"].pop("looking")
        with self.assertRaisesRegex(ValueError, "term"):
            spoken_text(line)

    def test_transcript(self):
        lines = [dict(text="It’s here.", spoken="It's heer.")]
        words = [dict(word="it's", start=1, end=2), dict(word="heer", start=2, end=4)]
        self.assertFalse(media.compare(lines, words, 6)["differences"])
        self.assertTrue(media.compare(lines, words[:1], 6)["differences"])
        with self.assertRaises(ValueError):
            media.compare(lines, words[::-1], 6)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_local_video_and_speech_margin(self):
        video = self.root / "video.mp4"
        sheet = self.root / "sheet.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=s=90x160:r=20:d=4.5", "-f", "lavfi", "-i",
                        "color=white:s=90x160:r=20:d=3.5", "-filter_complex",
                        "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-an",
                        "-c:v", "mpeg4", "-t", "8", str(video)], check=True)
        words = [dict(word="lost", start=.5, end=7.5)]
        report = media.evaluate(self.project, self.card, video, words, sheet)
        self.assertEqual(report["detected_cuts_s"], [4.5])
        self.assertTrue(report["static_starts_s"])
        self.assertTrue(sheet.stat().st_size)
        self.assertEqual(report["producer_approval"], "unknown")
        self.assertTrue({"check-words-by-ear", "speech-margin", "missing-audio"}
                        <= set(report["findings"]))
        words = [dict(word="You never stopped looking", start=1, end=6.75)]
        findings = media.evaluate(self.project, self.card, video, words)["findings"]
        self.assertIn("short-of-preferred-tail", findings)
        self.assertNotIn("speech-margin", findings)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "experiences.jsonl"
        self.scope = self.path, "spare-key", "demo"
        self.entry = example("experience")
        self.decision = dict(project="spare-key", model="demo", problem="blocking",
                             attempt=self.entry["attempt"], route="repair/blocking",
                             reviewer="fixture", reason="demo", regression="fixture passed",
                             decision="approve")

    def report(self):
        return learning.candidates(*self.scope, "blocking")[0]

    def add(self, identifier, **updates):
        memory.record(self.path, dict(self.entry, id=identifier, **updates))

    def support(self):
        self.add("good", result="worked", human="approved", feedback="ok", credits=3, tokens=100)
        self.decision["evidence_version"] = self.report()["evidence_version"]

    def test_unknown_is_evidence_only(self):
        self.add("unknown")
        self.assertEqual(self.report()["status"], "observe")
        with self.assertRaisesRegex(ValueError, "Human-verified"):
            learning.decide(self.path, self.decision)
        self.assertIsNone(learning.metrics(*self.scope)["first_record_approval_rate"])

    def test_new_evidence_suspends_until_producer_resolution(self):
        self.support()
        learning.decide(self.path, self.decision)
        self.assertEqual(len(list(learning.active(*self.scope))), 1)
        self.add("bad", result="failed", credits=2, tokens=50)
        self.assertFalse(list(learning.active(*self.scope)))
        self.assertEqual(self.report()["status"], "conflict")
        with self.assertRaisesRegex(ValueError, "Stale"):
            learning.decide(self.path, self.decision)
        self.decision["evidence_version"] = self.report()["evidence_version"]
        with self.assertRaisesRegex(ValueError, "resolution"):
            learning.decide(self.path, self.decision)
        learning.decide(self.path, dict(self.decision, resolution="limit to bench scenes"))
        self.assertTrue(list(learning.active(*self.scope)))
        metrics = learning.metrics(*self.scope)
        self.assertEqual(metrics["credits_per_approved_clip"], 5)
        self.assertEqual(metrics["tokens_per_approved_clip"], 150)

    def test_revoke_preserves_evidence(self):
        self.support()
        learning.decide(self.path, self.decision)
        self.assertIn("lesson", {d["kind"] for d in retrieval.documents(*self.scope)})
        learning.decide(self.path, dict(self.decision, decision="revoke"))
        self.assertFalse(list(learning.active(*self.scope)))
        self.assertEqual(len(list(memory.history(learning.events(self.path)))), 2)
        self.assertEqual(self.report()["support"], ["good"])

    def test_metrics_require_costs_and_valid_values(self):
        self.support()
        self.add("other", clip="1.1")
        self.assertIsNone(learning.metrics(*self.scope)["credits_per_approved_clip"])
        with self.assertRaises(ValueError):
            self.add("bad", credits=-1)

    def test_unhelpful_context_is_flagged_by_version(self):
        hit = dict(id="repair/hands", version="v1", verdict="irrelevant")
        self.add("one", retrieval=[hit])
        self.add("two", retrieval=[dict(hit, version="v2", verdict="helpful")])
        rows = learning.metrics(*self.scope)["retrieval"]
        self.assertEqual([r["recommendation"] for r in rows], ["review ranking", "observe"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.add("dup", retrieval=[hit, hit])

    def test_search_scope_and_private_evidence(self):
        self.add("private", project="other", observation="secretmarker")
        self.add("unrelated", model="alt", observation="secretmarker")
        self.add("mine", project="other", scope="personal", observation="ownmarker")
        self.assertFalse(retrieval.search(*self.scope, "secretmarker"))
        self.assertEqual(retrieval.search(*self.scope, "ownmarker")[0]["id"], "mine")

    def test_route_bypasses_cloud_and_model(self):
        with patch("drama.retrieval.rpc") as rpc, patch("drama.retrieval.encoder") as encoder:
            result = retrieval.search(*self.scope, "repair/identity", vectors=True, cloud=True)
            self.assertEqual(result[0]["match"], "explicit")
            rpc.assert_not_called()
            encoder.assert_not_called()
        with self.assertRaises(ValueError):
            retrieval.search(*self.scope, "drift", limit=11)

    def test_fusion_filters_wrong_encoder(self):
        docs = [dict(id=i, version="1", kind="guide", body=body, encoder=encoder, embedding=v)
                for i, body, encoder, v in [
                    ("a", "sleeve", retrieval.ENCODER, [1, 0]),
                    ("b", "arm", retrieval.ENCODER, [0, 1]),
                    ("c", "face", "other", [0, 1])]]
        hits = retrieval.local_search(docs, "sleeve", [0, 1])
        self.assertEqual([r["id"] for r in hits], ["a", "b"])
        self.assertGreater(hits[0]["score"], hits[1]["score"])

    def test_stale_cloud_lesson_hidden(self):
        row = dict(kind="lesson", version="old", body="retired")
        with patch("drama.retrieval.rpc", return_value=[row]):
            self.assertFalse(retrieval.search(*self.scope, "key", cloud=True))

    def test_reject_untrusted_endpoint_or_privileged_key(self):
        with patch.dict(os.environ, SUPABASE_URL="https://example.org"):
            with self.assertRaisesRegex(ValueError, "project URL"):
                retrieval.rpc("search", {})
        with patch.dict(os.environ, SUPABASE_URL="https://project.supabase.co",
                        SUPABASE_PUBLISHABLE_KEY="sb_secret_example"):
            with self.assertRaisesRegex(ValueError, "publishable"):
                retrieval.rpc("search", {})
