"""The two platforms stay apart (STORY-SAYSO-26)."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(code):
    done = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode:
        raise AssertionError(done.stderr)
    return done.stdout.strip()


class TestImports(unittest.TestCase):
    def test_every_windows_module_imports_without_gi(self):
        code = (
            "import importlib, pkgutil, sys\n"
            "sys.modules['gi'] = None\n"
            "import sayso.win\n"
            "for m in pkgutil.walk_packages(sayso.win.__path__, 'sayso.win.'):\n"
            "    if not m.name.endswith('__main__'):\n"
            "        importlib.import_module(m.name)\n"
            "        print(m.name)\n"
        )
        self.assertEqual(
            set(run(code).splitlines()),
            {
                f"sayso.win.{name}"
                for name in (
                    "host",
                    "keys",
                    "native",
                    "privacy",
                    "processes",
                    "replacer",
                    "text_entry",
                )
            },
        )

    def test_the_linux_entry_point_loads_nothing_of_windows(self):
        code = (
            "import sys\nsys.platform = 'linux'\nimport sayso.main\n"
            "print([m for m in sys.modules "
            "if m.startswith(('sayso.win.', 'gi.repository.Gtk', 'gi.repository.Gdk', "
            "'gi.repository.Adw')) or m == 'sayso.win'])\n"
        )
        self.assertEqual(run(code), "[]")


if __name__ == "__main__":
    unittest.main()
