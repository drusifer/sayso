import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts

ApplicationWindow {
    id: window
    objectName: "saysoWindow"
    visible: false
    title: "SaySo"
    readonly property var view: presentation.state
    readonly property bool comparing: view.cleanup.comparison.enabled
    readonly property bool wide: width >= 900
    width: comparing ? 1180 : 420
    height: 840
    minimumWidth: 400
    minimumHeight: 500
    Material.theme: Material.System
    font: systemFont
    Material.background: Material.theme === Material.Light ? "#fafafa" : "#242424"
    Material.accent: desktopAccent
    onComparingChanged: width = comparing ? 1180 : 420
    onClosing: presentation.quit()

    readonly property font helperFont: Qt.font({family: window.font.family, pointSize: window.font.pointSize * 0.88, weight: window.font.weight, italic: window.font.italic})
    readonly property color helperColor: Material.secondaryTextColor

    header: ToolBar {
        objectName: "appHeader"
        Material.background: window.Material.background
        Material.foreground: window.Material.foreground
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 20
            anchors.rightMargin: 12
            Item { Layout.fillWidth: true }
            ToolButton {
                objectName: "settingsButton"
                text: "Settings"
                onClicked: { settingsEditor.open(); settings.open() }
            }
            ToolButton { text: "Quit"; onClicked: presentation.quit() }
        }
    }

    GridLayout {
        anchors.fill: parent
        columns: window.wide && window.comparing ? 2 : 1
        columnSpacing: 16
        rowSpacing: 12
        ScrollView {
            id: scroll
            objectName: "mainScroll"
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 0
            Layout.preferredHeight: 1
            Layout.preferredWidth: 420
            Layout.minimumWidth: window.wide && window.comparing ? 400 : 0
            Layout.maximumWidth: window.wide && window.comparing ? 420 : Infinity
            contentWidth: availableWidth
            leftPadding: 20
            rightPadding: 20
            topPadding: 8
            bottomPadding: 8
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
            ScrollBar.vertical.policy: ScrollBar.AsNeeded
            clip: true
            ColumnLayout {
                id: controls
                objectName: "controlsColumn"
                width: scroll.availableWidth
                spacing: 8
                RowLayout {
                    objectName: "microphoneHeader"
                    spacing: 12
                    Layout.alignment: Qt.AlignHCenter
                    ToolButton {
                        objectName: "microphoneIcon"
                        enabled: false
                        padding: 0
                        icon.name: window.view.microphone.icon_name
                        icon.width: 48
                        icon.height: 48
                        icon.color: window.Material.foreground
                        Accessible.ignored: true
                    }
                    Label {
                        objectName: "status"
                        text: window.view.microphone.title
                        font.pointSize: window.font.pointSize * 1.35
                    }
                }
                Label {
                    objectName: "problem"
                    text: window.view.error || ""
                    visible: text.length > 0
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
                Label {
                    objectName: "microphoneName"
                    font: window.helperFont
                    color: window.helperColor
                    text: window.view.microphone_name
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    Layout.fillWidth: true
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 3
                    Repeater {
                        model: 20
                        ProgressBar {
                            required property int index
                            objectName: "meterSegment" + index
                            from: 0; to: 1
                            value: index < presentation.meter.lit ? 1 : 0
                            Material.accent: presentation.meter.tone === "quiet" ? Material.Red
                                : presentation.meter.tone === "low" ? Material.Amber : Material.Green
                            Layout.fillWidth: true
                            Layout.minimumWidth: 1
                            Accessible.name: presentation.meter.label
                        }
                    }
                }
                Label {
                    objectName: "meterLabel"
                    font: window.helperFont
                    color: window.helperColor
                    text: presentation.meter.label
                    horizontalAlignment: Text.AlignHCenter
                    Layout.fillWidth: true
                }
                Label {
                    text: window.view.microphone.hint
                    font: window.helperFont
                    color: window.helperColor
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    Layout.fillWidth: true
                }
                Button {
                    objectName: "toggleButton"
                    highlighted: true
                    text: window.view.microphone.toggle_label
                    enabled: window.view.toggle_enabled
                    visible: window.view.microphone.toggle_visible
                    Layout.alignment: Qt.AlignHCenter
                    onClicked: presentation.toggleMic()
                }
                Pane {
                    objectName: "preferencesCard"
                    Layout.fillWidth: true
                    padding: 12
                    verticalPadding: 8
                    Material.elevation: 1
                    Material.roundedScale: Material.SmallScale
                    Material.background: Material.theme === Material.Light ? "white" : window.Material.background
                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 4
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 12
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Label { text: presentation.labels.hold; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                                Label {
                                    objectName: "holdDescription"
                                    text: presentation.labels.holdSubtitle
                                    font: window.helperFont
                                    color: window.helperColor
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }
                            Switch {
                                objectName: "holdSwitch"
                                Accessible.name: presentation.labels.hold
                                checked: window.view.hold
                                onToggled: presentation.setHold(checked)
                            }
                        }
                        ColumnLayout {
                            objectName: "cleanupRows"
                            visible: presentation.labels.cleanupOffered !== false
                            Layout.fillWidth: true
                            spacing: 4
                            ToolSeparator { orientation: Qt.Horizontal; horizontalPadding: 0; verticalPadding: 0; Layout.preferredHeight: 1; Layout.fillWidth: true }
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 2
                                    Label { text: "Cleanup"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                                    Label {
                                        text: presentation.labels.cleanupSubtitle
                                        font: window.helperFont
                                        color: window.helperColor
                                        wrapMode: Text.WordWrap
                                        Layout.fillWidth: true
                                    }
                                }
                                Switch {
                                    objectName: "cleanupSwitch"
                                    Accessible.name: "Cleanup"
                                    checked: window.view.cleanup.enabled
                                    onToggled: presentation.setCleanup(checked)
                                }
                            }
                            ToolSeparator { orientation: Qt.Horizontal; horizontalPadding: 0; verticalPadding: 0; Layout.preferredHeight: 1; Layout.fillWidth: true }
                            GridLayout {
                                objectName: "modelRow"
                                Layout.fillWidth: true
                                columns: width >= modelLabel.implicitWidth + modelChoice.Layout.minimumWidth + 12 ? 2 : 1
                                columnSpacing: 12
                                Label { id: modelLabel; text: "Cleanup model"; Layout.fillWidth: true }
                                ComboBox {
                                    id: modelChoice
                                    objectName: "modelChoice"
                                    model: window.view.cleanup.models
                                    currentIndex: model.indexOf(window.view.cleanup.model)
                                    onActivated: Qt.callLater(presentation.setModel, currentText)
                                    flat: true
                                    implicitContentWidthPolicy: ComboBox.WidestText
                                    Layout.preferredWidth: Math.max(implicitWidth, modelMetrics.advanceWidth + leftPadding + rightPadding + contentItem.leftPadding + contentItem.rightPadding)
                                    Layout.minimumWidth: Layout.preferredWidth
                                    Accessible.name: "Cleanup model"
                                    Layout.alignment: Qt.AlignRight
                                    TextMetrics { id: modelMetrics; font: modelChoice.font; text: modelChoice.displayText }
                                }
                            }
                            ToolSeparator { orientation: Qt.Horizontal; padding: 0; Layout.preferredHeight: 1; Layout.fillWidth: true }
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 2
                                    Label { text: "Compare models"; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                                    Label {
                                        objectName: "compareDescription"
                                        text: presentation.labels.compareSubtitle
                                        font: window.helperFont
                                        color: window.helperColor
                                        wrapMode: Text.WordWrap
                                        Layout.fillWidth: true
                                    }
                                }
                                Switch {
                                    objectName: "compareSwitch"
                                    Accessible.name: "Compare models"
                                    checked: window.comparing
                                    onToggled: presentation.setCompare(checked)
                                }
                            }
                        }
                    }
                }
                Label {
                    objectName: "cleanupStatus"
                    text: window.view.cleanup.view.message
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
                Button {
                    objectName: "copyCleaned"
                    text: window.view.cleanup.copy_label
                    visible: window.view.cleanup.copy_text.length > 0
                    onClicked: presentation.copyRecovery("cleaned", window.view.revision)
                }
                Button {
                    objectName: "copySaid"
                    text: "Copy what I said"
                    visible: window.view.cleanup.view.said.length > 0
                    onClicked: presentation.copyRecovery("said", window.view.revision)
                }
                Button {
                    objectName: "copyOld"
                    text: "Copy old text"
                    visible: window.view.cleanup.view.old_text.length > 0
                    onClicked: presentation.copyRecovery("old", window.view.revision)
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0
                    RowLayout {
                        id: outputHeader
                        objectName: "outputHeader"
                        Layout.fillWidth: true
                        Layout.preferredHeight: outputLabel.implicitHeight + 12
                        Layout.maximumHeight: Layout.preferredHeight
                        spacing: 8
                        Label { id: outputLabel; text: "Output text"; Layout.fillWidth: true }
                        ToolButton {
                            objectName: "copyOutput"
                            Layout.minimumHeight: 0
                            Layout.maximumHeight: outputHeader.Layout.preferredHeight
                            Layout.fillHeight: true
                            icon.name: "edit-copy-symbolic"
                            icon.width: 16
                            icon.height: 16
                            visible: window.view.transcript.length > 0
                            Accessible.name: "Copy the output text"
                            onClicked: presentation.copyRecovery("output", window.view.revision)
                        }
                    }
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 120
                        Layout.minimumHeight: 120
                        contentWidth: availableWidth
                        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                        TextArea {
                            id: output
                            objectName: "outputText"
                            property string previousText: ""
                            text: window.view.transcript
                            textFormat: TextEdit.PlainText
                            readOnly: true
                            selectByMouse: true
                            wrapMode: TextEdit.Wrap
                            topInset: 0
                            font.italic: window.view.command_heard
                            Accessible.name: "Output text"
                            onTextChanged: {
                                cursorPosition = window.view.streamed && previousText.length > 0
                                    && text.startsWith(previousText) ? text.length : 0
                                previousText = text
                            }
                        }
                    }
                }
                DiffView {
                    objectName: "mainDiff"
                    segments: window.view.cleanup.diff
                    canChoose: window.view.cleanup.can_choose
                    visible: segments.length > 0 && !window.comparing
                    Layout.fillWidth: true
                    Layout.preferredHeight: 180
                    onChosen: presentation.chooseResult("", window.view.revision)
                }

            }
        }
        ScrollView {
            id: answerScroll
            objectName: "answerScroll"
            visible: window.comparing
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumWidth: 0
            Layout.minimumHeight: 0
            Layout.preferredWidth: 740
            Layout.preferredHeight: 1
            contentWidth: availableWidth
            leftPadding: 4
            rightPadding: 20
            topPadding: 8
            bottomPadding: 8
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
            ScrollBar.vertical.policy: ScrollBar.AsNeeded
            clip: true
            ColumnLayout {
                id: answers
                width: answerScroll.availableWidth
                height: window.wide ? Math.max(implicitHeight, answerScroll.availableHeight) : implicitHeight
                spacing: 12
                Label {
                    objectName: "comparisonWaiting"
                    font: window.helperFont
                    color: window.helperColor
                    text: presentation.labels.waiting
                    visible: comparisons.count === 0
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
                GridLayout {
                    columns: window.wide ? 2 : 1
                    uniformCellWidths: true
                    uniformCellHeights: true
                    columnSpacing: 12
                    rowSpacing: 16
                    Layout.fillWidth: true
                    Layout.fillHeight: window.wide
                    Layout.minimumWidth: 0
                    Repeater {
                        id: comparisons
                        model: presentation.comparisonModel
                        ColumnLayout {
                            id: resultCard
                            required property string resultId
                            required property string summary
                            required property var segments
                            required property bool on
                            required property bool locked
                            required property bool picked
                            required property bool chosen
                            required property int revision
                            required property bool canChoose
                            objectName: "comparison-" + resultId
                            Layout.fillWidth: true
                            Layout.fillHeight: window.wide && (on || segments.length > 0)
                            Layout.minimumWidth: 0
                            Layout.preferredWidth: 1
                            Layout.alignment: Qt.AlignTop
                            spacing: 0
                            RowLayout {
                                id: modelHeader
                                objectName: "modelHeader-" + resultId
                                Layout.fillWidth: true
                                Layout.preferredHeight: modelTitle.implicitHeight + 12
                                Layout.maximumHeight: Layout.preferredHeight
                                spacing: 8
                                CheckBox {
                                    objectName: "modelToggle-" + resultId
                                    Layout.minimumHeight: 0
                                    Layout.maximumHeight: modelHeader.Layout.preferredHeight
                                    Layout.fillHeight: true
                                    checked: on
                                    Accessible.name: resultId
                                    enabled: !locked
                                    onToggled: presentation.setModelOn(resultId, checked)
                                }
                                Label {
                                    id: modelTitle
                                    objectName: "modelTitle-" + resultId
                                    text: resultId + (picked ? " ★" : "") + (chosen ? " ✓" : "")
                                        + (summary.length ? " · " + summary : "")
                                    textFormat: Text.PlainText
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                    Layout.minimumWidth: 0
                                    ToolTip.visible: titleHover.hovered
                                    ToolTip.text: text
                                    HoverHandler { id: titleHover }
                                }
                                ToolButton {
                                    Layout.minimumHeight: 0
                                    Layout.maximumHeight: modelHeader.Layout.preferredHeight
                                    Layout.fillHeight: true
                                    icon.name: "edit-copy-symbolic"
                                    icon.width: 16
                                    icon.height: 16
                                    visible: segments.length > 0
                                    Accessible.name: "Copy " + resultId + "'s text"
                                    onClicked: presentation.copyResult(resultId, revision)
                                }
                            }
                            DiffView {
                                objectName: "result-" + resultId
                                segments: resultCard.segments
                                canChoose: resultCard.canChoose
                                visible: on || segments.length > 0
                                placeholderText: resultCard.summary
                                accessibleTitle: resultId + "'s text"
                                Layout.fillWidth: true
                                Layout.preferredHeight: 190
                                Layout.minimumHeight: 190
                                Layout.fillHeight: window.wide
                                onChosen: presentation.chooseResult(resultId, revision)
                            }
                        }
                    }
                }
            }
        }
    }
    Settings {
        id: settings
        editor: settingsEditor
        font: window.font
        helperFont: window.helperFont
        helperColor: window.helperColor
    }
}
