import io
import json
import os
import sys
import unittest
from types import SimpleNamespace
from urllib.error import HTTPError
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
            patch("dotenv.dotenv_values", return_value={}),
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
            patch("dotenv.dotenv_values", return_value={}),
            patch.dict(os.environ, OPENAI_API_KEY="dummy", TAVILY_API_KEY="dummy"),
        ):
            self.submit()
            self.assertIn("Dataset", self.app.markdown[-1].value)
            self.assertTrue(self.app.get("download_button"))
            outputs.pop()
            self.submit()
            self.assertTrue(self.app.error)
            self.assertFalse(self.app.get("download_button"))


    def test_gemini_success_and_invalid_retry(self):
        self.app.radio[0].set_value("Gemini").run()
        pilots = [dict(title=title, experiment="Test with staff", data="Sales", measure="Time saved")
                  for title in ("Forecast orders", "Review returns")]

        def response(items):
            candidate = {"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(items)}]}}
            return io.BytesIO(json.dumps({"candidates": [candidate]}).encode())

        with (
            patch.dict(os.environ, {"GEMINI_API_KEY": "synthetic"}, clear=True),
            patch("src.gemini.urlopen", side_effect=[response(pilots), response(pilots[:1])]) as send,
        ):
            self.submit()
            request = send.call_args.args[0]
            self.assertEqual(request.get_header("X-goog-api-key"), "synthetic")
            self.assertNotIn("synthetic", request.full_url)
            self.assertIn(b"Northwind Market", request.data)
            content = self.app.markdown[-1].value
            for phrase in ("Gemini", "No web research", "Forecast orders", "Review returns", "Time saved"):
                self.assertIn(phrase, content)
            self.assertTrue(self.app.get("download_button"))
            self.app.run()
            self.assertEqual(send.call_count, 1)
            self.submit()
            self.assertIn("incomplete", self.app.error[0].value)
            self.assertFalse(self.app.get("download_button"))

    def test_gemini_missing_key(self):
        self.app.radio[0].set_value("Gemini").run()
        with (
            patch.dict(os.environ, {}, clear=True),
            patch("dotenv.dotenv_values", return_value={}),
            patch("streamlit.secrets", {}),
            patch("src.gemini.urlopen") as send,
        ):
            self.submit()
            send.assert_not_called()
            self.assertIn("GEMINI_API_KEY", self.app.error[0].value)

    def test_gemini_errors(self):
        self.app.radio[0].set_value("Gemini").run()
        for failure, message in [
            (HTTPError("", 429, "synthetic", {}, None), "quota"),
            (HTTPError("", 403, "synthetic", {}, None), "rejected"),
            (TimeoutError("synthetic"), "reach Gemini"),
        ]:
            with (
                patch.dict(os.environ, {}, clear=True),
                patch("dotenv.dotenv_values", return_value={}),
                patch("streamlit.secrets", {"GEMINI_API_KEY": "synthetic"}),
                patch("src.gemini.urlopen", side_effect=failure),
            ):
                self.submit()
                self.assertIn(message, self.app.error[0].value)
                self.assertNotIn("synthetic", self.app.error[0].value)
                self.assertFalse(self.app.get("download_button"))
