import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from drama import checkpoint, routing


class Checkpoints(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = checkpoint.snapshot(routing.read_json(routing.ROOT / "examples/project.json"), {})

    def test_portable_private_ids(self):
        for bad in ("", ".", "..", "../film", "film/2", "D:\\film", "a.", "PRN.txt", "nul", "COM1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                checkpoint.profile(self.root, bad)
        self.assertEqual(checkpoint.profile(self.root, "film-1.2"), self.root / "film-1.2")

    def test_competing_writers_publish_once(self):
        def write(_):
            try:
                checkpoint.save(self.root, "film", self.data, 1)
                return True
            except ValueError as error:
                self.assertIn("Stale", str(error))
                return False

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(write, range(4))), 1)
        self.assertEqual(checkpoint.restore(self.root, "film")["payload"], self.data)
        self.assertEqual(list((self.root / "film").iterdir()), [self.root / "film/00000001.json"])

    def test_write_failure_removes_temporary_file(self):
        with patch("drama.checkpoint.os.fsync", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                checkpoint.save(self.root, "film", self.data, 1)
        self.assertEqual(list((self.root / "film").iterdir()), [])
        checkpoint.save(self.root, "film", self.data, 1)

    def test_changed_script_in_file(self):
        checkpoint.save(self.root, "film", self.data, 1)
        path = self.root / "film/00000001.json"
        data = routing.read_json(path)
        data["payload"]["project"]["script"][0]["text"] = "Changed"
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "script mismatch"):
            checkpoint.restore(self.root, "film")


class ReferenceGuides(unittest.TestCase):
    def test_single_sections(self):
        for route in routing.index():
            if route.startswith(("strategy/", "repair/")):
                guide = routing.topic(route)
                self.assertTrue(guide.startswith("## "), route)
                self.assertNotIn("\n## ", guide)
                self.assertIn("Sources —", guide)
        self.assertIn("0.006", routing.topic("strategy/frame-match"))

    def test_source_range(self):
        with TemporaryDirectory() as tmp, patch.object(routing, "ROOT", Path(tmp)):
            with self.assertRaisesRegex(ValueError, "D.pdf"):
                routing.source("D", 23)
            document = Path(tmp) / "private/sources/D.pdf"
            document.parent.mkdir(parents=True)
            document.touch()
            with patch("subprocess.run") as run:
                run.return_value.stdout = "fixture"
                self.assertEqual(routing.source("D", 23, 24), "fixture")
                self.assertEqual(run.call_args.args[0][-6:], ["-f", "23", "-l", "24", str(document), "-"])
                routing.source("D", 61)
                self.assertEqual(run.call_args.args[0][-5:-2], ["61", "-l", "61"])

    def test_reject_unknown_source_or_page(self):
        for args in [("../D", 1), ("D", 0), ("D", 3, 2), ("D", 62), ("C", 1, 7)]:
            with self.subTest(args=args), self.assertRaisesRegex(ValueError, "range"):
                routing.source(*args)
