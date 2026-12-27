import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.report import suggestions


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file("app.py").run()

    def submit(self, company="Northwind Market", industry="Retail"):
        self.app.text_input[0].set_value(company)
        self.app.text_input[1].set_value(industry)
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)

    def test_local_report_and_validation(self):
        with patch.dict(sys.modules, {"crewai": None, "tavily": None}):
            self.submit()
            content = self.app.markdown[-1].value
            for phrase in ("Northwind Market", "Flag likely stockouts", "Data needed",
                           "Measure", "No web research", "Draft answers"):
                self.assertIn(phrase, content)
            self.assertEqual(len(self.app.get("download_button")), 1)
            self.app.run()
            self.assertEqual(self.app.markdown[-1].value, content)
            self.submit(company="  ")
            self.assertTrue(self.app.error)
            self.assertFalse(self.app.get("download_button"))

    def test_all_industries(self):
        for industry, keyword in [("Healthcare", "appointment"), ("Finance", "documents"),
                                  ("Logistics", "deliveries"), ("Manufacturing", "inspections")]:
            self.submit(industry=industry)
            self.assertIn(keyword, self.app.markdown[-1].value)

    def test_industry_matching(self):
        self.assertIn("equipment", suggestions("AutoMotive parts")[0][0])
        self.assertIn("customer issues", suggestions("Publishing")[0][0])

    def test_local_failure(self):
        with patch("src.report.local_sections", side_effect=ValueError):
            self.submit()
            self.assertIn("local report", self.app.error[0].value)
            self.assertFalse(self.app.get("download_button"))

    def test_missing_keys(self):
        self.app.radio[0].set_value("Live research").run()
        with (
            patch.dict(os.environ, {}, clear=True),
            patch("dotenv.load_dotenv"),
            patch("streamlit.secrets", {}),
        ):
            self.submit()
        self.assertIn("TAVILY_API_KEY", self.app.error[0].value)
        self.assertFalse(self.app.get("download_button"))

    def test_live_report(self):
        self.app.radio[0].set_value("Live research").run()
        outputs = [SimpleNamespace(raw=value) for value in ("Market", "Pilot", "Dataset")]
        fake = SimpleNamespace(crew=lambda *args: {"tasks_output": outputs})
        with (
            patch.dict(sys.modules, {"src.main": fake}),
            patch("dotenv.load_dotenv"),
            patch.dict(os.environ, OPENAI_API_KEY="dummy", TAVILY_API_KEY="dummy"),
        ):
            self.submit()
            self.assertIn("Dataset", self.app.markdown[-1].value)
            self.assertTrue(self.app.get("download_button"))
            outputs.pop()
            self.submit()
            self.assertTrue(self.app.error)
            self.assertFalse(self.app.get("download_button"))

