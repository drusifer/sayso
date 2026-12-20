"""Stable QML rows project the existing immutable comparison results."""

from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt

from sayso.ui.presentation_data import qml_value

ROLES = (
    "resultId",
    "summary",
    "segments",
    "on",
    "locked",
    "picked",
    "chosen",
    "revision",
    "canChoose",
    "score",
    "seconds",
    "responseState",
    "timingBasis",
    "scoreTone",
    "timeScale",
    "responseDetail",
)


class ComparisonModel(QAbstractListModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows = []

    def roleNames(self):  # noqa: N802,V105 - Qt's native model interface
        return {Qt.UserRole + i: name.encode() for i, name in enumerate(ROLES)}

    def rowCount(self, parent=None):  # noqa: N802,V105 - Qt's native model interface
        return 0 if parent is not None and parent.isValid() else len(self._rows)

    def data(self, index, role=Qt.DisplayRole):
        number = role - Qt.UserRole
        if (
            index.isValid()
            and 0 <= index.row() < len(self._rows)
            and 0 <= number < len(ROLES)
        ):
            return qml_value(self._rows[index.row()][number])
        return None

    def update(self, state):
        cleanup = state.cleanup
        scale = max(
            [
                1.0,
                *(
                    r.seconds
                    for r in cleanup.comparison.results
                    if r.seconds is not None
                ),
            ]
        )
        rows = [
            (
                result.name,
                result.summary,
                result.diff,
                result.on,
                result.locked,
                result.picked,
                cleanup.chosen == result.name,
                state.revision,
                cleanup.can_choose and bool(result.diff),
                result.score,
                result.seconds,
                result.response_state,
                result.timing_basis,
                "neutral"
                if result.score is None
                else "red"
                if result.score < 0.3
                else "amber"
                if result.score < 0.7
                else "green",
                scale,
                result.response_detail,
            )
            for result in cleanup.comparison.results
        ]
        names = {row[0] for row in rows}
        for index in reversed(range(len(self._rows))):
            if self._rows[index][0] not in names:
                self.beginRemoveRows(QModelIndex(), index, index)
                self._rows.pop(index)
                self.endRemoveRows()
        for index, row in enumerate(rows):
            self._place(index, row)

    def _place(self, index, row):
        position = next(
            (i for i, existing in enumerate(self._rows) if existing[0] == row[0]),
            None,
        )
        if position is None:
            self.beginInsertRows(QModelIndex(), index, index)
            self._rows.insert(index, row)
            self.endInsertRows()
        elif position != index:
            self.beginMoveRows(QModelIndex(), position, position, QModelIndex(), index)
            self._rows.insert(index, self._rows.pop(position))
            self.endMoveRows()
        if self._rows[index] != row:
            old, self._rows[index] = self._rows[index], row
            roles = [
                Qt.UserRole + i
                for i, (before, after) in enumerate(zip(old, row, strict=True))
                if before != after
            ]
            self.dataChanged.emit(self.index(index), self.index(index), roles)
