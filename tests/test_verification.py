import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from drama import checkpoint, media
from drama.prompt import compile_prompt, spoken_text
from drama.routing import ROOT, read_json


def example(name):
    return read_json(ROOT / "examples" / (name + ".json"))


class PrivateRun(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.folder = self.root / "checkpoints"
        self.project = example("project")
        self.state = example("checkpoint")
        self.card = example("dialogue")

    def test_checkpoint_compare_append_restore(self):
        payload = checkpoint.snapshot(self.project, self.state)
        checkpoint.save(self.folder, "film", payload, 1)
        with self.assertRaisesRegex(ValueError, "Stale"):
            checkpoint.save(self.folder, "film", payload, 1)
        self.state["1.2"] = dict(status="running", job="j", borrowed={"1.1": "demo-a"})
        checkpoint.save(self.folder, "film", checkpoint.snapshot(self.project, self.state), 2)
        self.assertEqual(checkpoint.restore(self.folder, "film")["revision"], 2)
        self.assertNotIn("1.2", checkpoint.restore(self.folder, "film", 1)["payload"]["state"])
        self.state["1.2"]["job"] = "other"
        with self.assertRaisesRegex(ValueError, "active job"):
            checkpoint.save(self.folder, "film", checkpoint.snapshot(self.project, self.state), 3)

    def test_script_lock(self):
        checkpoint.save(self.folder, "film", checkpoint.snapshot(self.project, self.state), 1)
        self.project["script"][0]["text"] = "Changed."
        with self.assertRaisesRegex(ValueError, "Script changed"):
            checkpoint.save(self.folder, "film", checkpoint.snapshot(self.project, self.state), 2)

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
        checkpoint.save(self.folder, "film", payload, 1)
        first.pop("repairs")
        with self.assertRaisesRegex(ValueError, "repair history"):
            checkpoint.save(self.folder, "film", checkpoint.snapshot(self.project, self.state), 2)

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
