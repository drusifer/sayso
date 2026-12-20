"""Import boundaries are checked in fresh interpreters, without GUI state."""

import subprocess
import sys
import unittest


class TestParityImports(unittest.TestCase):
    def run_script(self, code):
        completed = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            check=False,
            timeout=15,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_controller_and_talk_decisions_need_no_gui_bindings(self):
        self.run_script("""
import sys
sys.modules['gi'] = None
sys.modules['PySide6'] = None
from sayso import controller, talk_mode
assert controller.state_view(False, None, False, False).title == 'Mic off'
""")

    def test_qt_process_dependencies_never_import_gtk(self):
        self.run_script("""
import sys
from importlib.abc import MetaPathFinder
class NoGtk(MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in ('gi.repository.Gtk', 'gi.repository.Gdk', 'gi.repository.Adw'):
            raise ImportError('GTK loaded in Qt process: ' + fullname)
sys.meta_path.insert(0, NoGtk())
from sayso.ui import app, application
from sayso import runtime, cleanup_mode
if sys.platform.startswith('linux'):
    from sayso.linux import startup, ibus_engine, portal_shortcut
assert 'gi.repository.Gtk' not in sys.modules
""")
