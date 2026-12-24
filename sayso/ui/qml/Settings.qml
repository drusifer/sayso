import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Dialog {
    id: dialog
    objectName: "settingsDialog"
    required property var editor
    required property font helperFont
    required property color helperColor
    title: "Settings"
    modal: true
    focus: true
    width: Math.min(parent.width - 32, 720)
    height: Math.min(parent.height - 48, 760)
    anchors.centerIn: parent
    // Follows the live text, so it updates as the instructions are typed.
    readonly property bool rulesMatchBuiltIn:
        rulesEditor.text.trim() === (editor.fields.builtInRules || "").trim()
    onOpened: reveal.checked = false
    onClosed: editor.cancel()
    footer: RowLayout {
        spacing: 8
        Item { Layout.fillWidth: true }
        Button { text: "Cancel"; Layout.bottomMargin: dialog.bottomPadding; onClicked: dialog.close() }
        Button {
            objectName: "settingsSave"
            text: "Save"
            highlighted: true
            Layout.rightMargin: dialog.rightPadding
            Layout.bottomMargin: dialog.bottomPadding
            onClicked: dialog.editor.save()
        }
    }
    Connections { target: dialog.editor; function onSaved() { dialog.close() } }
    ScrollView {
        id: scroll
        anchors.fill: parent
        contentWidth: availableWidth
        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
        clip: true
        ColumnLayout {
            width: scroll.availableWidth
            spacing: 12
            Label { text: "Speech server" }
            Label { text: dialog.editor.fields.serverNote || ""; wrapMode: Text.WordWrap; font: dialog.helperFont; color: dialog.helperColor; Layout.fillWidth: true }
            Label { text: "Address" }
            TextField {
                objectName: "serverAddress"
                text: dialog.editor.fields.address || ""
                readOnly: !!dialog.editor.fields.locked?.server
                Accessible.name: "Speech server address"
                Layout.fillWidth: true
                onTextEdited: dialog.editor.setServer("address", text)
                onAccepted: dialog.editor.save()
            }
            Label { text: "API key" }
            TextField {
                objectName: "serverKey"
                text: dialog.editor.fields.key || ""
                readOnly: !!dialog.editor.fields.locked?.server
                echoMode: reveal.checked ? TextInput.Normal : TextInput.Password
                Accessible.name: "API key"
                Layout.fillWidth: true
                onTextEdited: dialog.editor.setServer("key", text)
                onAccepted: dialog.editor.save()
            }
            CheckBox { id: reveal; objectName: "revealKey"; text: "Show API key" }
            Label { text: "Hotkey" }
            Label { text: dialog.editor.fields.hotkeyNote || ""; wrapMode: Text.WordWrap; font: dialog.helperFont; color: dialog.helperColor; Layout.fillWidth: true }
            TextField {
                objectName: "hotkey"
                text: dialog.editor.fields.hotkey || ""
                Accessible.name: "Hotkey"
                Layout.fillWidth: true
                onTextEdited: dialog.editor.setHotkey(text)
                onAccepted: dialog.editor.save()
            }
            Label { text: "Models" }
            Label { text: dialog.editor.fields.modelsNote || ""; wrapMode: Text.WordWrap; font: dialog.helperFont; color: dialog.helperColor; Layout.fillWidth: true }
            Repeater {
                model: dialog.editor.fields.models || []
                ColumnLayout {
                    required property var modelData
                    Layout.fillWidth: true
                    Label { text: modelData.name }
                    TextField {
                        objectName: "model-" + modelData.name
                        text: modelData.value
                        readOnly: !!dialog.editor.fields.locked?.models
                        Accessible.name: modelData.name
                        Layout.fillWidth: true
                        onTextEdited: dialog.editor.setModel(modelData.name, text)
                        onAccepted: dialog.editor.save()
                    }
                }
            }
            Label { text: "Cleanup instructions" }
            Label { text: dialog.editor.fields.rulesNote || ""; wrapMode: Text.WordWrap; font: dialog.helperFont; color: dialog.helperColor; Layout.fillWidth: true }
            TextArea {
                id: rulesEditor
                objectName: "rulesEditor"
                text: dialog.editor.fields.rules || ""
                readOnly: !!dialog.editor.fields.locked?.rules
                wrapMode: TextEdit.Wrap
                textFormat: TextEdit.PlainText
                Accessible.name: "Cleanup instructions"
                Layout.fillWidth: true
                onTextChanged: if (activeFocus) dialog.editor.setRules(text)
            }
            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Button {
                    objectName: "restoreRules"
                    text: "Restore built-in instructions"
                    enabled: !rulesMatchBuiltIn
                    onClicked: dialog.editor.restore()
                }
                Label {
                    objectName: "rulesStatus"
                    text: rulesMatchBuiltIn ? "Matches the built-in instructions." : "Differs from the built-in instructions."
                    font: dialog.helperFont
                    color: dialog.helperColor
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }
            Label { text: "Names and terms" }
            Label { text: dialog.editor.fields.namesNote || ""; wrapMode: Text.WordWrap; font: dialog.helperFont; color: dialog.helperColor; Layout.fillWidth: true }
            TextArea {
                objectName: "namesEditor"
                text: dialog.editor.fields.names || ""
                readOnly: !!dialog.editor.fields.locked?.names
                wrapMode: TextEdit.Wrap
                textFormat: TextEdit.PlainText
                Accessible.name: "Names and terms"
                Layout.fillWidth: true
                onTextChanged: if (activeFocus) dialog.editor.setNames(text)
            }
            Label {
                objectName: "settingsVersion"
                text: "SaySo " + (dialog.editor.fields.version || "")
                font: dialog.helperFont
                color: dialog.helperColor
            }
            Label {
                objectName: "settingsStatus"
                textFormat: Text.PlainText
                text: dialog.editor.fields.message || ""
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }
        }
    }
}
