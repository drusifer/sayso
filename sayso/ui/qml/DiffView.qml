import QtQuick
import QtQuick.Controls
import SaySo

ScrollView {
    id: view
    property var segments: []
    property bool canChoose: false
    property string accessibleTitle: "Changes"
    property string placeholderText: ""
    signal chosen()
    clip: true
    contentWidth: availableWidth
    ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
    TextArea {
        id: text
        objectName: view.objectName + "Text"
        placeholderText: view.segments.length ? "" : view.placeholderText
        readOnly: true
        selectByMouse: true
        wrapMode: TextEdit.Wrap
        topInset: 0
        textFormat: TextEdit.RichText
        Accessible.name: view.accessibleTitle
        DiffDocument {
            id: diff
            document: text.textDocument
            segments: view.segments
            onChanged: {
                text.cursorPosition = firstChange
                if (view.contentItem)
                    view.contentItem.contentY = Math.max(0, text.cursorRectangle.y - 20)
            }
        }
        TapHandler {
            gesturePolicy: TapHandler.DragThreshold
            onTapped: if (view.canChoose && !text.selectedText.length) view.chosen()
        }
        Keys.onReturnPressed: if (view.canChoose && !selectedText.length) view.chosen()
    }
}
