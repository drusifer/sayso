"""The typing trial the owner runs on Windows (STORY-SAYSO-19, H7)."""

import builtins
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from sayso.win import keys, native
from spikes.windows_trial import trial

ROOT = Path(__file__).resolve().parents[2]
F9, PAUSE, CHORD = keys.CANDIDATES
SHIFT, CTRL, ALT, SPACE = 0x10, 0x11, 0x12, 0x20


class FakeNative:
    def __init__(self):
        self.taken: set[str] = set()
        self.claimed: dict[int, str] = {}
        self.messages: list[int] = []
        self.down: set[int] = set()
        self.asked: set[int] = set()
        self.typed: list[str] = []
        self.window = native.Window(100, False)
        self.takes = True
        self.admin = False

    def claim(self, ident, key):
        if key.name in self.taken:
            return 1409
        self.claimed[ident] = key.name
        return 0

    def unclaim(self, ident):
        del self.claimed[ident]

    def pressed(self):
        return self.messages.pop(0) if self.messages else None

    def is_down(self, vk):
        self.asked.add(vk)
        return vk in self.down

    def type_text(self, text):
        self.typed.append(text)
        return self.takes

    def foreground(self):
        return self.window

    def self_elevated(self):
        return self.admin


class TrialCase(unittest.TestCase):
    def setUp(self):
        self.native = FakeNative()
        self.lines: list[str] = []
        self.now = 100.0
        self.trial = trial.Trial(self.native, self.lines.append, lambda: self.now)

    def wait(self, seconds):
        for _ in range(round(seconds / trial.POLL)):
            self.now += trial.POLL
            self.trial.tick()

    def press(self, key):
        self.native.down |= set(key.held)
        self.trial.press(key)
        self.trial.tick()

    def release(self, *vks):
        self.native.down -= set(vks or self.native.down)

    def tap(self, key):
        self.press(key)
        self.wait(0.2)
        self.release()
        self.wait(0.03)

    def said(self):
        return "\n".join(self.lines)

    def words(self):
        return "".join(self.native.typed)


class TestSample(unittest.TestCase):
    def test_it_covers_what_the_story_asks(self):
        text = " ".join(trial.SAMPLE)
        self.assertTrue(any(c.isupper() for c in text))
        for char in ",.!?;:()'" + "\xe9\xef\xe7\u201c\u201d\u2019":
            if char != "'":
                self.assertIn(char, text)
        self.assertTrue(any(ord(c) > 0xFFFF for c in text))

    def test_it_passes_the_same_filter_unchanged(self):
        self.assertEqual([keys.clean(w) for w in trial.SAMPLE], list(trial.SAMPLE))


class TestTap(TrialCase):
    def test_a_tap_types_the_whole_sample_once_and_no_more(self):
        self.tap(CHORD)
        self.wait(60)

        self.assertEqual(self.words(), "".join(w + " " for w in trial.SAMPLE))
        self.assertIn("release noticed after 0.2", self.said())
        self.assertIn("sample finished", self.said())

    def test_words_come_one_at_a_time(self):
        self.tap(F9)
        self.wait(0.3)
        self.assertEqual(self.native.typed, [trial.SAMPLE[0] + " "])
        self.wait(trial.WORD_GAP)
        self.assertEqual(len(self.native.typed), 2)

    def test_nothing_is_typed_while_a_tapped_key_is_still_down(self):
        self.press(F9)
        self.wait(trial.LATCH - 0.1)
        self.assertEqual(self.native.typed, [])

    def test_a_second_press_stops_it(self):
        self.tap(F9)
        self.wait(1.0)
        count = len(self.native.typed)
        self.press(F9)
        self.release()
        self.wait(30)

        self.assertEqual(len(self.native.typed), count)
        self.assertLess(count, len(trial.SAMPLE))
        self.assertIn(f"typed {count} of {len(trial.SAMPLE)} words", self.said())

    def test_the_press_after_that_starts_a_new_run(self):
        self.tap(F9)
        self.wait(30)
        self.tap(F9)  # ends the finished run
        self.tap(F9)
        self.wait(30)
        self.assertEqual(len(self.native.typed), 2 * len(trial.SAMPLE))


class TestHold(TrialCase):
    def test_a_held_key_types_until_release(self):
        self.press(F9)
        self.wait(1.5)
        count = len(self.native.typed)
        self.assertGreater(count, 1)
        self.release()
        self.wait(30)

        self.assertEqual(len(self.native.typed), count)
        self.assertIn("release noticed after 1.5", self.said())
        self.assertIn(f"typed {count} of", self.said())

    def test_holding_past_the_sample_types_it_once(self):
        self.press(F9)
        self.wait(30)
        self.release()
        self.wait(2)

        self.assertEqual(len(self.native.typed), len(trial.SAMPLE))
        self.assertIn("release noticed after 30", self.said())

    def test_letting_one_key_of_the_chord_up_is_a_release(self):
        self.press(CHORD)
        self.wait(1.0)
        self.release(CTRL)
        self.wait(0.1)
        count = len(self.native.typed)
        self.wait(5)

        self.assertEqual(len(self.native.typed), count)
        self.assertIn("release noticed after 1.0", self.said())

    def test_a_press_before_release_was_noticed_stops_and_says_so(self):
        self.press(F9)
        self.wait(1.0)
        self.trial.press(F9)  # key state still reads down
        count = len(self.native.typed)
        self.wait(5)

        self.assertEqual(len(self.native.typed), count)
        self.assertIn("before its release was noticed", self.said())


class TestReport(TrialCase):
    def test_each_run_names_the_key_and_the_press(self):
        self.tap(F9)
        self.tap(F9)
        self.tap(PAUSE)
        self.assertIn("Run 1: F9 pressed", self.said())
        self.assertIn("Run 2: Pause pressed", self.said())

    def test_no_modifier_left_down(self):
        self.tap(CHORD)
        self.wait(30)
        self.tap(CHORD)
        self.wait(2)
        self.assertIn("modifiers still down afterwards: none", self.said())

    def test_a_modifier_left_down_is_named(self):
        self.press(CHORD)
        self.wait(1.0)
        self.release(SPACE, ALT)
        self.wait(2)
        self.assertIn("modifiers still down afterwards: Ctrl", self.said())

    def test_modifiers_are_not_judged_while_the_key_is_still_down(self):
        self.tap(F9)
        self.press(F9)  # stop, and keep holding
        self.wait(5)
        self.assertNotIn("modifiers still down", self.said())
        self.release()
        self.wait(2)
        self.assertIn("modifiers still down afterwards: none", self.said())

    def test_a_new_press_does_not_lose_the_last_report(self):
        self.tap(F9)
        self.tap(F9)
        self.press(PAUSE)
        self.assertIn("modifiers still down afterwards", self.said())

    def test_a_quick_chord_press_is_not_reported_as_a_stuck_modifier(self):
        self.press(F9)
        self.wait(1.0)
        self.release()
        self.wait(0.3)  # sooner than SETTLE after the run ended
        self.press(CHORD)  # Ctrl and Alt are down because the owner holds them
        self.assertNotIn("modifiers still down afterwards: Ctrl", self.said())

    def test_a_chord_press_says_which_modifiers_it_could_not_check(self):
        self.tap(F9)
        self.tap(F9)  # ends the run
        self.press(CHORD)
        self.assertIn("none (Ctrl, Alt not checked: held for this key)", self.said())

    def test_a_stuck_modifier_the_chord_does_not_hold_is_still_named(self):
        self.tap(F9)
        self.tap(F9)
        self.native.down.add(SHIFT)
        self.press(CHORD)
        self.assertIn("modifiers still down afterwards: Shift (Ctrl, Alt", self.said())

    def test_a_stuck_ctrl_is_named_at_the_next_plain_key_press(self):
        self.tap(F9)
        self.tap(F9)
        self.native.down.add(CTRL)
        self.press(F9)
        self.assertIn("modifiers still down afterwards: Ctrl", self.said())

    def test_a_chord_held_after_stopping_a_run_is_not_judged_stuck(self):
        self.tap(F9)
        self.press(CHORD)  # stops the F9 run, and stays down
        self.wait(3)
        self.assertNotIn("modifiers still down", self.said())
        self.release()
        self.wait(2)
        self.assertIn("modifiers still down afterwards: none", self.said())

    def test_an_administrator_window_is_reported(self):
        self.tap(F9)
        self.wait(1.0)
        self.native.window = native.Window(5, True)
        self.wait(30)
        self.tap(F9)
        self.assertIn("administrator window in front: yes", self.said())

    def test_an_ordinary_window_is_reported(self):
        self.tap(F9)
        self.tap(F9)
        self.assertIn("administrator window in front: no", self.said())

    def test_keystrokes_windows_refused_are_reported(self):
        self.native.takes = False
        self.tap(F9)
        self.wait(30)
        self.tap(F9)
        self.assertIn("Windows refused some keystrokes", self.said())

    def test_only_its_own_keys_are_ever_read(self):
        for key in keys.CANDIDATES:
            self.tap(key)
            self.wait(2)
            self.tap(key)
            self.wait(2)
        mine = {vk for key in keys.CANDIDATES for vk in key.held}
        modifiers = {vk for vks in keys.MODIFIERS.values() for vk in vks}
        self.assertLessEqual(self.native.asked, mine | modifiers)


class TestRun(unittest.TestCase):
    def setUp(self):
        self.native = FakeNative()
        self.lines: list[str] = []
        self.now = 0.0
        self.polls = 0

    def run_trial(self, polls=3, script=None):
        def sleep(seconds):
            self.now += seconds
            self.polls += 1
            if script:
                script(self.polls)
            if self.polls >= polls:
                raise KeyboardInterrupt

        return trial.run(self.native, self.lines.append, lambda: self.now, sleep)

    def said(self):
        return "\n".join(self.lines)

    def test_ctrl_c_gives_every_key_back(self):
        held = []
        code = self.run_trial(script=lambda n: held.append(len(self.native.claimed)))
        self.assertEqual(code, 0)
        self.assertEqual(held[0], 3)
        self.assertEqual(self.native.claimed, {})

    def test_a_crash_gives_every_key_back(self):
        def boom(_):
            raise RuntimeError("boom")

        with self.assertRaises(RuntimeError):
            self.run_trial(script=boom)
        self.assertEqual(self.native.claimed, {})

    def test_it_says_up_front_that_the_keys_stop_working_elsewhere(self):
        self.run_trial()
        self.assertIn(
            "While this runs, F9, Pause and Ctrl+Alt+Space do not work in any other "
            "app",
            self.said(),
        )
        self.assertIn("Ctrl+C", self.said())
        self.assertIn(" ".join(trial.SAMPLE), self.said())

    def test_it_says_which_key_it_could_not_take(self):
        self.native.taken = {"Pause"}
        self.run_trial()
        self.assertIn("Could not take Pause (Windows error 1409)", self.said())
        self.assertIn("While this runs, F9 and Ctrl+Alt+Space do not", self.said())

    def test_with_no_key_at_all_it_ends(self):
        self.native.taken = {"F9", "Pause", "Ctrl+Alt+Space"}
        self.assertEqual(self.run_trial(), 1)
        self.assertEqual(self.polls, 0)

    def test_it_warns_when_run_as_administrator(self):
        self.native.admin = True
        self.run_trial()
        self.assertIn("as administrator", self.said())

    def test_a_hot_key_message_starts_a_run(self):
        def script(poll):
            if poll == 1:
                self.native.messages.append(1)

        self.run_trial(polls=100, script=script)
        self.assertIn("Run 1: F9 pressed", self.said())
        self.assertTrue(self.native.typed)

    def test_it_opens_no_file_and_no_socket(self):
        refuse = mock.Mock(side_effect=AssertionError("not allowed"))

        def script(poll):
            if poll == 1:
                self.native.messages.append(1)

        with (
            mock.patch.object(builtins, "open", refuse),
            mock.patch.object(socket, "socket", refuse),
        ):
            self.run_trial(polls=300, script=script)
        refuse.assert_not_called()


class TestMain(unittest.TestCase):
    def test_on_windows_it_runs_the_trial_with_the_real_calls(self):
        fake = FakeNative()
        fake.taken = {"F9", "Pause", "Ctrl+Alt+Space"}  # ends at once
        with (
            mock.patch.object(sys, "platform", "win32"),
            mock.patch.object(sys, "stdout") as stdout,
            mock.patch.object(native, "Native", return_value=fake),
        ):
            self.assertEqual(trial.main(), 1)
        stdout.reconfigure.assert_called_once_with(errors="replace")


class TestStandardLibraryOnly(unittest.TestCase):
    def test_it_runs_from_a_copy_of_the_project_with_nothing_installed(self):
        # -E and -S: no PYTHONPATH and no site-packages, so only the copy and Python.
        with tempfile.TemporaryDirectory() as folder:
            shutil.copytree(
                ROOT / "sayso",
                Path(folder, "sayso"),
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            shutil.copytree(
                ROOT / "spikes/windows_trial", Path(folder, "spikes/windows_trial"),
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            code = (
                "import sys; sys.path.insert(0, '.')\n"
                "import spikes.windows_trial.trial\n"
                "extra = {m.split('.')[0] for m in sys.modules}\n"
                "extra -= set(sys.stdlib_module_names) | {'sayso', 'spikes', '__main__'}\n"
                "print(sorted(extra), 'socket' in sys.modules)\n"
            )
            loaded = subprocess.run(
                [sys.executable, "-E", "-S", "-c", code],
                cwd=folder,
                capture_output=True,
                text=True,
                check=True,
            )
            started = subprocess.run(
                [sys.executable, "-E", "-S", "-m", "spikes.windows_trial.trial"],
                cwd=folder,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(loaded.stdout.strip(), "[] False")
        if sys.platform != "win32":
            self.assertEqual(started.returncode, 2, started.stderr)
            self.assertIn("only on Windows", started.stdout)


if __name__ == "__main__":
    unittest.main()
