import QtQuick
import QtQuick.Controls
import SaySo

ScrollView {
    id: view
    property var segments: []
    property bool canChoose: false
    property string accessibleTitle: "Changes"
    property string placeholderText: ""
    property int passage: 0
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
        background: null  // the surrounding card is the one boundary
        leftPadding: 12
        rightPadding: 12
        topPadding: 8
        bottomPadding: 8
        textFormat: TextEdit.RichText
        Accessible.name: view.accessibleTitle
        DiffDocument {
            id: diff
            document: text.textDocument
            segments: view.segments
            passage: view.passage
            // A new answer is read from its beginning; unchanged answers are left alone.
            onChanged: {
                text.cursorPosition = 0
                if (view.contentItem)
                    view.contentItem.contentY = 0
            }
        }
        TapHandler {
            gesturePolicy: TapHandler.DragThreshold
            onTapped: if (view.canChoose && !text.selectedText.length) view.chosen()
        }
        Keys.onReturnPressed: if (view.canChoose && !selectedText.length) view.chosen()
    }
}
