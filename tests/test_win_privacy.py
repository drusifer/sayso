"""UIA failures and password metadata never imply permission to retain speech."""

# Pytest assertions express contract expectations, not runtime security gates.
# ruff: noqa: S101

from threading import Event
from types import SimpleNamespace

import pytest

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
