import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from discover_insights import DiscoveryError


class DiscoveryTabTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(Path(__file__).with_name("dashboard.py"))).run()

    def submit(self, model, question):
        self.app.selectbox[0].set_value(model)
        self.app.text_area[0].set_value(question)
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        return [element.value for element in self.app.markdown]

    @patch("discover_insights.ask_model")
    def test_compares_only_responses_to_the_same_question(self, ask_model):
        ask_model.side_effect = [
            ("32B discovery result", 8.0, None),
            ("Small discovery result", 2.0, None),
            ("Small return rate answer", 1.0, None),
        ]
        self.submit("qwen2.5-coder:32b", "   ")
        first_args = ask_model.call_args.args
        self.assertEqual(first_args[:2], ("local", "qwen2.5-coder:32b"))
        self.assertEqual(first_args[3], "")

        comparison = self.submit("qwen2.5-coder:1.5b", "")
        self.assertIn("32B discovery result", comparison)
        self.assertIn("Small discovery result", comparison)

        answer = self.submit("qwen2.5-coder:1.5b", "Are late orders returned more often?")
        self.assertIn("Small return rate answer", answer)
        self.assertNotIn("32B discovery result", answer)
        self.assertNotIn("Small discovery result", answer)
        self.assertEqual(ask_model.call_args.args[2:], (first_args[2], "Are late orders returned more often?"))
        self.assertIn("Return rate 32.0% when late vs 7.0% when on time", answer)

    @patch("discover_insights.ask_model", side_effect=DiscoveryError("Open the Ollama app, then try again."))
    def test_shows_model_error_without_a_successful_response(self, _ask_model):
        self.submit("qwen2.5-coder:32b", "What happened to sales?")
        self.assertEqual(self.app.error[0].value, "Open the Ollama app, then try again.")
        self.assertNotIn(("What happened to sales?", "qwen2.5-coder:32b"), self.app.session_state["discovery_results"])


if __name__ == "__main__":
    unittest.main()
