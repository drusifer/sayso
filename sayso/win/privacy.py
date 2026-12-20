"""Access focused controls on bounded, COM-owning workers."""

import logging
from dataclasses import dataclass
from queue import Queue
from threading import Event, Thread
from time import monotonic

from sayso.replacement import Replacement

logger = logging.getLogger("sayso.win.privacy")
VALUE_DEADLINE = 1.0


@dataclass(frozen=True)
class Focus:
    element: object
    password: bool | None
    editable: bool | None = True


class Privacy:
    """Preserve positive password evidence independently of delivery metadata."""

    def __init__(self, automation=None):
        self._reader = None  # reads box text on its own worker, see before_caret
        self._pending = None
        self._disables = True  # a late answer ends this probe for good
        self._automation = automation
        self._text_pattern = None
        self._value_interface = None
        self._attempted = automation is not None
        self._injected = automation is not None
        self._requests = Queue(maxsize=1)
        self._worker = None
        self._disabled = False

    def _connect(self):
        if not self._attempted:
            self._attempted = True
            import comtypes.client

            module = comtypes.client.GetModule("UIAutomationCore.dll")
            automation = comtypes.client.CreateObject(
                module.CUIAutomation8, interface=module.IUIAutomation2
            )
            automation.ConnectionTimeout = 200
            automation.TransactionTimeout = 200
            if (
                automation.ConnectionTimeout != 200
                or automation.TransactionTimeout != 200
            ):
                raise RuntimeError("UI Automation timeouts were not applied.")
            self._text_pattern = module.IUIAutomationTextPattern
            self._value_interface = module.IUIAutomationValuePattern
            self._automation = automation
        return self._automation

    def focused(self) -> Focus:
        return self._call(self._read, Focus(None, None), 0.3)

    def before_caret(self, count: int) -> tuple[Focus, str | None]:
        """The focus, and up to `count` characters before a bare caret in it.

        None if that cannot be told: no text pattern or a failure. "" for a
        selection, which a BackSpace would remove instead. Never logged.
        """
        if self._reader is None:
            if self._injected:
                return self._read_before(count)
        reader = self._text_worker()
        unread = (Focus(None, None), None)
        return reader._call(lambda: reader._read_before(count), unread, 1.0)

    def _text_worker(self):
        # Apart from the focus probe: a slow box costs this read and nothing else.
        if self._injected:
            return self
        if self._reader is None:
            self._reader = Privacy()
        self._reader._disables = False
        return self._reader

    def edit_value(self, identity: object) -> str | None:
        """Read the value of the original writable edit, never a document range."""
        reader = self._text_worker()
        return reader._call(lambda: reader._edit_value(identity), None, VALUE_DEADLINE)

    def set_edit_value(self, identity, expected, corrected, window_matches):
        """Write only to the original edit while its entire value still matches."""
        reader = self._text_worker()
        deadline = monotonic() + VALUE_DEADLINE
        return reader._call(
            lambda: reader._set_edit_value(
                identity, expected, corrected, window_matches, deadline
            ),
            Replacement.UNTOUCHED,
            VALUE_DEADLINE,
            timed_out=Replacement.UNCERTAIN,
        )

    def _call(self, job, unavailable, deadline, *, timed_out=None):
        if self._injected:
            return job()
        if self._disabled:
            return unavailable
        if self._worker is None:
            self._worker = Thread(target=self._work, daemon=True)
            self._worker.start()
        if self._pending is not None and not self._pending.is_set():
            return unavailable  # still on an earlier, slower request
        done, result = Event(), []
        self._pending = done
        self._requests.put_nowait((job, done, result))
        if not done.wait(deadline):
            self._disabled = self._disables
            logger.warning("UIA response deadline exceeded disabled=%s", self._disabled)
            return unavailable if timed_out is None else timed_out
        return result[0]

    def _focused_edit(self, identity):
        element = self._connect().GetFocusedElement()
        password = element.CurrentIsPassword
        if (
            type(password) not in (bool, int)
            or password != 0
            or element.CurrentControlType != 50004  # UIA_EditControlTypeId
            or tuple(element.GetRuntimeId()) != identity
            or not element.CurrentIsEnabled
            or element.CurrentClassName.lower().startswith("richedit")
        ):
            return element, None
        pattern = element.GetCurrentPattern(10002)  # UIA_ValuePatternId
        if pattern:
            value = pattern.QueryInterface(self._value_interface)
            read_only = value.CurrentIsReadOnly
            if type(read_only) in (bool, int) and read_only == 0:
                return element, value
        return element, None

    def _edit_value(self, identity):
        try:
            element, value = self._focused_edit(identity)
            text = value.CurrentValue if value is not None else None
            if isinstance(text, str) and element.CurrentHasKeyboardFocus:
                return text
        except Exception as error:
            logger.warning("UIA edit value unavailable (%s)", type(error).__name__)
        return None

    def _set_edit_value(self, identity, expected, corrected, window_matches, deadline):
        try:
            element, value = self._focused_edit(identity)
            if (
                value is None
                or value.CurrentValue != expected
                or not element.CurrentHasKeyboardFocus
                or not window_matches()
                or monotonic() >= deadline
            ):
                return Replacement.UNTOUCHED
        except Exception as error:
            logger.warning("UIA edit verification failed (%s)", type(error).__name__)
            return Replacement.UNTOUCHED
        try:
            value.SetValue(corrected)
            if value.CurrentValue != corrected:
                return Replacement.UNCERTAIN
        except Exception as error:
            logger.warning("UIA edit write failed (%s)", type(error).__name__)
            return Replacement.UNCERTAIN
        return Replacement.SENT

    def _work(self):
        import comtypes

        comtypes.CoInitialize()
        try:
            while True:
                request = self._requests.get()
                if request is None:
                    return
                job, done, result = request
                result.append(job())
                done.set()
                if self._disabled:
                    return
        finally:
            self._automation = None
            comtypes.CoUninitialize()

    def close(self):
        if self._reader is not None:
            self._reader.close()
        self._disabled = True
        if self._worker is not None and self._requests.empty():
            self._requests.put_nowait(None)

    def _read(self) -> Focus:
        password = None
        try:
            automation = self._connect()
            element = automation.GetFocusedElement()
            password = element.CurrentIsPassword
            if type(password) not in (bool, int) or password not in (0, 1):
                password = None
            else:
                password = bool(password)
            identity = tuple(element.GetRuntimeId())
            return Focus(identity or None, password, _editable(element))
        except Exception as error:
            logger.warning("UIA metadata unavailable (%s)", type(error).__name__)
            return Focus(None, True if password is True else None, None)

    def _read_before(self, count: int) -> tuple[Focus, str | None]:
        focus = self._read()
        if focus.password is not False or focus.element is None:
            return focus, None
        try:
            element = self._automation.GetFocusedElement()
            if tuple(element.GetRuntimeId()) != focus.element:
                return focus, None
            pattern = element.GetCurrentPattern(10014)  # UIA_TextPatternId
            if not pattern:
                return focus, None
            selection = pattern.QueryInterface(self._text_pattern).GetSelection()
            if selection.Length != 1:
                return focus, None
            caret = selection.GetElement(0)
            if caret.CompareEndpoints(0, caret, 1) != 0:  # start to end: selected
                return focus, ""
            before = caret.Clone()
            before.MoveEndpointByUnit(0, 0, -count)  # its start, by characters
            return focus, before.GetText(-1)
        except Exception as error:
            logger.warning("UIA text unavailable (%s)", type(error).__name__)
            return focus, None

    def same(self, before: Focus, after: Focus) -> bool:
        return before.element is not None and before.element == after.element


def _editable(element):
    """Only positive field metadata authorizes injection; never read its value."""
    if element.CurrentControlType in (50004, 50030):  # Edit / Document
        readonly = element.GetCurrentPropertyValue(30046)  # Value.IsReadOnly
        return not readonly if type(readonly) is bool else None
    if element.CurrentControlType in (50000, 50002, 50005, 50006, 50011, 50020):
        return False  # Button, CheckBox, Hyperlink, Image, MenuItem, Text
    return None
