"""Runtime dynamic engine switching and lifecycle tests (no live mic/network)."""

# ruff: noqa: S101
import socket
import threading
import urllib.request
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from sayso import local_models, runtime, speech_engine, tiny_asr_stream
from sayso.cleanup_mode import CleanupMode
from sayso.dictation import Dictation
from sayso.replacement import Replacement
from sayso.speech_stream import STATE_STOPPED, SpeechBackend, SpeechChoice
from sayso.stt_stream import StreamingSTT
from sayso.tiny_asr_stream import TinyAsrStream
from tests.test_tiny_asr_stream import (
    FakeCapture,
    FakeCommit,
    FakeModel,
    FakePartial,
    FakeStream,
    FakeWord,
    StreamLimitError,
    _make_cached_assets,
    _wait_until,
)


def test_stream_factory_selects_local_16khz_or_remote_24khz_dynamically(monkeypatch):
    selected = [speech_engine.LOCAL]
    monkeypatch.setattr(speech_engine, "load", lambda: selected[0])
    monkeypatch.setattr(
        "sayso.server_config.load",
        lambda: SimpleNamespace(url="http://127.0.0.1:8001", api_key="k", problem=None),
    )
    entry = MagicMock()
    sounds = MagicMock()
    audio = MagicMock()
    local_asr = MagicMock()

    factory = runtime.stream_factory(entry, sounds, audio, local_asr=local_asr)

    local_stream = factory()
    assert isinstance(local_stream, TinyAsrStream)
    local_stream._open_capture()
    audio.open_capture.assert_called_once_with(sample_rate=16000)

    audio.open_capture.reset_mock()
    selected[0] = speech_engine.REMOTE
    remote_stream = factory()
    assert isinstance(remote_stream, StreamingSTT)
    remote_stream._open_capture()
    audio.open_capture.assert_called_once_with()


def test_create_runtime_local_uncached_is_calm_and_close_cancels_then_closes(
    tmp_path, monkeypatch
):
    for component in ("sounds.Sounds", "audio.AudioService", "notify.Notifications"):
        monkeypatch.setattr("sayso.system." + component, MagicMock())
    monkeypatch.setattr("sayso.runtime.config_dir", lambda: tmp_path)
    monkeypatch.setattr(speech_engine, "load", lambda: speech_engine.LOCAL)
    monkeypatch.setattr(
        "sayso.server_config.load",
        lambda: SimpleNamespace(
            url="", api_key=None, problem="Speech server not set up."
        ),
    )
    events: list[str] = []
    fake_models = MagicMock()
    fake_models.snapshot.return_value = local_models.ModelSnapshot(
        status="uncached", total_bytes=local_models.TOTAL_BYTES
    )
    fake_models.cancel.side_effect = lambda: events.append("cancel_downloads")
    fake_asr = MagicMock()
    fake_asr.close.side_effect = lambda: events.append("close_asr")
    monkeypatch.setattr(runtime, "LocalModelManager", lambda **_kw: fake_models)
    monkeypatch.setattr(runtime, "LocalAsrEngine", lambda _m: fake_asr)

    host = MagicMock(KEY_NAME="F9")
    host.create_text_entry.return_value = MagicMock()
    host.create_replacer.return_value = MagicMock()
    host.filter_streams.side_effect = lambda f: f

    rt = runtime.create_runtime(host)
    assert rt.dictation.last_error is None
    assert rt.dictation.engine_kind == "local"
    assert rt.local_models is fake_models
    assert rt.local_asr is fake_asr
    rt.dictation.start()
    assert rt.dictation.mic_on is False
    assert rt.dictation.last_error is None

    rt.close()
    assert events == ["cancel_downloads", "close_asr"]


def _make_cleanup(tmp_path, cleaner, entry, jobs, *, enabled: bool):
    entry.private_field = False
    entry.begin_passage.return_value = SimpleNamespace(sensitive=False, abandoned=False)
    pref = tmp_path / "cleanup"
    pref.write_text("on\n" if enabled else "off\n", encoding="utf-8")
    control = CleanupMode(cleaner, entry, pref, submit=jobs.append)
    return control


def test_local_cleanup_off_makes_zero_network_calls_and_keeps_draft_out_of_app(
    tmp_path, monkeypatch
):
    def forbid_net(*_args, **_kwargs):
        raise AssertionError("Unexpected network call in Local Cleanup-off mode.")

    monkeypatch.setattr(socket, "create_connection", forbid_net)
    monkeypatch.setattr(urllib.request, "urlopen", forbid_net)
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)

    def push_fn(count: int, _pcm: bytes):
        if count == 1:
            return (FakePartial((FakeWord("draft"), FakeWord("only")), ()),)
        if count == 2:
            return (FakeCommit((FakeWord("final"), FakeWord("phrase."))),)
        return ()

    fake_stream = FakeStream(push_fn=push_fn)
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(lambda: fake_stream)
    )
    cleaner = MagicMock(available=True)
    entry = MagicMock()
    entry.activate.side_effect = lambda done: done(None)
    jobs: list = []
    cleanup = _make_cleanup(tmp_path, cleaner, entry, jobs, enabled=False)
    capture = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES] * 2)
    stream_holder: list[TinyAsrStream] = []

    def new_stream(on_text):
        stream = TinyAsrStream(engine, on_text, open_capture=lambda: capture)
        stream_holder.append(stream)
        return stream

    dictation = Dictation(new_stream, entry, cleanup, engine_kind=lambda: "local")
    dictation.start()
    assert _wait_until(lambda: bool(stream_holder) and stream_holder[0].connected)
    assert _wait_until(lambda: len(fake_stream.pushed) >= 2)
    dictation.stop()
    assert _wait_until(lambda: stream_holder[0].state == STATE_STOPPED)
    dictation.sync()

    committed = "".join(call.args[1] for call in entry.commit_passage.call_args_list)
    assert committed == "final phrase. "
    assert "draft only" not in committed
    assert cleanup.transcript.text == "final phrase. "
    assert cleanup.transcript.draft == ""
    cleaner.clean.assert_not_called()
    assert jobs == []


def test_local_limit_flushes_to_cleanup_without_draft_dup_and_hold_release_is_noop(
    tmp_path, monkeypatch
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)

    def push_fn(count: int, _pcm: bytes):
        if count == 1:
            return (FakePartial((FakeWord("um"), FakeWord("hello")), ()),)
        if count == 2:
            return (FakeCommit((FakeWord("hello"),)),)
        raise StreamLimitError("5 min")

    fake_stream = FakeStream(
        push_fn=push_fn,
        finish_events=(FakeCommit((FakeWord("world."),)),),
    )
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(lambda: fake_stream)
    )
    cleaner = MagicMock(available=True)
    cleaner.clean.return_value = "Hello world."
    entry = MagicMock()
    entry.activate.side_effect = lambda done: done(None)
    entry.replace_passage.return_value = Replacement.SENT
    jobs: list = []
    cleanup = _make_cleanup(tmp_path, cleaner, entry, jobs, enabled=True)
    capture = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES] * 3)
    stream_holder: list[TinyAsrStream] = []

    def new_stream(on_text):
        stream = TinyAsrStream(engine, on_text, open_capture=lambda: capture)
        stream_holder.append(stream)
        return stream

    dictation = Dictation(new_stream, entry, cleanup, engine_kind=lambda: "local")
    dictation.start()
    assert _wait_until(lambda: stream_holder[0].state == STATE_STOPPED)
    dictation.sync()
    assert dictation.mic_on is False
    assert dictation.last_error == tiny_asr_stream.LIMIT_REACHED
    # Releasing a held Hold-to-talk key after limit stop is a harmless no-op.
    dictation.stop()
    assert dictation.mic_on is False
    assert len(jobs) == 1
    jobs.pop(0)()
    dictation.sync()
    cleaner.clean.assert_called_once()
    assert cleaner.clean.call_args.args[0] == "hello world. "
    assert "um hello" not in cleaner.clean.call_args.args[0]
    assert cleanup.transcript.draft == ""


def test_local_prompt_and_fix_commands_end_to_end(tmp_path, monkeypatch):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    rounds = iter(
        [
            FakeStream(
                push_fn=lambda n, _p: (
                    (FakePartial((FakeWord("prompt"), FakeWord("bad")), ()),)
                    if n == 1
                    else ()
                ),
                finish_events=(
                    FakeCommit((FakeWord("prompt"), FakeWord("say"), FakeWord("hi"))),
                ),
            ),
            FakeStream(
                finish_events=(
                    FakeCommit(
                        (
                            FakeWord("fix"),
                            FakeWord("hi"),
                            FakeWord("to"),
                            FakeWord("hello"),
                        )
                    ),
                ),
            ),
        ]
    )
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(lambda: next(rounds))
    )
    cleaner = MagicMock(available=True)
    cleaner.clean.return_value = "hi"
    entry = MagicMock()
    entry.activate.side_effect = lambda done: done(None)
    entry.replace_passage.return_value = Replacement.SENT
    entry.replace_span.return_value = True
    jobs: list = []
    cleanup = _make_cleanup(tmp_path, cleaner, entry, jobs, enabled=True)
    stream_holder: list[TinyAsrStream] = []

    def new_stream(on_text):
        cap = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES])
        stream = TinyAsrStream(engine, on_text, open_capture=lambda: cap)
        stream_holder.append(stream)
        return stream

    dictation = Dictation(new_stream, entry, cleanup, engine_kind=lambda: "local")
    # 1) prompt command strips trigger and omits draft words.
    dictation.start()
    assert _wait_until(lambda: stream_holder[-1].connected)
    dictation.stop()
    assert _wait_until(lambda: stream_holder[-1].state == STATE_STOPPED)
    dictation.sync()
    assert len(jobs) == 1
    jobs.pop(0)()
    dictation.sync()
    cleaner.clean.assert_called_once()
    assert cleaner.clean.call_args.args[0] == "say hi"
    assert cleanup.transcript.draft == ""

    # 2) fix command runs locally with zero LLM call.
    cleaner.clean.reset_mock()
    dictation.start()
    assert _wait_until(lambda: len(stream_holder) == 2 and stream_holder[-1].connected)
    dictation.stop()
    assert _wait_until(lambda: stream_holder[-1].state == STATE_STOPPED)
    dictation.sync()
    cleaner.clean.assert_not_called()
    assert jobs == []


def test_speech_choice_routes_handles_invalid_engine_and_closes_all_backends():
    closed: list[str] = []

    class _Backend(SpeechBackend):
        def __init__(self, kind: str, *, fail_close: bool = False):
            self.kind = kind
            self.label = kind.upper()
            self.connecting_title = f"{kind}…"
            self.connecting_message = f"opening {kind}"
            self._fail_close = fail_close
            self.logged = 0

        def setup_problem(self):
            return f"{self.kind} problem"

        def setup_notice(self):
            return f"{self.kind} notice"

        def recovered_error(self):
            return f"{self.kind} recovered"

        def log_startup(self):
            self.logged += 1

        def open_stream(self, on_text=None, *, on_partial=None):
            return (self.kind, on_text, on_partial)

        def close(self):
            closed.append(self.kind)
            if self._fail_close:
                raise RuntimeError("close failed")

    local = _Backend(speech_engine.LOCAL, fail_close=True)
    remote = _Backend(speech_engine.REMOTE)
    selected = [speech_engine.LOCAL]

    def load_engine():
        if selected[0] is None:
            raise ValueError("Speech engine setting must be 'local' or 'remote'.")
        return selected[0]

    choice = SpeechChoice((remote, local), load_engine=load_engine)
    assert choice.kind == speech_engine.LOCAL
    assert choice.connecting_title == "local…"
    assert choice.setup_problem() == "local problem"
    assert choice.setup_notice() == "local notice"
    assert choice.recovered_error() == "local recovered"
    choice.log_startup()
    assert local.logged == 1
    assert choice.open_stream("cb", on_partial="draft") == ("local", "cb", "draft")

    selected[0] = None
    assert choice.kind == speech_engine.LOCAL
    assert (
        choice.setup_problem() == "Speech engine setting must be 'local' or 'remote'."
    )
    assert choice.setup_notice() is None
    assert choice.recovered_error() is None
    choice.log_startup()  # logs warning, does not raise

    with pytest.raises(RuntimeError, match="close failed"):
        choice.close()
    assert closed == [speech_engine.REMOTE, speech_engine.LOCAL]


def test_real_ibus_cleanup_mode_and_tiny_asr_stream_live_draft_integration(
    tmp_path, monkeypatch
):
    gi = pytest.importorskip("gi")
    gi.require_version("IBus", "1.0")
    from gi.repository import IBus

    from sayso.linux.ibus_engine import ENGINE_NAME, IBusTextEntry, SaySoEngine

    field = SimpleNamespace(
        _passage=None,
        _capabilities=1,
        _sensitive=False,
        get_surrounding_text=MagicMock(),
        commit_text=MagicMock(),
        delete_surrounding_text=MagicMock(),
        update_preedit_text_with_mode=MagicMock(),
    )
    SaySoEngine.current = field
    try:
        bus = MagicMock()
        bus.is_connected.return_value = True
        bus.get_global_engine.return_value = SimpleNamespace(
            get_name=lambda: ENGINE_NAME
        )
        entry = IBusTextEntry(bus)
        entry._factory = object()
        entry._active = True
        _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
        draft_seen = threading.Event()
        allow_commit = threading.Event()

        def push_fn(count: int, _pcm: bytes):
            if count == 1:
                draft_seen.set()
                return (FakePartial((FakeWord("live"), FakeWord("draft")), ()),)
            if count == 2:
                allow_commit.wait(2.0)
                return (FakeCommit((FakeWord("final"), FakeWord("words."))),)
            return ()

        fake_stream = FakeStream(push_fn=push_fn)
        engine = tiny_asr_stream.LocalAsrEngine(
            manager, open_model=lambda *_: FakeModel(lambda: fake_stream)
        )
        cleaner = MagicMock(available=True)
        pref = tmp_path / "cleanup"
        pref.write_text("off\n", encoding="utf-8")
        cleanup = CleanupMode(cleaner, entry, pref, submit=lambda job: job())
        capture = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES] * 2)
        holder: list[TinyAsrStream] = []

        def new_stream(on_text):
            s = TinyAsrStream(engine, on_text, open_capture=lambda: capture)
            holder.append(s)
            return s

        dictation = Dictation(new_stream, entry, cleanup)
        dictation.start()
        assert _wait_until(lambda: bool(holder) and holder[0].connected)
        assert draft_seen.wait(2.0)
        assert _wait_until(
            lambda: (
                dictation.sync() is None and field.update_preedit_text_with_mode.called
            )
        )
        allow_commit.set()
        assert _wait_until(lambda: len(fake_stream.pushed) >= 2)
        dictation.stop()
        assert _wait_until(lambda: holder[0].state == STATE_STOPPED)
        dictation.sync()

        # Draft appeared in CLEAR preedit (Cleanup OFF), then committed text arrived
        # cleanly once with no duplicate draft.
        preedits = [
            (call.args[0].get_text(), call.args[2], call.args[3])
            for call in field.update_preedit_text_with_mode.call_args_list
        ]
        assert any(
            text == "live draft" and visible and mode == IBus.PreeditFocusMode.CLEAR
            for text, visible, mode in preedits
        )
        committed = [c.args[0].get_text() for c in field.commit_text.call_args_list]
        assert committed == ["final words. "]
        field.delete_surrounding_text.assert_not_called()
    finally:
        SaySoEngine.current = None
