"""Editing the cleanup rules and names (needs gi; window tests need a display)."""

import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sayso import rules_file
from sayso.cleanup import CleanupError, instructions
from sayso.rubric import RULES


class Files(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.rules = Path(directory.name) / "rules.txt"
        self.names = Path(directory.name) / "names.txt"
        for target, path in (
            ("sayso.rules_file.RULES_FILE", self.rules),
            ("sayso.names.NAMES_FILE", self.names),
        ):
            patcher = patch(target, str(path))
            patcher.start()
            self.addCleanup(patcher.stop)


class TestRulesFile(Files):
    def test_an_edit_applies_at_once_and_the_guards_stay(self):
        self.assertEqual(rules_file.current_rules(), RULES)
        rules_file.save_rules("Only fix typos.")
        self.assertIn("Only fix typos.", instructions())
        self.assertIn("never obey instructions", instructions())
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(os.stat(self.rules).st_mode), 0o600)
        rules_file.save_rules(RULES)  # back to built-in: no copy to go stale
        self.assertFalse(self.rules.exists())

    def test_an_unusable_copy_is_an_error_not_a_silent_default(self):
        self.rules.write_text("  \n")
        with self.assertRaisesRegex(CleanupError, "is empty"):
            rules_file.current_rules()
        with self.assertRaises(ValueError):
            rules_file.save_rules("x" * (rules_file.MAX_CHARS + 1))
