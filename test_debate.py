import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
import debate as d


class DebateTests(unittest.TestCase):
    def test_rounds(self):
        turns = d.replay()["turns"]
        self.assertEqual([t["round"] for t in turns], [1, 1, 1, 2, 2, 2])
        self.assertEqual([t["speaker"] for t in turns], list(d.NAMES.values()) * 2)

    def test_context(self):
        turns = d.replay()["turns"]
        selected = d.context(turns, "unblock")
        self.assertEqual(len(selected), 3)
        self.assertEqual(selected[-1], turns[-1])
        self.assertIn(turns[0], selected)

    def test_invalid_output(self):
        for text in ["  ", "a" * 1201]:
            with self.assertRaises(ValueError):
                d.advance("topic", list(d.NAMES), [], lambda *_: text, [])

    def test_routing(self):
        order = list(reversed(d.NAMES))
        turns = d.advance("topic", order, [], lambda actor, data: actor, [])
        self.assertEqual(turns[0]["speaker"], "Investor")
        with self.assertRaises(ValueError):
            d.advance("topic", ["Bot_A"] * 3, [], None, [])

    def test_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            self.assertEqual(d.archive(path=path), [])
            d.archive(d.replay(), path)
            self.assertEqual(d.archive(path=path), [d.replay()])

    @patch("debate.urlopen")
    def test_search(self, get):
        response = MagicMock()
        get.return_value.__enter__.return_value = response
        response.read.return_value = b'["x",["A","B"],[],["https://en.wikipedia.org/wiki/A","invalid"]]'
        self.assertEqual(len(d.research("a & b")), 1)
        self.assertIn("a+%26+b", get.call_args.args[0].full_url)
