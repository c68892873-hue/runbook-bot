import json
import unittest
from pathlib import Path

from runbook_bot.cli import format_hits, main
from runbook_bot.index import Index, parse_runbook, tokens

ROOT = Path(__file__).resolve().parent.parent / "runbooks"


class Tests(unittest.TestCase):
    def test_tokens_drop_stopwords(self):
        self.assertEqual(tokens("The disk is FULL on host-2"), ["disk", "full", "host-2"])

    def test_parse_sections(self):
        secs = parse_runbook(ROOT / "api-5xx.md")
        self.assertEqual([s.heading for s in secs], ["Symptoms", "Steps", "Escalation"])
        self.assertEqual(secs[0].title, "API returning 5xx after a deploy")

    def test_search_ranks_the_obvious_runbook_first(self):
        idx = Index.from_dir(ROOT)
        self.assertEqual(idx.search("disk full")[0][1].title, "Host disk full")
        self.assertEqual(idx.search("5xx after deploy rollback")[0][1].title, "API returning 5xx after a deploy")
        self.assertEqual(idx.search("zzzz"), [])

    def test_format_and_cli(self):
        self.assertIn("No runbook matched", format_hits([]))
        self.assertEqual(main(["--runbooks", str(ROOT), "search", "certificate", "expires"]), 0)


if __name__ == "__main__":
    unittest.main()
