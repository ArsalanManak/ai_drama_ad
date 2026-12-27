import ast
import json
import re
import unittest

from drama.routing import PAGES, guide, index, topic


class Playbooks(unittest.TestCase):
    def test_complete_page_sequences(self):
        books = {key for key in index() if key.startswith("full/")}
        self.assertEqual(books, {"full/" + code for code in "DABCTXY"})
        for key in books:
            book = guide(key)
            markers = re.findall(r"^## Page (\d+)$", book, re.M)
            self.assertEqual(list(map(int, markers)), list(range(1, PAGES[key[-1]] + 1)))
            for n, page in enumerate(re.split(r"^## Page \d+$", book, flags=re.M)[1:], 1):
                self.assertTrue(page.strip(), (key, n))
                self.assertEqual(page.count("~~~") % 2, 0, (key, n))

    def test_all_tasks_expand_and_brief_is_available(self):
        for key in index():
            if key.startswith(("production/", "strategy/", "repair/")):
                with self.subTest(route=key):
                    short = guide(key, brief=True)
                    self.assertEqual(short, topic(key))
                    detailed = guide(key)
                    self.assertIn(topic("workflow/decisions"), detailed)
                    self.assertIn("## Page ", detailed)
                    sources = next(line for line in short.splitlines()
                                   if line.startswith("**Full source pages**"))
                    expected = sources.count("#page-")
                    self.assertGreater(expected, 0)
                    self.assertEqual(expected, len(re.findall(r"^# [DABCTXY] · .*\.md$", detailed, re.M)))

    def test_copyable_examples(self):
        for key in ("full/D", "full/T", "full/Y"):
            book = guide(key)
            blocks = re.findall(r"~~~json\n(.*?)\n~~~", book, re.S)
            self.assertEqual(len(blocks), 1)
            card = json.loads(blocks[0])
            self.assertTrue(card["shots"])
            if key == "full/D":
                self.assertEqual(list(card)[:2], ["style", "wardrobe"])
        code = re.findall(r"~~~python\n(.*?)\n~~~", guide("strategy/frame-match"), re.S)
        self.assertEqual(len(code), 1)
        ast.parse(code[0])

    def test_conflicting_examples_keep_the_producer_decisions(self):
        prompt = guide("production/prompt")
        self.assertIn("immediately follows style", prompt)
        self.assertIn("Ask the producer for a compliant alternative before resubmitting",
                      guide("production/review"))
        self.assertIn("Historical reference only", guide("full/D"))
