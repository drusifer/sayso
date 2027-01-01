"""IBus engine and restore helper (IBus objects are mocked; gi must be installed)."""

import pytest

pytest.importorskip("gi")  # Linux desktop bindings; absent on Windows

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from gi.repository import IBus

from sayso.linux import ibus_engine, ibus_restore
from sayso.linux.ibus_engine import ENGINE_NAME, IBusTextEntry, SaySoEngine
from sayso.replacement import Replacement


class TestPassage(unittest.TestCase):
    """Cleanup owns visible preedit; it never deletes existing client text."""

    def setUp(self) -> None:
        self.field = SimpleNamespace(
            _passage=None,
            _capabilities=1,
            _sensitive=False,
            get_surrounding_text=MagicMock(),
            commit_text=MagicMock(),
            delete_surrounding_text=MagicMock(),
            update_preedit_text_with_mode=MagicMock(),
        )
        SaySoEngine.current = self.field
        self.addCleanup(setattr, SaySoEngine, "current", None)
        self.entry = IBusTextEntry(MagicMock())
        self.entry._active = True

    def dictate(self):
        token = self.entry.begin_passage()
        self.entry.commit_passage(token, "hello ")
        self.entry.commit_passage(token, "world ")
        return token

    def test_live_words_use_visible_preedit_until_corrected_commit(self) -> None:
        token = self.dictate()
        self.field.commit_text.assert_not_called()
        update = self.field.update_preedit_text_with_mode.call_args.args
        self.assertEqual(update[0].get_text(), "hello world ")
        self.assertTrue(update[2])
        self.assertEqual(update[3], ibus_engine.IBus.PreeditFocusMode.COMMIT)
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Hello world. "),
            Replacement.SENT,
        )
        self.assertEqual(
            self.field.commit_text.call_args.args[0].get_text(), "Hello world. "
        )
        self.field.delete_surrounding_text.assert_not_called()
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Again"),
            Replacement.UNTOUCHED,
        )
        self.field.commit_text.assert_called_once()

    def test_failure_finalizes_raw_once(self) -> None:
        token = self.dictate()
        self.entry.invalidate_passage(token)
        self.entry.invalidate_passage(token)
        self.assertEqual(
            self.field.commit_text.call_args.args[0].get_text(), "hello world "
        )
        self.field.commit_text.assert_called_once()
        self.assertFalse(self.field.update_preedit_text_with_mode.call_args.args[2])

    def test_wrong_original_finalizes_raw_without_deletion(self) -> None:
        token = self.dictate()
        self.assertIs(
            self.entry.replace_passage(token, "other", "Clean"), Replacement.UNTOUCHED
        )
        self.assertEqual(
            self.field.commit_text.call_args.args[0].get_text(), "hello world "
        )
        self.field.delete_surrounding_text.assert_not_called()

    def test_focus_out_relies_on_native_commit_without_duplicate(self) -> None:
        token = self.dictate()
        SaySoEngine.do_focus_out(self.field)
        SaySoEngine.do_focus_in(self.field)
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Clean"),
            Replacement.UNTOUCHED,
        )
        self.field.commit_text.assert_not_called()

    def test_reset_relies_on_native_commit_without_duplicate(self) -> None:
        token = self.dictate()
        SaySoEngine.do_reset(self.field)
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Clean"),
            Replacement.UNTOUCHED,
        )
        self.field.commit_text.assert_not_called()

    def test_new_session_finalizes_previous_composition(self) -> None:
        token = self.dictate()
        next_token = self.entry.begin_passage()
        self.assertTrue(next_token.valid)
        self.assertFalse(token.valid)
        self.field.commit_text.assert_called_once()
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Clean"),
            Replacement.UNTOUCHED,
        )

    def test_unsupported_client_still_gets_ordinary_raw_words(self) -> None:
        self.field._capabilities = 0
        token = self.dictate()
        self.assertFalse(token.valid)
        self.assertEqual(self.field.commit_text.call_count, 2)
        self.field.update_preedit_text_with_mode.assert_not_called()
        self.assertIs(
            self.entry.replace_passage(token, "hello world ", "Clean"),
            Replacement.UNTOUCHED,
        )
        self.field.delete_surrounding_text.assert_not_called()

    def test_key_press_after_stop_finalizes_raw_without_reading_values(self) -> None:
        token = self.dictate()
        self.entry.seal_passage(token)
        with self.assertNoLogs(level="DEBUG"):
            self.assertFalse(
                SaySoEngine.do_process_key_event(self.field, object(), object(), 0)
            )
        self.assertFalse(token.valid)
        self.field.commit_text.assert_called_once()

    def test_submit_before_final_words_drops_everything_later(self) -> None:
        token = self.entry.begin_passage()
        self.entry.commit_passage(token, "hello ")
        self.entry.release_passage(token)
        SaySoEngine.do_process_key_event(self.field, object(), object(), 0)
        self.entry.commit_passage(token, "late ")
        self.assertTrue(token.abandoned)
        self.assertIs(
            self.entry.replace_passage(token, "hello ", "Hello."), Replacement.UNTOUCHED
        )
        self.field.commit_text.assert_called_once()

    def test_shortcut_release_after_stop_keeps_composition(self) -> None:
        token = self.dictate()
        self.entry.seal_passage(token)
        self.assertFalse(
            SaySoEngine.do_process_key_event(self.field, object(), object(), 1 << 30)
        )
        self.assertTrue(token.valid)
        self.field.commit_text.assert_not_called()

    def test_recording_control_key_does_not_finalize(self) -> None:
        token = self.dictate()
        self.assertFalse(
            SaySoEngine.do_process_key_event(self.field, object(), object(), 0)
        )
        self.assertTrue(token.valid)
        self.field.commit_text.assert_not_called()

    def test_sensitive_context_latches_and_finalizes_raw(self) -> None:
        token = self.dictate()
        SaySoEngine.do_set_content_type(self.field, 8, 0)
        self.assertTrue(token.sensitive)
        self.assertFalse(token.valid)
        self.field.commit_text.assert_called_once()
        SaySoEngine.do_set_content_type(self.field, 0, 0)
        self.assertTrue(token.sensitive)

    def test_initial_sensitive_context_bypasses_composition(self) -> None:
        self.field._sensitive = True
        token = self.dictate()
        self.assertTrue(token.sensitive)
        self.field.commit_text.assert_called()
        self.field.update_preedit_text_with_mode.assert_not_called()

    def test_restore_finalizes_raw_before_releasing_engine(self) -> None:
        token = self.dictate()
        self.entry.restore()
        self.assertFalse(token.valid)
        self.field.commit_text.assert_called_once()

    def test_overflow_finalizes_raw_and_continues_ordinary_typing(self) -> None:
        token = self.dictate()
        self.entry.commit_passage(token, "x" * 32769)
        self.assertFalse(token.valid)
        self.assertEqual(self.field.commit_text.call_count, 2)

    def test_draft_preedit_cleanup_off_uses_clear_then_commits_without_dup(
        self,
    ) -> None:
        token = self.entry.begin_passage(preview=False)
        self.assertIsNotNone(token)
        self.entry.update_draft(token, "um hel")
        first = self.field.update_preedit_text_with_mode.call_args.args
        self.assertEqual(first[0].get_text(), "um hel")
        self.assertTrue(first[2])
        self.assertEqual(first[3], IBus.PreeditFocusMode.CLEAR)
        # Duplicate draft update is a no-op.
        self.entry.update_draft(token, "um hel")
        self.assertEqual(self.field.update_preedit_text_with_mode.call_count, 1)
        # Final commit hides draft and commits text while keeping token valid.
        self.assertTrue(self.entry.commit_passage(token, "Hello. "))
        self.assertEqual(self.field.commit_text.call_args.args[0].get_text(), "Hello. ")
        self.assertEqual(token.draft, "")
        self.assertTrue(token.valid)
        # Next sentence draft still works while preview=False token remains valid.
        self.entry.update_draft(token, "next")
        last = self.field.update_preedit_text_with_mode.call_args.args
        self.assertEqual(last[0].get_text(), "next")
        self.assertEqual(last[3], IBus.PreeditFocusMode.CLEAR)
        # replace_passage rejects preview=False tokens without deleting text.
        self.assertIs(
            self.entry.replace_passage(token, "Hello. ", "Fixed."),
            Replacement.UNTOUCHED,
        )
        self.field.delete_surrounding_text.assert_not_called()

    def test_draft_preedit_cleanup_on_uses_commit_mode_and_blocks_replace(
        self,
    ) -> None:
        token = self.entry.begin_passage(preview=True)
        self.entry.update_draft(token, "first draft")
        first = self.field.update_preedit_text_with_mode.call_args.args
        self.assertEqual(first[3], IBus.PreeditFocusMode.CLEAR)
        self.entry.commit_passage(token, "Hello ")
        self.entry.update_draft(token, "world")
        both = self.field.update_preedit_text_with_mode.call_args.args
        self.assertEqual(both[0].get_text(), "Hello world")
        self.assertEqual(both[3], IBus.PreeditFocusMode.COMMIT)
        # replace_passage rejects while a non-empty draft is active.
        self.assertIs(
            self.entry.replace_passage(token, "Hello ", "Cleaned."),
            Replacement.UNTOUCHED,
        )

    def test_draft_only_native_finish_and_raw_finish_never_commit_or_land(self) -> None:
        token = self.entry.begin_passage(preview=False)
        self.entry.update_draft(token, "ephemeral")
        SaySoEngine.do_focus_out(self.field)
        self.assertEqual(token.landed, "")
        self.assertEqual(token.draft, "")
        self.field.commit_text.assert_not_called()

        SaySoEngine.do_focus_in(self.field)
        token2 = self.entry.begin_passage(preview=True)
        self.entry.update_draft(token2, "ephemeral2")
        self.entry.invalidate_passage(token2)
        self.assertEqual(token2.draft, "")
        self.assertEqual(token2.landed, "")
        self.field.commit_text.assert_not_called()

    def test_draft_mid_stream_sensitive_and_focus_out_and_overflow_and_keys(
        self,
    ) -> None:
        token = self.entry.begin_passage(preview=True)
        self.entry.commit_passage(token, "ok ")
        self.entry.update_draft(token, "x" * 40000)
        self.assertEqual(len(token.original) + len(token.draft), 32768)

        # Mid-draft sensitive transition clears draft and commits only original.
        SaySoEngine.do_set_content_type(self.field, 8, 0)
        self.assertTrue(token.sensitive)
        self.assertEqual(token.draft, "")
        self.assertEqual(self.field.commit_text.call_args.args[0].get_text(), "ok ")
        # Further drafts suppressed while sensitive.
        self.entry.update_draft(token, "secret")
        self.assertEqual(token.draft, "")

        # Post-release key press abandons and hides draft-only preedit.
        SaySoEngine.do_set_content_type(self.field, 0, 0)
        token2 = self.entry.begin_passage(preview=False)
        self.entry.update_draft(token2, "tail")
        self.entry.release_passage(token2)
        SaySoEngine.do_process_key_event(self.field, 97, 38, 0)
        self.assertTrue(token2.abandoned)
        self.assertEqual(token2.draft, "")
        self.entry.update_draft(token2, "late")
        self.assertEqual(token2.draft, "")

        # Non-preedit Linux client is a safe no-op for drafts.
        self.field._capabilities = 0
        self.field.update_preedit_text_with_mode.reset_mock()
        token3 = self.entry.begin_passage(preview=False)
        self.entry.update_draft(token3, "ignored")
        self.field.update_preedit_text_with_mode.assert_not_called()

    def test_native_finished_commit_mode_records_original_plus_draft_landed(
        self,
    ) -> None:
        token = self.entry.begin_passage(preview=True)
        self.entry.commit_passage(token, "Hello ")
        self.entry.update_draft(token, "world")
        SaySoEngine.do_focus_out(self.field)
        self.assertEqual(token.landed, "Hello world")
        self.assertEqual(token.draft, "")


def engine_desc(name: str):
    return MagicMock(get_name=MagicMock(return_value=name))


class TestKeys(unittest.TestCase):
    def test_keys_pass_through_and_are_not_logged(self) -> None:
        engine = MagicMock()
        with self.assertNoLogs(level="DEBUG"):
            self.assertFalse(SaySoEngine.do_process_key_event(engine, 97, 38, 0))
        self.assertEqual(engine.method_calls, [])

    def test_only_super_or_z_coming_up_is_noticed(self) -> None:
        released, key_up = 1 << 30, MagicMock()
        with patch.object(SaySoEngine, "on_shortcut_key_up", key_up):
            for keyval, state in (
                (IBus.KEY_Super_L, 0),  # a press
                (IBus.KEY_z, 0),
                (IBus.KEY_a, released),  # any other key
                (IBus.KEY_Control_L, released),
            ):
                SaySoEngine.do_process_key_event(MagicMock(), keyval, 0, state)
            key_up.assert_not_called()
            for keyval in (IBus.KEY_Super_L, IBus.KEY_Super_R, IBus.KEY_z, IBus.KEY_Z):
                handled = SaySoEngine.do_process_key_event(
                    MagicMock(), keyval, 0, released
                )
                self.assertFalse(handled)  # still passed on to the app
            self.assertEqual(key_up.call_count, 4)


class TestTextEntry(unittest.TestCase):
    def setUp(self) -> None:
        patcher = patch.object(ibus_engine, "IBus")
        self.ibus = patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(setattr, SaySoEngine, "current", None)
        self.bus = MagicMock()
        self.bus.get_global_engine.return_value = engine_desc("xkb:de::ger")
        self.bus.set_global_engine_async_finish.return_value = True
        self.bus.set_global_engine_async.side_effect = self._switch
        self.entry = IBusTextEntry(self.bus)
        self.results: list = []

    def _switch(self, _name, _timeout, _cancel, callback) -> None:
        if callback:
            callback(self.bus, object())

    def _engines_set(self) -> list[str]:
        return [c.args[0] for c in self.bus.set_global_engine_async.call_args_list]

    def test_activate_then_restore_returns_to_previous_engine(self) -> None:
        self.entry.activate(self.results.append)
        self.entry.restore()
        self.entry.restore()  # second call does nothing
        self.assertEqual(self.results, [None])
        self.assertEqual(self._engines_set(), [ENGINE_NAME, "xkb:de::ger"])
        self.bus.register_component.assert_called_once()

    def test_not_connected_reports_a_reason(self) -> None:
        self.bus.is_connected.return_value = False
        self.entry.activate(self.results.append)
        self.assertIn("IBus is not running", self.results[0])
        self.bus.set_global_engine_async.assert_not_called()

    def test_refused_switch_reports_a_reason(self) -> None:
        self.bus.set_global_engine_async_finish.return_value = False
        self.entry.activate(self.results.append)
        self.assertIn("Cannot switch", self.results[0])

    def test_words_commit_only_while_active(self) -> None:
        field = MagicMock()
        SaySoEngine.do_focus_in(field)
        self.assertFalse(self.entry.commit("early "))
        field.commit_text.assert_not_called()
        self.entry.activate(self.results.append)
        self.entry.commit("hello ")
        self.ibus.Text.new_from_string.assert_called_once_with("hello ")
        field.commit_text.assert_called_once()

    def test_close_restores_from_a_helper_after_disconnect(self) -> None:
        self.entry.activate(self.results.append)
        with patch("subprocess.Popen") as popen:
            self.entry.close()
        command = popen.call_args.args[0]
        self.assertEqual(command[-2:], ["sayso.linux.ibus_restore", "xkb:de::ger"])
        self.assertTrue(popen.call_args.kwargs["start_new_session"])

    def test_close_without_ever_activating_does_nothing(self) -> None:
        with patch("subprocess.Popen") as popen:
            self.entry.close()
        popen.assert_not_called()


class TestRestoreHelper(unittest.TestCase):
    def test_sets_the_named_engine(self) -> None:
        with patch.object(ibus_restore, "IBus") as ibus, patch("time.sleep"):
            ibus.Bus.return_value.set_global_engine.return_value = True
            self.assertEqual(ibus_restore.main(["xkb:us::eng"]), 0)
        ibus.Bus.return_value.set_global_engine.assert_called_once_with("xkb:us::eng")


if __name__ == "__main__":
    unittest.main()
