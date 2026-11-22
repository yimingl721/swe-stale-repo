"""CPU-only test of the optional guide-in-prompt exposure condition."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from stale.runner import problem_text

TASK = {"problem_statement": "Fix the bug.",
        "treatment": {"files": [{"path": "TESTING.md", "current": "run pytest\n", "stale": "run nose\n"},
                                {"path": "docs/t.md", "symlink": "../TESTING.md"}]}}


class GuidePromptTests(unittest.TestCase):
    def test_default_prompt_unchanged(self):
        for condition in ("current", "stale", "absent"):
            self.assertEqual(problem_text(TASK, condition, {}), "Fix the bug.")

    def test_guide_appended_only_when_present(self):
        config = {"guide_in_prompt": True}
        self.assertIn("run pytest", problem_text(TASK, "current", config))
        stale = problem_text(TASK, "stale", config)
        self.assertIn("run nose", stale)
        self.assertNotIn("pytest", stale)
        self.assertEqual(stale.count("Repository documentation file"), 1)
        self.assertEqual(problem_text(TASK, "absent", config), "Fix the bug.")


if __name__ == "__main__":
    unittest.main()
