import unittest
from copy import deepcopy

from drama.plan import plan
from drama.prompt import compile_prompt
from drama.routing import ROOT, index, read_json, topic


class Production(unittest.TestCase):
    def setUp(self):
        self.p = read_json(ROOT / "examples/project.json")
        self.s = read_json(ROOT / "examples/checkpoint.json")
        self.c = read_json(ROOT / "examples/dialogue.json")

    def build(self):
        return compile_prompt(self.p, self.s, self.c)

    def test_links(self):
        for key in index():
            with self.subTest(key=key):
                self.assertTrue(topic(key).strip())
        self.assertNotIn("## Positions jump", topic("repair/identity"))
        with self.assertRaises(ValueError):
            topic("repair/../../private")

    def test_first_batch_and_same_day(self):
        rows = plan(self.p, {})["clips"]
        self.assertEqual([k for k in rows if rows[k]["status"] == "ready"], ["1.1", "4"])
        self.assertEqual(rows["3"]["blocked_by"], ["2:look"])
        self.assertEqual([v["route"] for v in rows.values()], list("ACDAAB"))
        self.p["clips"][4]["same_day"]["reason"] = ""
        with self.assertRaisesRegex(ValueError, "reasoning"):
            plan(self.p, {})

    def test_approval_targets_one_chain_only(self):
        del self.s["1.1"]["approval"]
        rows = plan(self.p, self.s)["clips"]
        self.assertEqual(rows["1.1"]["status"], "awaiting-approval")
        self.assertEqual(rows["1.2"]["blocked_by"], ["1.1:producer-approval"])
        self.assertEqual(rows["5"]["status"], "ready")
        with self.assertRaisesRegex(ValueError, "producer-approval"):
            self.build()

    def test_wrong_take(self):
        self.s["1.1"]["take"] = "replacement"
        with self.assertRaisesRegex(ValueError, "approval"):
            self.build()

    def test_room_only_needs_first_good_view(self):
        self.p["clips"].append(dict(id="6", places=["shop", "stop"], lines=[]))
        rows = plan(self.p, self.s)["clips"]
        self.assertEqual(rows["5"]["status"], "ready")
        self.assertEqual(rows["6"]["blocked_by"], ["4:empty:stop"])
        self.assertEqual(rows["2"]["blocked_by"], ["1.2:handoff"])

    def test_no_skipping_chain(self):
        self.p["clips"][2]["continues"] = "1.1"
        with self.assertRaisesRegex(ValueError, "tail"):
            plan(self.p, self.s)

    def test_two_repairs_across_different_shots(self):
        shots = [dict(shot=str(n), reason="object drift") for n in range(3)]
        self.s["1.2"] = dict(status="repair", repairs=shots[:2])
        self.assertEqual(plan(self.p, self.s)["clips"]["1.2"]["status"], "report")
        self.s["1.2"]["repairs"] = shots
        with self.assertRaisesRegex(ValueError, "two repairs"):
            plan(self.p, self.s)

    def test_live_job(self):
        self.s["1.2"] = dict(status="running", job="local-test")
        with self.assertRaisesRegex(ValueError, "running"):
            self.build()

    def test_script_order(self):
        self.p["clips"][0]["lines"] = ["L2"]
        with self.assertRaisesRegex(ValueError, "script order"):
            plan(self.p, {})
        self.setUp()
        self.c["shots"][0]["lines"] = []
        with self.assertRaisesRegex(ValueError, "line IDs"):
            self.build()

    def test_exact_dialogue_and_fields(self):
        result = self.build()
        out = result["prompt"]
        self.assertIn('"You never stopped looking."', out["shots"][0])
        self.assertEqual(list(out)[:3], ["style", "wardrobe", "reference_images"])
        self.assertNotIn("environment", out)
        self.assertNotIn("elements", out)
        self.assertIn("15% to 85%", out["framing"])
        self.assertIn("indigo denim", out["shots"][0])
        self.assertEqual(result["warnings"], [])

    def test_framing_override(self):
        self.p["safe_height"] = [20, 70]
        self.assertIn("20% to 70%", self.build()["prompt"]["framing"])

    def test_face_collision(self):
        self.c["cast"]["Jo"]["element"] = "extra"
        with self.assertRaisesRegex(ValueError, "one face"):
            self.build()

    def test_wardrobe_and_frame_checks(self):
        self.c["images"][2]["clothes_only"] = False
        with self.assertRaisesRegex(ValueError, "clothes-only"):
            self.build()
        self.c["images"][2]["clothes_only"] = True
        self.c["images"][0]["corrected"] = False
        with self.assertRaisesRegex(ValueError, "corrected full frame"):
            self.build()

    def test_first_visit_excludes_plates(self):
        self.c["clip"] = "1.1"
        self.c["images"] = self.c["images"][2:]
        self.c["cast"]["Jo"]["element"] = "jo-first"
        self.c["environment"] = "An old repair shop with flaking green paint."
        self.c["shots"][0]["lines"] = ["L1"]
        self.s = {}
        self.assertIn("environment", self.build()["prompt"])
        self.c["images"].append(dict(id="room", role="room", empty=True, checked=True,
                                     corrected=True, full_frame=True, job="shop", **{"for": "shop"}))
        with self.assertRaisesRegex(ValueError, "cleaned location"):
            self.build()

    def test_return_requires_clean_room(self):
        self.c["clip"] = "5"
        self.c["shots"][0]["lines"] = []
        self.c["images"] = self.c["images"][2:]
        self.c["cast"]["Jo"]["element"] = "jo-later"
        with self.assertRaisesRegex(ValueError, "cleaned location"):
            self.build()
        self.c["images"].append(dict(id="room", role="room", empty=True, checked=True,
                                     corrected=True, full_frame=True, job="shop", **{"for": "shop"}))
        self.assertIn("elements", self.build()["prompt"])

    def test_action_must_refresh_setup(self):
        self.s["1.2"] = deepcopy(self.s["1.1"])
        del self.s["1.2"]["approval"]
        self.c["clip"] = "2"
        self.c["shots"][0]["lines"] = []
        with self.assertRaisesRegex(ValueError, "last usable"):
            self.build()
        self.c["images"][0]["last_usable"] = True
        self.assertIn("shots", self.build()["prompt"])

    def test_handoff(self):
        for field in ("color", "lighting", "setting", "start"):
            with self.subTest(field=field):
                self.c[field] += " Changed."
                with self.assertRaises(ValueError):
                    self.build()
                self.c[field] = self.c[field].removesuffix(" Changed.")
        self.c["shots"][0]["view"] = self.s["1.1"]["last_view"]
        with self.assertRaisesRegex(ValueError, "fresh"):
            self.build()

    def test_negative_only_in_locked_line(self):
        self.c["shots"][0]["action"] = "Do not move."
        with self.assertRaisesRegex(ValueError, "positive"):
            self.build()

    def test_spoken_margins(self):
        self.c["shots"] = self.c["shots"][:1]
        self.c["shots"][0]["end"] = self.c["seconds"] = 4
        self.p["script"][1]["performed_s"] = 2
        self.assertIn("1.5", self.build()["warnings"][0])
        self.p["script"][1]["performed_s"] = 2.1
        with self.assertRaisesRegex(ValueError, "margins"):
            self.build()

    def test_product_lens(self):
        self.c["product"] = "Ivory carton, twelve centimeters high."
        self.c["images"].append(dict(id="pack", role="product", checked=True, job="defines the label."))
        shot = self.c["shots"][0]
        shot["product"] = "Carton in Jo's left hand at chest height."
        self.assertIn("Deep focus", self.build()["prompt"]["shots"][0])
        shot["mm"] = 85
        with self.assertRaisesRegex(ValueError, "35–50"):
            self.build()

    def test_timing_and_limits(self):
        self.c["shots"][-1]["end"] = 7
        with self.assertRaisesRegex(ValueError, "fill"):
            self.build()
        self.p["model"]["max_s"] = 6
        with self.assertRaisesRegex(ValueError, "duration"):
            self.build()

    def test_style_and_motion(self):
        self.c["style"] = "Slow cinematic film"
        with self.assertRaisesRegex(ValueError, "concrete"):
            self.build()

    def test_running_job_cannot_be_reused(self):
        self.s["1.2"] = self.s["4"] = dict(status="running", job="same-job")
        with self.assertRaisesRegex(ValueError, "Job assigned"):
            plan(self.p, self.s)
