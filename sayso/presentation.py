"""One toolkit-free projection and explicit application actions for every host."""

from collections.abc import Callable
from dataclasses import dataclass

from sayso.cleanup_view import COPY_LABEL, CleanupView, cleanup_view
from sayso.controller import DictationController, StateView, notice, state_view
from sayso.notification_text import safe_status
from sayso.text_diff import cleaned_text
from sayso.voice_command import FIX


@dataclass(frozen=True)
class CopyIntent:
    text: str
    revision: int


@dataclass(frozen=True)
class ComparisonState:
    enabled: bool
    results: tuple


@dataclass(frozen=True)
class CleanupState:
    enabled: bool
    models: tuple[str, ...]
    model: str
    diff: tuple
    chosen: str
    comparison: ComparisonState
    view: CleanupView
    copy_text: str
    copy_label: str  # noqa: V107 - Main.qml recovery button
    processing: bool
    can_choose: bool
    offer_cleaned: bool  # noqa: V107 - Main.qml recovery button


@dataclass(frozen=True)
class FooterState:
    """The one application status line: derived on each projection, never stored."""

    tone: str  # noqa: V107 - Main.qml footer icon: attention, active, done, ready
    message: str


@dataclass(frozen=True)
class PresentationState:
    revision: int
    microphone: StateView  # noqa: V107 - Main.qml microphone projection
    error: str | None
    toggle_enabled: bool
    hold: bool
    microphone_name: str  # noqa: V107 - Main.qml device label
    transcript: str
    command_heard: bool
    streamed: bool
    cleanup: CleanupState
    passage: int = 0  # noqa: V107 - Main.qml resets answers on a new passage
    footer: FooterState = FooterState("ready", "Ready.")  # noqa: V107 - Main.qml
    retained_notice: str | None = None  # the last dictation problem, now over


def _footer(
    cleanup: CleanupState,
    *,
    private: bool,
    failure: str | None,
    notice_text: str | None,
    recovery: bool,
    mic_on: bool,
    listening: bool,
) -> FooterState:
    """Privacy and failures, then recovery, then activity, then the last result.

    Distinct messages are stacked in that order, so none hides another.
    """
    message = cleanup.view.message
    if private and message:
        lines = (message, failure or notice_text)
    elif failure:
        lines = (failure, message)
    elif recovery:
        lines = (message, notice_text)
    else:
        lines = (notice_text, message)
    text = "\n".join(dict.fromkeys(filter(None, lines)))
    if recovery or failure or notice_text or (private and message):
        return FooterState("attention", text or "Text is available to copy.")
    if cleanup.processing:
        return FooterState("active", text or "Cleaning text…")
    if mic_on:
        active = (
            "Listening. Speak now." if listening else "Connecting to the speech server…"
        )
        return FooterState("active", text or active)
    return FooterState("done" if text else "ready", text or "Ready.")


def _comparison_state(comparison, private: bool) -> ComparisonState:
    enabled = bool(comparison and comparison.enabled)
    results = (
        (
            tuple(getattr(comparison, "waiting_results", ()))
            if private
            else tuple(comparison.results)
        )
        if enabled
        else ()
    )
    return ComparisonState(enabled, results)


def _cleanup_state(cleanup, private: bool, text: str) -> CleanupState:
    view = cleanup_view(cleanup)
    if private:
        view = CleanupView(view.message, view.mode, "", "", "")
    diff = () if private else tuple(cleanup.diff)
    copy_text = "" if private else view.unsent or cleanup.result or cleaned_text(diff)
    return CleanupState(
        cleanup.enabled,
        tuple(cleanup.models),
        cleanup.model,
        diff,
        "" if private else cleanup.chosen,
        _comparison_state(cleanup.comparison, private),
        view,
        copy_text,
        COPY_LABEL[FIX if view.unsent else view.mode],
        cleanup.processing,
        not private and cleanup.can_choose is True,
        copy_text.rstrip() not in ("", text.rstrip()),
    )


class AppPresentation:
    """Project existing core state; never retain a second session or job store."""

    def __init__(
        self, runtime, copy: Callable[[CopyIntent], None] = lambda _copy: None
    ):
        self.runtime = runtime
        self._copy = copy
        self._closed = False
        self._last_error = None
        self._last_problem = None
        self._revision = 0
        self._content = None
        self.controller = DictationController(
            runtime.dictation, runtime.talk_mode, self._changed
        )
        runtime.cleanup.on_correction = self._copy_correction
        self.state = self._project()

    @property
    def level(self) -> float | None:
        return None if self._closed else self.runtime.dictation.level

    def _project(self) -> PresentationState:
        cleanup = self.runtime.cleanup
        private = self._closed or cleanup.presentation_private is True
        text = "" if private else cleanup.transcript.text
        projection = _cleanup_state(cleanup, private, text)
        content = (cleanup.presentation_key, private, text, projection)
        if content != self._content:
            self._revision += 1
            self._content = content
        dictation, talk = self.runtime.dictation, self.runtime.talk_mode
        microphone = state_view(
            dictation.mic_on,
            dictation.last_error,
            dictation.connected,
            talk.hold,
            getattr(self.runtime, "shortcut_label", "Super+Z"),
        )
        view = projection.view
        recovery = bool(
            getattr(cleanup, "error", None)
            or getattr(cleanup, "settings_error", None)
            or view.unsent
            or view.old_text
            or projection.offer_cleaned
        )
        return PresentationState(
            self._revision,
            microphone,
            dictation.last_error,
            self.controller.toggle_enabled,
            talk.hold,
            self.runtime.audio.name,
            text,
            cleanup.command_heard,
            cleanup.transcript.streamed,
            projection,
            cleanup.presentation_key,
            _footer(
                projection,
                private=private,
                failure=dictation.last_error,
                notice_text=self._last_problem,
                recovery=recovery,
                mic_on=dictation.mic_on,
                listening=microphone.listening,
            ),
            self._last_problem,
        )

    def refresh(self) -> PresentationState:
        if not self._closed:
            self.controller.refresh()
            self._cleanup_notices()
            self.state = self._project()
        return self.state

    def toggle_mic(self) -> PresentationState:
        if not self._closed:
            self.controller.toggle()
        return self.refresh()

    def set_hold(self, enabled: bool) -> PresentationState:
        if not self._closed:
            self.runtime.talk_mode.set_hold(enabled)
        return self.refresh()

    def set_cleanup(self, enabled: bool) -> PresentationState:
        if not self._closed:
            self.runtime.cleanup.set_enabled(enabled)
        return self.refresh()

    def set_model(self, name: str) -> PresentationState:
        if not self._closed:
            self.runtime.cleanup.set_model(name)
        return self.refresh()

    def set_compare(self, enabled: bool) -> PresentationState:
        if not self._closed:
            self.runtime.cleanup.comparison.set_enabled(enabled)
        return self.refresh()

    def set_model_on(self, name: str, on: bool) -> PresentationState:
        if not self._closed:
            self.runtime.cleanup.comparison.set_model_on(name, on)
        return self.refresh()

    def copy_result(self, result_id: str, revision: int) -> CopyIntent | None:
        state = self.refresh()
        if self._closed or revision != state.revision:
            return None
        diff = state.cleanup.diff
        if result_id:
            result = next(
                (
                    row
                    for row in state.cleanup.comparison.results
                    if row.name == result_id
                ),
                None,
            )
            diff = result.diff if result else ()
        text = cleaned_text(diff)
        return CopyIntent(text, revision) if text else None

    def choose_result(self, result_id: str, revision: int) -> CopyIntent | None:
        intent = self.copy_result(result_id, revision)
        if intent and self.runtime.cleanup.can_choose is True:
            self.runtime.cleanup.choose(result_id, intent.text)
            self.refresh()
            return CopyIntent(intent.text.strip(), revision)
        return None

    def copy_recovery(self, kind: str, revision: int) -> CopyIntent | None:
        state = self.refresh()
        if self._closed or revision != state.revision:
            return None
        view = state.cleanup.view
        text = {
            "output": state.transcript,
            "cleaned": state.cleanup.copy_text,
            "old": view.old_text,
            "said": view.said,
        }.get(kind)
        return CopyIntent(text, revision) if text else None

    def _copy_correction(self, text: str) -> None:
        if not self._closed and self.runtime.cleanup.presentation_private is not True:
            self._copy(CopyIntent(text, self.state.revision))

    def _cleanup_notices(self) -> None:
        cleanup = self.runtime.cleanup
        if cleanup.error:
            self.runtime.notifications.notify(cleanup.error, "cleanup")
        else:
            self.runtime.notifications.withdraw("cleanup")
        warning = getattr(cleanup, "settings_error", None)
        if isinstance(warning, str) and warning:
            self.runtime.notifications.notify(warning, "settings", once=True)

    def _changed(self, was_on, mic_on, error, connected) -> None:
        if mic_on and was_on is False:
            self._last_problem = None
        if error:
            self._last_problem = "Last dictation notice: " + safe_status(
                error, "problem"
            )
        message = (
            error
            if error and error != self._last_error
            else notice(
                was_on,
                mic_on,
                error,
                self.runtime.talk_mode.hold,
                bool(self._last_error),
            )
        )
        self._last_error = error
        if not error:
            self.runtime.notifications.withdraw("problem")
        if message:
            self.runtime.notifications.notify(
                message, "problem" if error else "dictation", high=bool(error)
            )

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self.state = self._project()
            self.runtime.close()
