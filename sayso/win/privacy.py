"""Read only focused-element metadata on one bounded, COM-owning worker."""

import logging
from dataclasses import dataclass
from queue import Queue
from threading import Event, Thread

logger = logging.getLogger("sayso.win.privacy")


@dataclass(frozen=True)
class Focus:
    element: object
    password: bool | None
    editable: bool | None = True


class Privacy:
    """Preserve positive password evidence independently of delivery metadata."""

    def __init__(self, automation=None):
        self._automation = automation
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
            self._automation = automation
        return self._automation

    def focused(self) -> Focus:
        if self._injected:
            return self._read()
        if self._disabled:
            return Focus(None, None)
        if self._worker is None:
            self._worker = Thread(target=self._work, daemon=True)
            self._worker.start()
        done, result = Event(), []
        self._requests.put_nowait((done, result))
        if not done.wait(0.3):
            self._disabled = True
            logger.warning("UIA probe disabled: response deadline exceeded")
            return Focus(None, None)
        return result[0]

    def _work(self):
        import comtypes

        comtypes.CoInitialize()
        try:
            while True:
                request = self._requests.get()
                if request is None:
                    return
                done, result = request
                result.append(self._read())
                done.set()
                if self._disabled:
                    return
        finally:
            self._automation = None
            comtypes.CoUninitialize()

    def close(self):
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
