import tempfile
import unittest
from pathlib import Path

from drama.memory import journal, recall, record
from drama.routing import ROOT, read_json


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "log.jsonl"
        self.entry = read_json(ROOT / "examples/experience.json")

    def test_scopes(self):
        self.assertEqual(record(self.path, self.entry)["status"], "evidence-only")
        self.assertEqual(recall(self.path, "other", "demo", "blocking"), [])
        record(self.path, dict(self.entry, id="trial-002", scope="personal", result="failed"))
        self.assertEqual(recall(self.path, "other", "demo", "blocking")[0]["result"], "failed")
        self.assertFalse(recall(self.path, "other", "demo2", "blocking"))
        self.assertFalse(recall(self.path, "spare-key", "demo", "light"))

    def test_no_silent_approval_or_duplicate(self):
        with self.assertRaises(KeyError):
            record(self.path, dict(self.entry, human="approved"))
        record(self.path, self.entry)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            record(self.path, self.entry)

    def test_limit(self):
        for n in range(8):
            record(self.path, dict(self.entry, id=str(n)))
        self.assertEqual([r["id"] for r in recall(self.path, "spare-key", "demo", "blocking")],
                         ["3", "4", "5", "6", "7"])

    def test_owner_validation(self):
        with self.assertRaises(ValueError):
            journal("../outside")
