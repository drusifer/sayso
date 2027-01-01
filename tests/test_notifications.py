"""Neutral notifications are serialized on a private loop; no desktop service runs."""

# ruff: noqa: S101
import asyncio
import threading

from sayso.notification_text import safe_status
from sayso.system.notify import Notifications


def test_known_statuses_explain_action_without_repeating_arbitrary_text():
    assert "last words" in safe_status(
        "Final transcription could not be confirmed.", "problem"
    )
    assert "Copy" in safe_status(
        "Original text kept. The cleaned text is in Output text.", "cleanup"
    )
    assert "SECRET" not in safe_status("SECRET raw failure", "cleanup")
    assert "needs attention" not in safe_status("SECRET raw failure", "problem")


def test_local_tinyasr_messages_have_exact_known_entries_without_server_fallback():
    exact_messages = [
        (
            "Reached the 5-minute local session limit. "
            "Any spoken words were kept; start again to continue."
        ),
        "Reached the 5-minute local session limit. Start again to continue.",
        (
            "Local speech model could not be loaded. "
            "Download it again or switch engines in Settings."
        ),
        (
            "Local speech models are missing or damaged. "
            "Download them again to use Local TinyASR."
        ),
        "Model download failed. Check your connection and retry.",
        "Local model cache directory cannot be used. Check its permissions and retry.",
        "Local model download failed integrity verification. Retry the download.",
        (
            "Local speech models (~34 MiB) are not downloaded yet. "
            "Download them to dictate offline in English."
        ),
        "No microphone supporting 16 kHz mono PCM16 is available.",
    ]
    for msg in exact_messages:
        shown = safe_status(msg, "problem")
        assert shown == msg
        assert "speech server" not in shown.lower()
    for engine_err in (
        "Speech engine setting must be 'local' or 'remote'.",
        "Speech engine setting is not UTF-8 text.",
        "Speech engine setting is over 64 characters; shorten it.",
        "Speech engine setting cannot be read (PermissionError).",
        "Speech engine setting cannot be read (IsADirectoryError).",
    ):
        shown = safe_status(engine_err, "problem")
        assert "speech server" not in shown.lower()
        assert "Settings" in shown
    for near_miss in (
        "Speech engine setting cannot be read (SECRET detail).",
        "Speech engine setting cannot be read (PermissionError).\n",
        "Speech engine setting cannot be read (PermissionError) extra.",
        "Speech engine setting cannot be read ().",
    ):
        shown = safe_status(near_miss, "problem")
        assert shown != "Speech engine setting could not be read. Open Settings."
        assert "SECRET detail" not in shown
        assert "PermissionError" not in shown


class Backend:
    def __init__(self):
        self.events = []
        self.sent = threading.Event()
        self.cleared = threading.Event()
        self.block = None

    async def send(self, **values):
        self.events.append(("send", values))
        if self.block is not None:
            await self.block.wait()
        values["on_dispatched"]()
        self.sent.set()
        return str(len(self.events))

    async def clear(self, identifier):
        self.events.append(("clear", identifier))
        self.cleared.set()


def test_replacement_and_withdraw_are_ordered_and_identical_status_is_coalesced():
    backend = Backend()
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("Mic on")
        assert backend.sent.wait(1)
        backend.sent.clear()
        service.notify("Mic on")
        service.notify("Mic off")
        assert backend.sent.wait(1)
        assert [event[0] for event in backend.events] == ["send", "clear", "send"]
        backend.cleared.clear()
        service.withdraw("dictation")
        assert backend.cleared.wait(1)
    finally:
        service.close(timeout=1)
    assert service.stopped.is_set()


def test_raw_errors_and_private_text_never_reach_backend_or_logs(caplog):
    backend = Backend()
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("No server: secret key PRIVATE-DICTATION", "problem", high=True)
        assert backend.sent.wait(1)
        sent = backend.events[0][1]
        assert "secret" not in sent["message"]
        assert "PRIVATE-DICTATION" not in str(backend.events)
        assert sent["urgency"].value == "critical"
    finally:
        service.close(timeout=1)
    assert "secret" not in caplog.text


def test_failure_diagnostics_are_type_only_and_do_not_break_shutdown(caplog):
    class Broken(Backend):
        async def send(self, **values):
            self.sent.set()
            raise RuntimeError("API-KEY private words")

    backend = Broken()
    service = Notifications(factory=lambda: backend)
    service.notify("Mic on")
    assert backend.sent.wait(1)
    service.close(timeout=1)
    assert "RuntimeError" in caplog.text
    assert "API-KEY" not in caplog.text
    assert service.stopped.is_set()


def test_withdraw_during_slow_send_clears_late_notification():
    backend = Backend()
    entered = threading.Event()
    release = threading.Event()

    async def delayed(**values):
        entered.set()
        while not release.is_set():
            await asyncio.sleep(0.005)
        values["on_dispatched"]()
        return "late"

    backend.send = delayed
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("Mic on", "problem")
        assert entered.wait(1)
        service.withdraw("problem")
        release.set()
        assert backend.cleared.wait(1)
        assert backend.events == [("clear", "late")]
    finally:
        release.set()
        service.close(timeout=1)


def test_newer_status_clears_slow_old_generation_before_sending_latest():
    entered, release, finished = (threading.Event() for _ in range(3))

    class SlowFirst(Backend):
        async def send(self, **values):
            self.events.append(("send", values["message"]))
            if len(self.events) == 1:
                entered.set()
                while not release.is_set():
                    await asyncio.sleep(0.005)
                identifier = "old"
            else:
                identifier = "new"
                finished.set()
            values["on_dispatched"]()
            return identifier

    backend = SlowFirst()
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("Mic on")
        assert entered.wait(1)
        service.notify("Mic off")
        release.set()
        assert finished.wait(1)
        assert backend.events == [
            ("send", "Mic on"),
            ("clear", "old"),
            ("send", "Mic off"),
        ]
    finally:
        release.set()
        service.close(timeout=1)


def test_clear_failure_does_not_create_a_second_visible_notification(caplog):
    class CannotClear(Backend):
        async def clear(self, identifier):
            self.events.append(("clear", identifier))
            self.cleared.set()
            raise RuntimeError("PRIVATE-FIELD API-KEY")

    backend = CannotClear()
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("Mic on")
        assert backend.sent.wait(1)
        service.notify("Mic off")
        assert backend.cleared.wait(1)
    finally:
        service.close(timeout=1)
    assert [event[0] for event in backend.events] == ["send", "clear"]
    assert "PRIVATE-FIELD" not in caplog.text
    assert "API-KEY" not in caplog.text


def test_hung_send_times_out_without_payload_logging(monkeypatch, caplog):
    monkeypatch.setattr("sayso.system.notify.TIMEOUT", 0.02)
    cancelled = threading.Event()

    class Hung(Backend):
        async def send(self, **values):
            try:
                await asyncio.Event().wait()
            finally:
                cancelled.set()

    backend = Hung()
    service = Notifications(factory=lambda: backend)
    try:
        service.notify("API-KEY PRIVATE-WORDS", "problem")
        assert cancelled.wait(1)
    finally:
        service.close(timeout=1)
    assert service.stopped.is_set()
    assert "TimeoutError" in caplog.text
    assert "PRIVATE-WORDS" not in caplog.text
    assert "API-KEY" not in caplog.text
