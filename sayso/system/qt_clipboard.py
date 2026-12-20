"""Insert text by pasting it, then give the clipboard back."""

from collections.abc import Callable

from PySide6.QtCore import QMimeData, Qt, QTimer
from PySide6.QtGui import QGuiApplication, QPixmap

RESTORE_MS = 500  # the app reads the clipboard after the keys reach it
_pending: tuple[QMimeData, QMimeData] | None = None
_restored: QMimeData | None = None


def _copy(data) -> QMimeData:
    """The clipboard's own object dies on the next change, so copy each format."""
    saved = QMimeData()
    if data is not None:
        for name in data.formats():
            saved.setData(name, data.data(name))
        if data.hasImage():
            saved.setImageData(data.imageData())
    return saved


def paste(text: str, press: Callable[[], bool | None]) -> bool | None:
    """Put `text` on the clipboard, `press` the paste keys, restore a little later."""
    global _pending
    clipboard = QGuiApplication.clipboard()
    current = clipboard.mimeData()
    # Overlapping pastes must keep the clipboard from before the first one.
    saved = _pending[1] if _pending and current is _pending[0] else _copy(current)
    clipboard.setText(text)
    pending = _pending = (clipboard.mimeData(), saved)
    sent = press()

    def restore() -> None:
        global _pending
        if _pending is not pending:
            return
        _pending = None
        if clipboard.mimeData() is pending[0]:
            _give_back(clipboard, saved)

    if sent is False:
        restore()
    else:
        QTimer.singleShot(RESTORE_MS, restore)
    return sent


def _give_back(clipboard, saved: QMimeData) -> None:
    global _restored
    formats = saved.formats()
    if not formats:
        clipboard.clear()
    elif formats == ["text/plain"]:
        clipboard.setText(saved.text())
    elif formats == ["application/x-qt-image"]:
        image = saved.imageData()
        if isinstance(image, QPixmap):
            clipboard.setPixmap(image)
        else:
            clipboard.setImage(image)
    else:
        clipboard.setMimeData(saved)
        if _restored is None:
            QGuiApplication.instance().aboutToQuit.connect(
                _keep_only_text, Qt.ConnectionType.SingleShotConnection
            )
        _restored = saved


def _keep_only_text() -> None:
    """Qt crashes at exit if the clipboard still holds an object made in Python."""
    global _restored
    restored, _restored = _restored, None
    clipboard = QGuiApplication.clipboard()
    if clipboard.mimeData() is not restored:
        return
    text = clipboard.text()
    if text:
        clipboard.setText(text)
    else:
        clipboard.clear()
