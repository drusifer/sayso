"""UIA failures and password metadata never imply permission to retain speech."""

# Pytest assertions express contract expectations, not runtime security gates.
# ruff: noqa: S101

from threading import Event
from types import SimpleNamespace

import pytest

from sayso.replacement import Replacement
from sayso.win.privacy import Privacy


class Automation:
    def __init__(self, password=False, control=50004):
        self.element = SimpleNamespace(
            CurrentIsPassword=password,
            CurrentControlType=control,
            GetRuntimeId=lambda: (42, 1),
            GetCurrentPropertyValue=lambda _property: False,
        )

    def GetFocusedElement(self):  # noqa: N802
        return self.element

    def CompareElements(self, first, second):  # noqa: N802
        return first is second


def test_password_unknown_and_container_metadata():
    for password, control, expected in (
        (False, 50004, False),
        (True, 50004, True),
        (None, 50004, None),
        (False, 50032, False),
        (False, 50033, False),
    ):
        assert Privacy(Automation(password, control)).focused().password is expected


def test_focus_identity_changes_and_failures():
    automation = Automation()
    privacy = Privacy(automation)
    before = privacy.focused()
    assert privacy.same(before, privacy.focused())
    automation.element = None
    after = privacy.focused()
    assert after.password is None
    assert not privacy.same(before, after)


def test_provider_exception_is_unknown():
    class Failed:
        def GetFocusedElement(self):  # noqa: N802
            raise OSError("provider unavailable")

    assert Privacy(Failed()).focused().password is None


@pytest.mark.parametrize("operation", ["GetRuntimeId", "GetCurrentPropertyValue"])
def test_known_password_survives_later_metadata_failure(operation):
    automation = Automation(password=True)

    def fail(*_args):
        raise OSError("metadata unavailable")

    setattr(automation.element, operation, fail)
    focus = Privacy(automation).focused()
    assert focus.password is True
    assert focus.element is None
    assert focus.editable is None


def test_editability_is_separate_from_public_privacy():
    automation = Automation()
    assert Privacy(automation).focused().editable is True
    automation.element.GetCurrentPropertyValue = lambda _property: True
    focus = Privacy(automation).focused()
    assert focus.password is False
    assert focus.editable is False
    focus = Privacy(Automation(control=50000)).focused()
    assert focus.password is False
    assert focus.editable is False
    focus = Privacy(Automation(control=50033)).focused()
    assert focus.password is False
    assert focus.editable is None


class EditValue:
    CurrentIsReadOnly = False

    def __init__(self):
        self.CurrentValue = "previous\r\nwhole value"
        self.writes = []

    def QueryInterface(self, _interface):  # noqa: N802
        return self

    def SetValue(self, corrected):  # noqa: N802
        self.writes.append(corrected)
        self.CurrentValue = corrected


def writable_edit():
    automation = Automation()
    element = automation.element
    element.CurrentHasKeyboardFocus = element.CurrentIsEnabled = True
    element.CurrentClassName = "Edit"
    value = EditValue()

    def pattern(ident):
        assert ident == 10002
        return value

    element.GetCurrentPattern = pattern
    return automation, Privacy(automation), value


def test_windows_reads_and_writes_only_the_whole_control_value():
    _automation, privacy, value = writable_edit()
    identity = privacy.focused().element
    expected = privacy.edit_value(identity)
    assert expected == "previous\r\nwhole value"
    corrected = "new\r\nwhole value"
    assert privacy.set_edit_value(identity, expected, corrected, lambda: True) is (
        Replacement.SENT
    )
    assert value.writes == [corrected]


@pytest.mark.parametrize(
    "change",
    [
        lambda element, _value: setattr(element, "CurrentHasKeyboardFocus", False),
        lambda element, _value: setattr(element, "GetRuntimeId", lambda: (12, 3)),
        lambda element, _value: setattr(element, "CurrentIsPassword", True),
        lambda element, _value: setattr(element, "CurrentIsEnabled", False),
        lambda element, _value: setattr(element, "CurrentControlType", 50030),
        lambda element, _value: setattr(element, "CurrentClassName", "RichEdit20W"),
        lambda _element, value: setattr(value, "CurrentValue", "user typed ahead"),
        lambda _element, value: setattr(value, "CurrentIsReadOnly", True),
    ],
)
def test_whole_field_write_revalidates_field_and_value(change):
    automation, privacy, value = writable_edit()
    identity = privacy.focused().element
    expected = privacy.edit_value(identity)
    change(automation.element, value)
    assert privacy.set_edit_value(identity, expected, "new", lambda: True) is (
        Replacement.UNTOUCHED
    )
    assert value.writes == []


def test_whole_field_write_checks_what_the_target_kept():
    _automation, privacy, value = writable_edit()
    identity = privacy.focused().element
    expected = privacy.edit_value(identity)
    value.SetValue = lambda corrected: setattr(value, "CurrentValue", corrected[:1])
    assert privacy.set_edit_value(identity, expected, "new", lambda: True) is (
        Replacement.UNCERTAIN
    )


def test_timed_out_worker_is_never_replaced_or_its_late_result_used():
    probe = Privacy()
    release = Event()
    probe._work = lambda: release.wait(2)
    try:
        assert probe.focused().password is None
        worker = probe._worker
        assert probe.focused().password is None
        assert probe._worker is worker
        probe.close()
    finally:
        release.set()
        worker.join(1)
    assert not worker.is_alive()
