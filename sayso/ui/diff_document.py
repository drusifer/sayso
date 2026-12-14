"""Insert literal segments into a Quick document; unchanged text keeps selection."""

from PySide6.QtCore import Property, QObject, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtQuick import QQuickTextDocument

from sayso.text_diff import ADDED, REMOVED, SAME


class DiffDocument(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._document = None
        self._segments = ()
        self._first = 0

    @Property(QQuickTextDocument, notify=changed)
    def document(self):
        return self._document

    @document.setter
    def document(self, value):
        self._document = value
        self._render()

    @Property("QVariantList", notify=changed)
    def segments(self):
        return list(self._segments)

    @segments.setter
    def segments(self, value):
        segments = tuple(tuple(segment) for segment in value)
        if segments != self._segments:
            self._segments = segments
            self._render()

    @Property(int, notify=changed)
    def firstChange(self):  # noqa: N802
        return self._first

    def _render(self):
        if self._document is None:
            return
        document = self._document.textDocument()
        document.clear()
        cursor = QTextCursor(document)
        first = None
        for kind, text in self._segments:
            if kind != SAME and first is None:
                first = cursor.position()
            style = QTextCharFormat()
            if kind == REMOVED:
                style.setBackground(QColor(224, 27, 36, 89))
                style.setFontStrikeOut(True)
            elif kind == ADDED:
                style.setBackground(QColor(46, 194, 126, 89))
            cursor.insertText(text, style)
        self._first = first or 0
        self.changed.emit()
