"""Tests for the Farmer Advisor engine and API.

Run: python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import advisor


class KnowledgeBaseTests(unittest.TestCase):
    def test_base_has_at_least_30_topics(self):
        self.assertGreaterEqual(len(advisor.TOPICS), 30)

    def test_six_crops_plus_general_present(self):
        crops = {t["crop"] for t in advisor.TOPICS}
        for crop in ("paddy", "wheat", "cotton", "tomato", "onion", "maize", "general"):
            self.assertIn(crop, crops)

    def test_every_topic_is_complete(self):
        for topic in advisor.TOPICS:
            self.assertTrue(topic["keywords"], topic["id"])
            self.assertGreaterEqual(len(topic["steps"]), 3, topic["id"])
            self.assertTrue(topic["escalation"], topic["id"])

    def test_required_general_topics_exist(self):
        ids = {t["id"] for t in advisor.TOPICS}
        for needed in (
            "soil-health",
            "monsoon-planning",
            "drip-irrigation",
            "compost",
            "storage-pests",
            "crop-insurance-pmfby",
            "kisan-credit-card",
        ):
            self.assertIn(needed, ids)


class MatchingTests(unittest.TestCase):
    def test_paddy_pest_question_matches_paddy_pest(self):
        topic = advisor.match_question("stem borer is damaging my paddy crop")
        self.assertIsNotNone(topic)
        self.assertEqual(topic["id"], "paddy-pest")
        answer = advisor.answer_question("stem borer is damaging my paddy crop")
        self.assertIn("1.", answer)
        self.assertIn("Caution:", answer)

    def test_wheat_fertilizer_question_matches(self):
        topic = advisor.match_question("how much fertilizer dose for my wheat")
        self.assertIsNotNone(topic)
        self.assertEqual(topic["id"], "wheat-fertilizer")

    def test_rice_alias_prefers_paddy_topics(self):
        topic = advisor.match_question("rice leaves have spots and disease")
        self.assertIsNotNone(topic)
        self.assertEqual(topic["crop"], "paddy")

    def test_unmatched_question_gets_honest_fallback(self):
        topic = advisor.match_question("how do I repair my tractor engine gearbox")
        self.assertIsNone(topic)
        answer = advisor.answer_question("how do I repair my tractor engine gearbox")
        self.assertIn("will not guess", answer)
        self.assertIn("Crops I cover", answer)


class SeasonTests(unittest.TestCase):
    def test_tomato_in_june(self):
        result = advisor.season_info("tomato", 6)
        self.assertIsNotNone(result)
        stage, topics = result
        self.assertIn("Transplanting", stage)
        self.assertEqual(len(topics), 3)
        self.assertEqual(topics[0]["id"], "tomato-fertilizer")

    def test_season_accepts_alias_and_bad_input(self):
        self.assertIsNotNone(advisor.season_info("corn", 8))
        self.assertIsNone(advisor.season_info("banana", 6))
        self.assertIsNone(advisor.season_info("tomato", 13))


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module

        cls.client = app_module.app.test_client()

    def test_ask_endpoint(self):
        resp = self.client.post("/ask", json={"question": "whitefly is troubling my cotton"})
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body["matched"])
        self.assertEqual(body["topic"], "Cotton sucking pests: whitefly, jassids and thrips")

    def test_season_endpoint(self):
        resp = self.client.post("/season", json={"crop": "tomato", "month": 6})
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertIn("Transplanting", body["stage"])
        self.assertEqual(len(body["topics"]), 3)

    def test_ask_endpoint_rejects_empty(self):
        resp = self.client.post("/ask", json={})
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
