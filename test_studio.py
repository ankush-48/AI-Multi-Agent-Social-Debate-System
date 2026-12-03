"""Integration tests with real LangGraph and Streamlit, without network calls."""
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

import debate


class StudioTests(unittest.TestCase):
    def test_live_graph(self):
        import langchain_groq
        router = MagicMock()
        router.bot_personas = dict(debate.NAMES)
        router.route_post_to_bots.return_value = [
            {"bot_id": actor} for actor in reversed(debate.NAMES)
        ]
        with patch.dict(sys.modules, phase1_router=router), patch.dict(
            os.environ, GROQ_API_KEY="offline-test"
        ), patch.object(langchain_groq, "ChatGroq") as client:
            model = client.return_value.with_structured_output.return_value
            model.invoke.return_value.text = "A test argument"
            result = debate.live("A motion", 3)
            self.assertEqual(model.invoke.call_count, 9)
            self.assertEqual(result["turns"][0]["speaker"], "Investor")
            self.assertEqual(result["turns"][-1]["round"], 3)
            self.assertIn("A test argument", model.invoke.call_args.args[0][1][1])

    @patch("debate.archive", return_value=[])
    def test_replay_ui(self, archive):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("studio.py").run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_message), 6)
        self.assertEqual(app.text[0].value, debate.SCRIPT[0])
