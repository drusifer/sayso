"""The wiring that unit tests of the parts cannot see. Nothing real is started."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from sayso import main
from sayso.command_protocol import Command
from sayso.linux import host
from sayso.linux.ibus_engine import IBusTextEntry, SaySoEngine
from sayso.runtime import create_runtime


class TestWiring(unittest.TestCase):
    def test_fix_reads_the_memory_the_input_method_feeds(self):
        entry = IBusTextEntry(MagicMock())
        self.addCleanup(
            setattr,
            SaySoEngine,
            "on_shortcut_key_up",
            SaySoEngine.on_shortcut_key_up,
        )
        with (
            tempfile.TemporaryDirectory() as config,
            patch("sayso.runtime.config_dir", return_value=Path(config) / "sayso"),
            patch("sayso.linux.ibus_engine.IBusTextEntry", return_value=entry),
            patch("sayso.system.sounds.Sounds"),
            patch("sayso.system.audio.AudioService"),
            patch("sayso.system.notify.Notifications"),
            patch("sayso.linux.portal_shortcut.PortalShortcut"),
            patch("sayso.talk_mode.TalkMode"),
        ):
            runtime = create_runtime(host)
        cleanup = runtime.cleanup
        self.assertIs(cleanup.memory, entry.memory)
        self.assertIs(SaySoEngine.memory, entry.memory)

    def test_entry_launches_the_single_qt_shell(self):
        with patch("sayso.ui.application.run", return_value=0) as qt:
            self.assertEqual(main._run_app(), 0)
        qt.assert_called_once_with(None)


class TestCommand(unittest.TestCase):
    def test_the_old_settings_are_copied_before_anything_reads_them(self):
        order = MagicMock()
        with (
            patch("sys.argv", ["sayso"]),
            patch("sayso.linux.former_name.copy_config", order.copy),
            patch("sayso.ui.application.run", order.app),
            patch("sayso.system.instance.send_command", return_value=None),
        ):
            order.app.return_value = 0
            main.main()
        self.assertEqual([name for name, *_ in order.mock_calls], ["copy", "app"])

    def test_setup_installs_the_desktop_parts_and_starts_nothing(self):
        with (
            patch("sys.argv", ["sayso", "setup"]),
            patch("sayso.linux.desktop_setup.run", return_value=0) as setup,
            patch("sayso.main._run_app") as app,
        ):
            self.assertEqual(main.main(), 0)
        setup.assert_called_once_with()
        app.assert_not_called()

    def test_without_arguments_the_app_runs(self):
        with (
            patch("sys.argv", ["sayso"]),
            patch("sayso.linux.desktop_setup.run") as setup,
            patch("sayso.main._run_app", return_value=0) as app,
            patch("sayso.system.instance.send_command", return_value=None),
        ):
            self.assertEqual(main.main(), 0)
        app.assert_called_once_with(Command("show"))
        setup.assert_not_called()
