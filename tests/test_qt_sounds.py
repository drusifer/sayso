"""Qt playback uses fake players; queue rules run without any audio output."""

# ruff: noqa: S101
from unittest.mock import MagicMock

from PySide6.QtGui import QGuiApplication

from sayso.cue_queue import CueQueue
from sayso.sound_cues import CLEANUP, CLOSED, FAILED, READY
from sayso.system.sounds import Sounds


def test_cues_coalesce_and_queue_is_bounded():
    queue = CueQueue()
    assert queue.offer(READY) == READY
    for _ in range(1000):
        for cue in (READY, CLOSED, FAILED, CLEANUP):
            assert queue.offer(cue) is None
    assert len(queue.pending) <= 4
    assert queue.finish() == CLOSED
    queue.close()
    assert queue.offer(READY) is None
    assert queue.finish() is None


def test_completed_and_failed_cues_continue_and_quit_stops_everything():
    app = QGuiApplication.instance() or QGuiApplication([])
    player = MagicMock()
    sounds = Sounds(player=player, paths={READY: "/ready.oga", CLOSED: "/closed.oga"})
    sounds.play(READY)
    sounds.play(READY)
    sounds.play(CLOSED)
    assert player.play.call_count == 1
    sounds.failed(None, "sensitive backend diagnostics")
    assert player.play.call_count == 2
    sounds.close()
    sounds.close()
    player.stop.assert_called()
    sounds.play(READY)
    assert player.play.call_count == 2
    app.processEvents()


def test_missing_sounds_do_not_create_or_use_a_player():
    app = QGuiApplication.instance() or QGuiApplication([])
    player = MagicMock()
    sounds = Sounds(player=player, paths={})
    sounds.play(READY)
    sounds.close()
    player.play.assert_not_called()
    app.processEvents()
