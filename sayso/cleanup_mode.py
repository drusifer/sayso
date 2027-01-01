"""Keep live dictation separate from bounded, optional after-stop cleanup."""

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from queue import Empty, Full, Queue

from sayso import fix_delivery
from sayso.box_memory import NOTHING, BoxMemory, Source
from sayso.cleanup import MAX_INPUT_CHARS, CleanupError
from sayso.replacement import NoReplacement, Replacement
from sayso.text_diff import changes
from sayso.transcript import Transcript
from sayso.voice_command import (
    CLEANUP,
    FIX,
    PROMPT,
    Mode,
    parse_command,
    trigger_state,
)

logger = logging.getLogger("sayso.cleanup_mode")

MAX_CONTEXT_CHARS = 8000  # the text nearest the cursor is the useful part

UNAVAILABLE = "Cleanup model not set up. Sign in to its CLI, or add its API key."

_COPY: dict[Mode, dict[str, str]] = {
    CLEANUP: {
        "working": "Cleaning text…",
        "applied": "Cleanup applied.",
        "recovery": "Original text kept. The cleaned text is in Output text.",
        "moved_on": "You had moved on: the cleaned text is in Output text.",
        "unexpected": (
            "Cleanup failed. Check the model's sign-in; original text kept."
        ),
        "chosen": "Copied {whose} text and put it in Output text. Paste to use it.",
    },
    PROMPT: {
        "working": "Evaluating prompt…",
        "applied": "Answer inserted.",
        "recovery": "Original text kept. The answer is in Output text.",
        "moved_on": "You had moved on: the answer is in Output text.",
        "unexpected": ("Prompt failed. Check the model's sign-in; original text kept."),
        "chosen": "Copied {whose} answer and put it in Output text. Paste to use it.",
    },
}


def background(job: Callable[[], None]) -> None:
    """A slow model must never block the UI or microphone control."""
    threading.Thread(target=job, daemon=True).start()


@dataclass(eq=False)
class Session:
    """One stream's words; only receive() is called from a worker thread."""

    enabled: bool
    token: object = None
    context: str = ""  # the box's text before this dictation: reference only
    text: str = ""
    input_text: str = ""
    mode: Mode = CLEANUP
    overflow: bool = False
    closed: bool = False
    chosen: bool = False  # the owner picked a version; no later answer overrides it
    private: bool = False  # some of these words were spoken into a private field
    source: Source = NOTHING  # the text a `fix` corrects
    waiting: bool = False  # a command's words are with a model, not yet answered
    words: Queue = field(default_factory=lambda: Queue(maxsize=256))
    _draft: str = field(default="", repr=False)
    _draft_lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def receive(self, text: str) -> None:
        """Apply backpressure, with a quit escape, instead of unbounded buffering."""
        for offset in range(0, len(text), 4096):
            while not self.closed:
                try:
                    self.words.put(text[offset : offset + 4096], timeout=0.1)
                    break
                except Full:
                    continue

    def set_draft(self, text: str) -> None:
        """Replace the latest pending draft; ignored once the session is closed."""
        with self._draft_lock:
            if self.closed:
                return
            self._draft = text

    def get_draft(self) -> str:
        with self._draft_lock:
            return self._draft

    def clear_draft(self) -> None:
        with self._draft_lock:
            self._draft = ""


class CleanupMode:
    """Main-thread controller: saved preference, sessions, worker and recovery."""

    def __init__(
        self,
        cleaner,
        entry,
        path: Path,
        submit: Callable = background,
        comparison=None,
        memory: BoxMemory | None = None,
        replacer=None,
    ) -> None:
        self.comparison = comparison
        self.memory = memory or BoxMemory()
        self.replacer = replacer if replacer is not None else NoReplacement()
        self._cleaner = cleaner
        self._entry = entry
        self._path = path
        self._submit = submit
        self._latest: Session | None = None
        self._presentation_key = 0
        self._sessions: list[Session] = []
        self._pending: Session | None = None
        self._busy = False
        self._closed = False
        self._results: Queue = Queue(maxsize=1)
        self.mode: Mode = CLEANUP
        self.error: str | None = None
        self.status = ""
        self.result = ""
        self.diff = ()  # what cleanup changed; memory only
        self.transcript = Transcript()
        self.chosen = ""  # the model whose text the owner picked
        self.said = ""  # the words of a `fix` that produced a correction
        self.old_text = ""  # what a replacement removed, or may have
        self.unsent = ""  # a correction cut off after the old text may have gone
        self.quit_warning = ""
        self.on_applied: Callable[[], None] = lambda: None
        self.on_failed: Callable[[], None] = lambda: None
        self.on_correction: Callable[[str], None] = lambda _text: None  # clipboard
        try:
            self.enabled = path.read_text().strip() == "on"
        except (OSError, UnicodeError):
            self.enabled = False
        if self.enabled and not cleaner.available:
            self.enabled = False
            self.error = UNAVAILABLE
        self._prepare()

    @property
    def processing(self) -> bool:
        return not self._closed and (
            self._busy or self._pending is not None or self.replacer.busy
        )

    @property
    def command_heard(self) -> bool:
        """Output text holds streamed words that are being taken as a command."""
        session = self._latest
        if not (session and session.enabled and self.transcript.streamed):
            return False
        if session.closed:
            return session.waiting
        return trigger_state(self.transcript.text)

    @property
    def holding_engine(self) -> bool:
        """Keep the input method after delivery; never while replacement is off."""
        return not self._closed and self.enabled and self.replacer.holds_engine

    def set_enabled(self, enabled: bool) -> None:
        """The current passage keeps the preference it started with."""
        if enabled and not self._cleaner.available:
            self.error = UNAVAILABLE
            return
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("on\n" if enabled else "off\n")
        except OSError:
            self.error = "The Cleanup preference could not be saved."
            return
        self.enabled = enabled
        self.error = None
        self._prepare()

    @property
    def settings_error(self) -> str | None:
        """A saved-settings problem, which outlives any one passage."""
        return self.comparison.error if self.comparison else None

    @property
    def models(self) -> tuple[str, ...]:
        names = getattr(self._cleaner, "names", ())
        return names if isinstance(names, tuple) else ()  # () for a single cleaner

    @property
    def model(self) -> str:
        return getattr(self._cleaner, "selected", "")

    def set_model(self, name: str) -> None:
        """Applies from the next cleanup."""
        self._cleaner.select(name)
        self.error = None if self._cleaner.available else UNAVAILABLE
        self._prepare()

    def _prepare(self) -> None:
        """Warm only enabled cleanup, without blocking the window or microphone."""
        if self.enabled:
            try:
                self._cleaner.prepare()
            except Exception:
                logger.debug("Cleanup warm-up deferred until needed.")

    def begin(self) -> Session:
        """A newer dictation revokes every older automatic replacement."""
        if self._latest and self._latest.token is not None:
            self._entry.invalidate_passage(self._latest.token)
        self.transcript.clear()  # Output text starts empty with each Super+Z
        token = self._entry.begin_passage(preview=self.enabled)
        session = Session(self.enabled, token)
        if not self._is_private(session):
            # What the box holds before our preview appears, on every platform.
            box = self.memory.target(pending_words=True) or ""
            session.context = box[-MAX_CONTEXT_CHARS:]
        self._sessions.append(session)
        self._latest = session
        self._presentation_key += 1
        self._pending = None
        self.mode = CLEANUP
        self.error = None
        self.status = ""
        self.result, self.diff = "", ()
        self.chosen = self.said = self.old_text = self.unsent = ""
        if self.comparison:
            self.comparison.clear("superseded")
        self.replacer.abort()  # last, so that its warning stays up
        return session

    def _is_private(self, session: Session) -> bool:
        """Check both sticky session state and live focused-field privacy."""
        return (
            session.private
            or getattr(session.token, "sensitive", False) is True
            or getattr(self._entry, "private_field", False) is True
        )

    def drain(self, session: Session) -> None:
        """Deliver on the main thread before retaining words or testing completion."""
        capture = getattr(type(self._entry), "capture_fix_baseline", None)
        while True:
            try:
                text = session.words.get_nowait()
            except Empty:
                break
            if self._closed or session.closed or session is not self._latest:
                continue
            if (
                capture is not None
                and session.enabled
                and not session.text
                and parse_command(text).mode == FIX
            ):
                capture(self._entry, session.token)
            self._entry.commit_passage(session.token, text)
            if self._is_private(session):
                self._suppress(session)
                continue
            self.transcript.add(text)
            if len(session.text) + len(text) <= MAX_INPUT_CHARS:
                session.text += text
            else:
                session.overflow = True
        self._sync_draft(session)

    def _update_entry_draft(self, token, draft: str) -> None:
        update = getattr(self._entry, "update_draft", None)
        if callable(update):
            update(token, draft)

    def _sync_draft(self, session: Session) -> None:
        """Sync pending local draft outside the words queue; suppress if private."""
        if self._closed or session.closed or session is not self._latest:
            return
        draft = session.get_draft()
        if self._is_private(session):
            if draft or self.transcript.draft:
                self._suppress(session)
            else:
                self.transcript.set_draft("")
                self._update_entry_draft(session.token, "")
            return
        self.transcript.set_draft(draft)
        self._update_entry_draft(session.token, draft)

    def _suppress(self, session):
        if not session.private:
            self._feedback(self.on_failed)
        session.private = True
        session.clear_draft()
        self._update_entry_draft(session.token, "")
        if self.comparison:
            self.comparison.clear("private")
        self.transcript.clear()
        session.text = ""
        self.error = "Password field: speech is not kept in Output or sent for cleanup."

    def release(self, session: Session) -> None:
        """Mic off: show what has arrived, then watch for the user moving on."""
        self._entry.input_stopped(session.token)
        self.drain(session)

    @staticmethod
    def _moved_on(session: Session) -> bool:
        """The user submitted, typed or left: the field must not change any more."""
        return getattr(session.token, "abandoned", False) is True

    def _skip_reason(self, session: Session, failed: bool) -> tuple[str, str] | None:
        """Check stream, overflow, and privacy guards before command parsing."""
        if failed:
            return (
                "stream_error",
                "Cleanup skipped: final words were not confirmed. Original text kept.",
            )
        if session.overflow:
            return (
                "overflow",
                "Cleanup skipped: dictation was too long. Original text kept.",
            )
        if self._is_private(session):
            return (
                "sensitive",
                "Cleanup skipped in a private field. Original text kept.",
            )
        return None

    def _skip_session(
        self,
        session: Session,
        reason: str,
        error: str,
        *,
        play_sound: bool = True,
    ) -> None:
        self._entry.invalidate_passage(session.token)
        logger.info("Cleanup phase=skipped reason=%s mode=%s", reason, session.mode)
        if reason == "sensitive":
            self._suppress(session)
            return
        self.error = error
        if play_sound:
            self._feedback(self.on_failed)

    def _prepare_command(self, session: Session) -> bool:
        """Parse a completed transcript; False if there is nothing to send."""
        parsed = parse_command(session.text)
        session.mode = parsed.mode
        session.input_text = parsed.text
        if session.mode == FIX:
            return self._prepare_fix(session)  # always False: no model is asked
        if session.mode == PROMPT and not session.input_text:
            self.mode = PROMPT
            self._skip_session(
                session,
                "empty_prompt",
                "No prompt text followed 'prompt'. Original text kept.",
            )
            return False
        return True

    def _prepare_fix(self, session: Session) -> bool:
        """Settle a `fix` now, as the dictation ends. No model is asked: False."""
        self.mode = FIX
        fix_delivery.prepare(
            session,
            self.memory,
            self._entry,
            self.replacer,
            lambda: self._is_private(session),
            lambda outcome: self._show_fix(session, outcome),
        )
        return False

    def _remember_dictation(self, session: Session) -> None:
        """Keep the words for a later `fix`; a `fix` itself is not a dictation."""
        if self._is_private(session) or not session.text.strip():
            return
        if session.overflow:
            self.memory.remember("")  # part of a dictation is not the dictation
        elif not (session.enabled and parse_command(session.text).mode == FIX):
            self.memory.remember(session.text)

    def finish(self, session: Session, failed: bool = False) -> None:
        self.drain(session)
        session.closed = True
        session.clear_draft()
        if session is self._latest:
            self.transcript.set_draft("")
            self._update_entry_draft(session.token, "")
        if session in self._sessions:
            self._sessions.remove(session)
        current = not self._closed and session is self._latest
        if current:
            self._remember_dictation(session)
        if not (current and session.enabled):
            logger.info(
                "Cleanup phase=skipped reason=inactive_or_superseded mode=%s",
                session.mode,
            )
            return
        if skip := self._skip_reason(session, failed):
            reason, error = skip
            self._skip_session(session, reason, error, play_sound=not failed)
            return
        if not session.text.strip():
            self._entry.invalidate_passage(session.token)
            return
        if not self._prepare_command(session):
            return
        self._entry.seal_passage(session.token)
        session.waiting = session.mode != CLEANUP
        if self._busy:
            self._pending = session
            self.mode = session.mode
            self.status = _COPY[session.mode]["working"]
        else:
            self._launch(session)

    def _model_context(self, session: Session) -> str:
        return "" if session.mode == PROMPT else session.context

    def _launch(self, session: Session) -> None:
        self._busy = True
        self.mode = session.mode
        self.status = _COPY[session.mode]["working"]
        context = self._model_context(session)
        text = session.input_text
        report = None
        if self.comparison:
            report = self.comparison.start(text, context, mode=session.mode)
        logger.info(
            "Cleanup phase=started mode=%s input_chars=%d context_chars=%d",
            session.mode,
            len(text),
            len(context),
        )

        def work() -> None:
            started = time.monotonic()
            try:
                measurement = getattr(report, "measure", None)
                options = {"measure": measurement} if measurement is not None else {}
                value = self._cleaner.clean(text, context, mode=session.mode, **options)
                completed = time.monotonic()
                error = None
            except CleanupError as exc:
                completed = time.monotonic()
                value = ""
                error = str(exc)
            except Exception:
                completed = time.monotonic()
                # The CLI's error/body may contain text or credentials.
                value = ""
                error = _COPY[session.mode]["unexpected"]
            logger.info(
                "Cleanup phase=model_finished mode=%s elapsed_ms=%d "
                "output_chars=%d failed=%s",
                session.mode,
                (completed - started) * 1000,
                len(value),
                bool(error),
            )
            if report:
                if getattr(report, "measure", None) is not None:
                    report(completed - started, value, error, completed)
                else:
                    report(completed - started, value, error)
            self._results.put((session, value, error))

        self._submit(work)

    def sync(self) -> None:
        """Apply worker results on the main thread, with session identity checks."""
        if self.comparison:
            if self._latest and self._is_private(self._latest):
                self.comparison.clear("private")
            self.comparison.sync()
        try:
            session, value, error = self._results.get_nowait()
        except Empty:
            return
        self._busy = session.waiting = False
        if not self._closed and session is self._latest:
            self._accept(session, value, error)
        if self._pending and not self._closed:
            pending, self._pending = self._pending, None
            if pending is self._latest:
                self._launch(pending)

    @property
    def presentation_key(self) -> int:
        """Opaque passage identity lets hosts reject stale rendered actions."""
        return self._presentation_key

    @property
    def presentation_private(self) -> bool:
        return self._closed or bool(self._latest and self._is_private(self._latest))

    @property
    def can_choose(self) -> bool:
        session = self._latest
        return bool(
            session
            and not self.presentation_private
            and session.mode != FIX
            and not self.replacer.busy
        )

    def choose(self, name: str, value: str) -> None:
        """The owner's pick goes to Output text; the field is never rewritten."""
        session = self._latest
        if not self.can_choose:
            return  # private/fix passages and in-flight keys cannot be chosen
        session.chosen = True
        self.chosen, self.error, self.result = name, None, ""
        self.memory.remember(self._record(session, value))
        whose = f"{name}'s" if name else "this"
        self.status = _COPY[session.mode]["chosen"].format(whose=whose)
        logger.info(
            "Cleanup phase=chosen model=%s mode=%s",
            name or "selected",
            session.mode,
        )

    def _accept(self, session: Session, value: str, error: str | None) -> None:
        """Complete owned preview or finalize the original and offer recovery."""
        if session.chosen:
            self._entry.invalidate_passage(session.token)
            return
        if self._moved_on(session):
            logger.info("Cleanup phase=kept_aside reason=moved_on")
            self._keep_aside(session, value, error)
            return
        self.error = error
        self.status = ""
        if error:
            logger.info(
                "Cleanup phase=skipped reason=model_error mode=%s", session.mode
            )
            self._entry.invalidate_passage(session.token)
            self._feedback(self.on_failed)
            return
        if value:
            self._apply(session, value)
        else:
            self._entry.invalidate_passage(session.token)  # nothing to put there

    def _apply(self, session: Session, value: str) -> None:
        """Put the answer in the field, or keep the words and offer it."""
        token = session.token
        logger.info(
            "Cleanup phase=apply mode=%s words_chars=%d input_chars=%d "
            "output_chars=%d same_as_words=%s preview=%s landed_chars=%d",
            session.mode,
            len(session.text),
            len(session.input_text),
            len(value),
            value.strip() == session.text.strip(),
            bool(getattr(token, "preedit_active", False)),
            len(getattr(token, "landed", "") or ""),
        )
        if session.mode == CLEANUP and value.strip() == session.text.strip():
            # Nothing improved: just drop the underline, with no "improved" sound.
            self._entry.invalidate_passage(session.token)
            self.status = self._with_verdict("No edits needed.")
            self.result, self.diff = "", ()
            logger.info("Cleanup phase=applied changed=False mode=%s", session.mode)
            return
        replacement = self._record(session, value)

        def settle(outcome: Replacement) -> None:
            self._replaced(session, value, replacement, outcome)

        outcome = self._entry.replace_passage(session.token, session.text, replacement)
        logger.info("Cleanup phase=preview_swap outcome=%s", outcome.value)
        if outcome is Replacement.SENT:
            settle(outcome)  # a live preview was swapped
        else:  # the words are ordinary text in the box
            self.replacer.replace_words(
                session.token, session.text, replacement, settle
            )

    def _replaced(
        self, session: Session, value: str, replacement: str, outcome: Replacement
    ) -> None:
        """Say what became of the box; `outcome` may arrive after a short wait."""
        if self._closed:
            return
        current = session is self._latest
        if outcome is Replacement.SENT:
            self.memory.remember(replacement)
            logger.info("Cleanup phase=applied changed=True mode=%s", session.mode)
            if current:
                self.status = self._with_verdict(_COPY[session.mode]["applied"])
                self.result = ""
                self._feedback(self.on_applied)
            return
        self._entry.invalidate_passage(session.token)
        logger.info(
            "Cleanup phase=recovery reason=%s outcome=%s mode=%s",
            getattr(session.token, "reason", "preview_unavailable"),
            outcome.value,
            session.mode,
        )
        if outcome is Replacement.UNCERTAIN:
            self.error = fix_delivery.UNCERTAIN  # stays up over a new dictation
        elif current:
            self.error = _COPY[session.mode]["recovery"]
        else:
            return
        if current:
            self.status = ""
            self.result = replacement if session.mode == PROMPT else value
        self._feedback(self.on_failed)

    def _show_fix(self, session: Session, outcome: fix_delivery.Outcome) -> None:
        if self._closed:
            return
        self.status, self.error = outcome.status, outcome.error
        self.old_text = outcome.old
        self.unsent = outcome.correction if outcome.old and outcome.error else ""
        # A removal cut off by a new dictation must leave that dictation's text.
        if outcome.correction and session is self._latest:
            self._show_correction(session, outcome.correction, copy=not outcome.old)
        logger.info(
            "Cleanup phase=fix_settled produced=%s from_box=%s mode=%s",
            bool(outcome.correction),
            session.source.from_box,
            session.mode,
        )
        if outcome.error:
            self._feedback(self.on_failed)
        elif outcome.old:
            self._feedback(self.on_applied)  # sent: the owner still has to check

    def _show_correction(
        self, session: Session, correction: str, copy: bool = True
    ) -> None:
        """Output text, marked changes, clipboard and what a later `fix` builds on."""
        self.transcript.replace(correction)
        self.diff = changes(session.source.text, correction)
        self.result = correction
        self.said = session.text.strip()
        self.memory.remember(correction)
        if copy:
            self._feedback(lambda: self.on_correction(correction))

    def _record(self, session: Session, value: str) -> str:
        """Put the cleaned passage or prompt answer in Output text."""
        if session.mode == PROMPT:
            replacement = value.strip()
            self.diff = ()
            self.transcript.replace(replacement)
            return replacement
        trailing = session.text[len(session.text.rstrip()) :]
        replacement = value.rstrip() + trailing
        self.diff = changes(session.text, value)
        self.transcript.replace(replacement)
        return replacement

    def _keep_aside(self, session: Session, value: str, error: str | None) -> None:
        """Quietly: no sound or notification, and nothing more goes in the field."""
        self.error, self.result = None, ""
        if error:
            self.status = error
        elif not value:
            self.status = (
                self._with_verdict("No edits needed.")
                if session.mode == CLEANUP
                else ""
            )
        elif session.mode == CLEANUP and value.strip() == session.text.strip():
            self.status = self._with_verdict("No edits needed.")
        else:
            self._record(session, value)
            self.status = self._with_verdict(_COPY[session.mode]["moved_on"])
        logger.info(
            "Cleanup phase=kept_aside failed=%s reason=%s mode=%s",
            bool(error),
            getattr(session.token, "reason", ""),
            session.mode,
        )

    def _with_verdict(self, status: str) -> str:
        verdict = getattr(self._cleaner, "verdict", "")
        return f"{status} {verdict}" if verdict and isinstance(verdict, str) else status

    @staticmethod
    def _feedback(callback: Callable[[], None]) -> None:
        try:
            callback()
        except Exception:
            logger.debug("Cleanup audio feedback unavailable.")

    def _drain_results(self) -> None:
        """Drop unread worker payloads from memory on shutdown."""
        while True:
            try:
                self._results.get_nowait()
            except Empty:
                return

    def shutdown(self) -> None:
        """No late result may touch a field after Quit."""
        self._closed = True
        if self.replacer.busy:
            self.quit_warning = fix_delivery.UNCERTAIN
            self.replacer.abort()
            self._feedback(self.on_failed)
        latest = self._latest
        for session in self._sessions:
            session.closed = True
            session.clear_draft()
        if latest is not None:
            latest.closed = True
            latest.clear_draft()
        self._sessions.clear()
        self._pending = self._latest = None
        self._drain_results()
        self.mode = CLEANUP
        self.result, self.diff = "", ()
        self.said = self.old_text = self.unsent = ""
        self.transcript.clear()
        try:
            if self.comparison:
                self.comparison.clear("shutdown")
                self.comparison.cancel()
            self._cleaner.cancel()
        finally:
            if latest and latest.token is not None:
                self._entry.invalidate_passage(latest.token)
            self.memory.clear()  # after the preview above is entered
