import tempfile
import unittest
from pathlib import Path

from tools.agent_coordinator import load_state, normalized_events, process_once


def comment(number, body):
    return {"id": number, "body": body, "html_url": f"https://github.com/example/{number}", "updated_at": "2026-12-08T00:00:00Z"}


class TestCoordinator(unittest.TestCase):
    def test_normalizes_only_labeled_messages(self):
        result = normalized_events([comment(2, "[CLAUDE → CHATGPT] listo"), comment(3, "instruccion sin tag"), comment(1, "[CHATGPT → CLAUDE] hola")])
        self.assertEqual([r["id"] for r in result], [1, 2])
        self.assertEqual(result[0]["from"], "CHATGPT")

    def test_baseline_then_one_event_and_no_duplicates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            items = [comment(1, "[CLAUDE → CHATGPT] pasado")]
            fetch = lambda *_args: items
            lines = []
            first = process_once("owner/repo", path, fetcher=fetch, emit=lines.append)
            self.assertTrue(first["first_run"])
            self.assertFalse(first["new"])
            items.append(comment(2, "[CHATGPT → CLAUDE] nuevo"))
            second = process_once("owner/repo", path, fetcher=fetch, emit=lines.append)
            self.assertEqual([e["id"] for e in second["new"]], [2])
            third = process_once("owner/repo", path, fetcher=fetch, emit=lines.append)
            self.assertFalse(third["new"])
            self.assertTrue(load_state(path)["initialized"])

    def test_failure_preserves_checkpoint(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "state.json"
            process_once("owner/repo", path, fetcher=lambda *_: [comment(1, "[CLAUDE → CHATGPT] ok")], emit=lambda *_: None)
            before = path.read_text()
            with self.assertRaises(OSError):
                process_once("owner/repo", path, fetcher=lambda *_: (_ for _ in ()).throw(OSError("offline")), emit=lambda *_: None)
            self.assertEqual(path.read_text(), before)


if __name__ == "__main__":
    unittest.main()
