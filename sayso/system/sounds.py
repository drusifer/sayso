"""Nonblocking Qt playback on the owning main thread, on every platform."""

from PySide6.QtCore import QObject, QTimer, QUrl, Signal, Slot
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

from sayso.cue_queue import CueQueue
from sayso.sound_cues import system_sounds


class Sounds(QObject):
    requested = Signal(str)

    def __init__(self, *, player=None, paths=None) -> None:
        super().__init__()
        self._queue = CueQueue()
        self._paths = system_sounds() if paths is None else paths
        self._closed = False
        self._player = player
        self._output = None
        if player is None and self._paths:
            self._player = QMediaPlayer(self)
            self._output = QAudioOutput(self)
            self._player.setAudioOutput(self._output)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(2000)
        self._timer.timeout.connect(self.finished)
        self.requested.connect(self.enqueue)
        if self._player is not None:
            self._player.mediaStatusChanged.connect(self.status_changed)
            self._player.errorOccurred.connect(self.failed)

    def play(self, cue: str) -> None:
        if not self._closed:
            self.requested.emit(cue)

    @Slot(str)
    def enqueue(self, cue: str) -> None:
        if self._closed or self._player is None or cue not in self._paths:
            return
        if next_cue := self._queue.offer(cue):
            self.start_cue(next_cue)

    def start_cue(self, cue: str) -> None:
        try:
            self._player.setSource(QUrl.fromLocalFile(self._paths[cue]))
            self._player.play()
            self._timer.start()
        except (RuntimeError, OSError):
            self.close()  # missing player is silent; dictation remains usable

    def status_changed(self, status) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.finished()

    def failed(self, _error, _diagnostics) -> None:
        self.finished()

    @Slot()
    def finished(self) -> None:
        self._timer.stop()
        if self._closed or self._queue.current is None:
            return
        self._player.stop()
        if next_cue := self._queue.finish():
            self.start_cue(next_cue)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._timer.stop()
        self._queue.close()
        if self._player is not None:
            self._player.stop()
