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

    readonly property font helperFont: Qt.font({family: window.font.family, pointSize: Math.max(11, window.font.pointSize * 0.88), weight: window.font.weight, italic: window.font.italic})
    readonly property color helperColor: Material.secondaryTextColor
    readonly property color surfaceColor: Material.theme === Material.Light ? "white" : "#2d2d2d"
    readonly property color lineColor: Qt.alpha(Material.foreground, 0.18)

    // Recovery actions live beside the status that explains them.
    readonly property bool offerCleaned: view.cleanup.offer_cleaned
    readonly property bool offerSaid: view.cleanup.view.said.length > 0
    readonly property bool offerOld: view.cleanup.view.old_text.length > 0

    function modelStatusText(model) {
        if (model.status === "downloading") {
            const done = (model.downloaded_bytes / 1048576).toFixed(1)
            const total = (model.total_bytes / 1048576).toFixed(1)
            return "Downloading English (Local TinyASR) models… " + done + " / " + total + " MiB"
        }
        if (model.status === "error")
            return model.error || "Local speech models are missing or damaged. Download them again to use Local TinyASR."
        return "Local speech models (~34 MiB) are not downloaded yet. Download them to dictate offline in English."
    }

    // One surface per section; nothing inside draws another card around itself.
    component Card: Pane {
        padding: 12
        // A drawn edge, so sections stay distinct where shadows do not render.
        background: Rectangle {
            color: window.surfaceColor
            border.color: window.lineColor
            radius: 10
        }
    }
    component Heading: Label {
        font.pointSize: window.font.pointSize * 1.1
        Accessible.role: Accessible.Heading
    }

    header: ToolBar {
        objectName: "appHeader"
        implicitHeight: headerActions.implicitHeight
        padding: 0
        Material.background: window.surfaceColor
        Material.foreground: window.Material.foreground
        RowLayout {
            id: headerActions
            anchors.fill: parent
            anchors.leftMargin: 20
            anchors.rightMargin: 12
            Heading { text: "SaySo"; Layout.fillWidth: true }
            ToolButton {
                objectName: "settingsButton"
                text: "Settings"
                onClicked: { settingsEditor.open(); settings.open() }
            }
            ToolButton { text: "Quit"; onClicked: presentation.quit() }
        }
    }

    footer: ToolBar {
        objectName: "appFooter"
        padding: 0
        contentHeight: footerColumn.implicitHeight + 12
        Material.background: window.surfaceColor
        Material.foreground: window.Material.foreground
        ColumnLayout {
            id: footerColumn
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: 20
            anchors.rightMargin: 16
            spacing: 2
            RowLayout {
                Layout.fillWidth: true
                spacing: 10
                Label {
                    id: statusIcon
                    objectName: "statusIcon"
                    readonly property string tone: window.view.footer.tone
                    text: tone === "attention" ? "⚠" : tone === "active" ? "●" : tone === "info" ? "i" : "✓"
                    color: tone === "attention" ? Material.color(Material.Amber, Material.Shade800)
                        : tone === "active" || tone === "info" ? window.Material.accent
                        : Material.color(Material.Green, Material.Shade700)
                    Layout.alignment: Qt.AlignTop
                    Accessible.ignored: true
                }
                ScrollView {
                    id: statusScroll
                    Layout.fillWidth: true
                    // A very long message scrolls; it is never cut short.
                    Layout.preferredHeight: Math.min(statusMessage.implicitHeight, window.height * 0.2)
                    contentWidth: availableWidth
                    ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                    clip: true
                    Label {
                        id: statusMessage
                        objectName: "cleanupStatus"
                        width: statusScroll.availableWidth
                        text: window.view.footer.message
                        textFormat: Text.PlainText
                        wrapMode: Text.WordWrap
                        Accessible.role: Accessible.StatusBar
                        Accessible.name: text
                        onTextChanged: if (window.visible && typeof Accessible.announce === "function") Accessible.announce(text)
                    }
                }
                Label {
                    id: speechEngineStatus
                    objectName: "speechEngineStatus"
                    text: window.view.local_model.engine_label
                    textFormat: Text.PlainText
                    font: window.helperFont
                    color: window.helperColor
                    wrapMode: Text.WordWrap
                    Layout.alignment: Qt.AlignTop
                    Accessible.name: "Speech engine: " + text
                }
            }
            Flow {
                objectName: "recoveryActions"
                visible: window.offerCleaned || window.offerSaid || window.offerOld
                Layout.fillWidth: true
                Layout.leftMargin: statusIcon.width + 10  // under the message text
                spacing: 8
                Button {
                    objectName: "copyCleaned"
                    text: window.view.cleanup.copy_label
                    visible: window.offerCleaned
                    onClicked: presentation.copyRecovery("cleaned", window.view.revision)
                }
                Button {
                    objectName: "copySaid"
                    text: "Copy what I said"
                    visible: window.offerSaid
                    onClicked: presentation.copyRecovery("said", window.view.revision)
                }
                Button {
                    objectName: "copyOld"
                    text: "Copy old text"
                    visible: window.offerOld
                    onClicked: presentation.copyRecovery("old", window.view.revision)
                }
            }
        }
    }

    // Narrow comparison is one page: the panes below take their full height and
    // only this scrolls. Otherwise it fills the window and the panes scroll.
    ScrollView {
        id: page
        objectName: "pageScroll"
        readonly property bool single: !window.wide && window.comparing
        anchors.fill: parent
        anchors.leftMargin: 14
        anchors.rightMargin: 14
        anchors.topMargin: 10
        anchors.bottomMargin: 10
        contentWidth: availableWidth
        contentHeight: panes.height
        rightPadding: single ? 12 : 0  // room for the scrollbar
        clip: true
        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
        ScrollBar.vertical.policy: contentHeight > availableHeight + 1
            ? ScrollBar.AlwaysOn : ScrollBar.AsNeeded
        onSingleChanged: contentItem.contentY = 0
    GridLayout {  // not indented: it is the page's only content
        id: panes
        width: page.availableWidth
        height: page.single ? implicitHeight : page.availableHeight
        columns: window.wide && window.comparing ? 2 : 1
        columnSpacing: 12
        rowSpacing: 12
        ScrollView {
            id: scroll
            objectName: "mainScroll"
            Layout.fillWidth: true
            Layout.fillHeight: !page.single
            Layout.minimumHeight: 0
            Layout.preferredHeight: page.single
                ? controls.implicitHeight + topPadding + bottomPadding : 1
            Layout.preferredWidth: 388
            Layout.minimumWidth: window.wide && window.comparing ? 368 : 0
            Layout.maximumWidth: window.wide && window.comparing ? 404 : Infinity
            contentWidth: availableWidth
            padding: 2
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
            ScrollBar.vertical.policy: ScrollBar.AsNeeded
            clip: true
            ColumnLayout {
                id: controls
                objectName: "controlsColumn"
                width: scroll.availableWidth
                height: Math.max(implicitHeight, scroll.availableHeight)
                spacing: 10
                Card {
                    objectName: "dictationCard"
                    Layout.fillWidth: true
                    verticalPadding: 6
                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 3
                        RowLayout {
                            objectName: "microphoneHeader"
                            Layout.fillWidth: true
                            spacing: 10
                            ToolButton {
                                objectName: "microphoneIcon"
                                enabled: false
                                padding: 0
                                Layout.preferredHeight: 36
                                icon.source: Qt.resolvedUrl("../../data/" + window.view.microphone.icon_name + ".svg")
                                icon.width: 32
                                icon.height: 32
                                icon.color: window.view.microphone.listening ? Material.color(Material.Red) : window.Material.foreground
                                Accessible.ignored: true
                            }
                            Heading { text: "Dictation"; Layout.fillWidth: true }
                            Label {
                                objectName: "status"
                                text: window.view.microphone.title
                            }
                        }
                        Label {
                            objectName: "microphoneName"
                            font: window.helperFont
                            color: window.helperColor
                            text: window.view.microphone_name
                            textFormat: Text.PlainText
                            wrapMode: Text.WordWrap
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
                            Layout.fillWidth: true
                        }
                        Label {
                            text: window.view.microphone.hint
                            font: window.helperFont
                            color: window.helperColor
                            wrapMode: Text.WordWrap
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
                        ColumnLayout {
                            id: localModelRow
                            objectName: "localModelRow"
                            visible: window.view.local_model.engine === "local"
                                && window.view.local_model.status !== "ready"
                            Layout.fillWidth: true
                            spacing: 3
                            Label {
                                objectName: "localModelStatus"
                                text: window.modelStatusText(window.view.local_model)
                                textFormat: Text.PlainText
                                font: window.helperFont
                                color: window.helperColor
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }
                            ProgressBar {
                                objectName: "localModelProgress"
                                visible: window.view.local_model.status === "downloading"
                                from: 0
                                to: Math.max(1, window.view.local_model.total_bytes)
                                value: window.view.local_model.downloaded_bytes
                                Layout.fillWidth: true
                            }
                            RowLayout {
                                Layout.alignment: Qt.AlignHCenter
                                spacing: 8
                                Button {
                                    objectName: "downloadModelsButton"
                                    text: window.view.local_model.download_label
                                    visible: window.view.local_model.status === "uncached"
                                        || window.view.local_model.status === "error"
                                    onClicked: presentation.downloadModels()
                                }
                                Button {
                                    objectName: "cancelDownloadButton"
                                    text: "Cancel download"
                                    visible: window.view.local_model.status === "downloading"
                                    onClicked: presentation.cancelDownload()
                                }
                            }
                        }
                    }
                }
                Card {
                    objectName: "preferencesCard"
                    Layout.fillWidth: true
                    verticalPadding: 6
                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 3
                        Heading { text: "Options" }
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
                            Layout.fillWidth: true
                            spacing: 3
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
                Card {
                    objectName: "outputCard"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    verticalPadding: 4
                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 0
                        RowLayout {
                            id: outputHeader
                            objectName: "outputHeader"
                            Layout.fillWidth: true
                            Layout.preferredHeight: outputLabel.implicitHeight + 12
                            Layout.maximumHeight: Layout.preferredHeight
                            spacing: 8
                            Heading { id: outputLabel; text: "Output text"; Layout.fillWidth: true }
                            ToolButton {
                                objectName: "copyOutput"
                                Layout.minimumHeight: 0
                                Layout.maximumHeight: outputHeader.Layout.preferredHeight
                                Layout.fillHeight: true
                                text: "Copy"
                                enabled: window.view.transcript.length > 0
                                Accessible.name: "Copy the output text"
                                onClicked: presentation.copyRecovery("output", window.view.revision)
                            }
                        }
                        Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: window.lineColor }
                        ScrollView {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            Layout.preferredHeight: 90
                            Layout.minimumHeight: 90
                            contentWidth: availableWidth
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                            clip: true
                            TextArea {
                                id: output
                                objectName: "outputText"
                                property string previousText: ""
                                text: window.view.transcript
                                textFormat: TextEdit.PlainText
                                readOnly: true
                                selectByMouse: true
                                wrapMode: TextEdit.Wrap
                                background: null
                                leftPadding: 0
                                rightPadding: 0
                                topPadding: 8
                                bottomPadding: 8
                                font.italic: window.view.command_heard
                                Accessible.name: "Output text"
                                onTextChanged: {
                                    cursorPosition = window.view.streamed && previousText.length > 0
                                        && text.startsWith(previousText) ? text.length : 0
                                    previousText = text
                                }
                            }
                        }
                        Label {
                            id: outputDraft
                            objectName: "outputDraft"
                            visible: window.view.draft.length > 0
                            text: window.view.draft
                            textFormat: Text.PlainText
                            wrapMode: Text.WordWrap
                            font.italic: true
                            color: window.helperColor
                            Layout.fillWidth: true
                            Layout.topMargin: 4
                            Layout.bottomMargin: 4
                            Accessible.name: "Pending draft text"
                        }
                        DiffView {
                            objectName: "mainDiff"
                            segments: window.view.cleanup.diff
                            passage: window.view.passage
                            canChoose: window.view.cleanup.can_choose
                            visible: segments.length > 0 && !window.comparing
                            Layout.fillWidth: true
                            Layout.preferredHeight: 180
                            onChosen: presentation.chooseResult("", window.view.revision)
                        }
                    }
                }
            }
        }
        ScrollView {
            id: answerScroll
            objectName: "answerScroll"
            visible: window.comparing
            Layout.fillWidth: true
            Layout.fillHeight: !page.single
            Layout.minimumWidth: 0
            Layout.minimumHeight: 0
            Layout.preferredWidth: 740
            Layout.preferredHeight: page.single
                ? comparisonCard.implicitHeight + topPadding + bottomPadding : 1
            contentWidth: availableWidth
            padding: 2
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
            ScrollBar.vertical.policy: ScrollBar.AsNeeded
            clip: true
            Card {
                id: comparisonCard
                objectName: "comparisonCard"
                width: answerScroll.availableWidth
                height: window.wide ? Math.max(implicitHeight, answerScroll.availableHeight) : implicitHeight
                verticalPadding: 6
                ColumnLayout {
                    id: answers
                    anchors.fill: parent
                    spacing: 8
                    Heading { text: "Comparison" }
                    Label {
                        objectName: "comparisonWaiting"
                        font: window.helperFont
                        color: window.helperColor
                        text: presentation.labels.waiting
                        visible: comparisons.count === 0
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    ColumnLayout {
                        id: timingTrack
                        objectName: "timingTrack"
                        function basisLabel(basis) {
                            return basis === "race-start elapsed" ? "Since comparison started" : "Response time";
                        }
                        readonly property string commonBasis: {
                            const rows = window.view.cleanup.comparison.results;
                            return rows.length && rows.every(row => row.timing_basis === rows[0].timing_basis)
                                ? rows[0].timing_basis : "";
                        }
                        Layout.fillWidth: true
                        spacing: 4
                        visible: comparisons.count > 0
                        // Fixed column widths, measured at the current font, keep every row aligned.
                        FontMetrics { id: trackMetrics; font: window.font }
                        function widest(texts) {
                            trackMetrics.font; // re-measure when the font changes
                            return Math.ceil(Math.max(...texts.map(text => trackMetrics.advanceWidth(text))));
                        }
                        readonly property real starWidth: Math.ceil(trackMetrics.height)
                        readonly property real nameWidth: Math.max(widest(["Model"]), widest(
                            ["", ...window.view.cleanup.comparison.results.map(row => row.name)]) + 6 + starWidth)
                        readonly property real valueWidth: widest(["999.99 s", "Unavailable", "Waiting"]) + 2
                        readonly property real tagWidth: widest(["Time", "Jev"]) + 2
                        // Too narrow for three columns: stack Time and Jev under the model.
                        readonly property bool compact: width < 20 + nameWidth + 2 * (valueWidth + 68) + 48
                        GridLayout {
                            objectName: "timingHeader"
                            Layout.fillWidth: true
                            Layout.leftMargin: 10
                            Layout.rightMargin: 10
                            columns: timingTrack.compact ? 1 : 3
                            columnSpacing: 24
                            rowSpacing: 0
                            readonly property string help: "Time: shorter is faster. Jev: higher is better. Jev probability for this comparison. "
                                + (timingTrack.commonBasis ? timingTrack.basisLabel(timingTrack.commonBasis) : "Timing basis is labeled per model.")
                            Accessible.role: Accessible.StaticText
                            Accessible.name: help
                            ToolTip.text: help
                            ToolTip.visible: legendHover.hovered
                            HoverHandler { id: legendHover }
                            Label {
                                visible: !timingTrack.compact
                                text: "Model"
                                font: window.helperFont
                                color: window.helperColor
                                Layout.preferredWidth: timingTrack.nameWidth
                                Layout.minimumWidth: timingTrack.nameWidth
                                Layout.maximumWidth: timingTrack.nameWidth
                            }
                            Repeater {
                                model: ["Time: shorter is faster", "Jev: higher is better"]
                                Label {
                                    required property string modelData
                                    text: modelData
                                    font: window.helperFont
                                    color: window.helperColor
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                    Layout.preferredWidth: 1
                                    Layout.minimumWidth: 0
                                }
                            }
                        }
                        Repeater {
                            model: presentation.comparisonModel
                            Rectangle {
                                id: summaryRow
                                required property string resultId
                                required property var seconds
                                required property string responseState
                                required property string timingBasis
                                required property real timeScale
                                required property var score
                                required property string scoreTone
                                required property bool picked
                                readonly property string detail: resultId + " · " + responseState
                                    + " · " + (seconds != null ? seconds.toFixed(2) + " s" : "not timed")
                                    + " · " + (score == null ? "Jev: not judged" : "Jev " + Math.round(score * 100) + "%")
                                    + " · " + timingTrack.basisLabel(timingBasis)
                                objectName: "summaryRow-" + resultId
                                Layout.fillWidth: true
                                implicitHeight: cells.implicitHeight + 10
                                color: "transparent"
                                radius: 6
                                border.color: window.lineColor
                                ToolTip.text: detail
                                ToolTip.visible: metricHover.hovered
                                HoverHandler { id: metricHover }
                                GridLayout {
                                    id: cells
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.verticalCenter: parent.verticalCenter
                                    anchors.margins: 10
                                    columns: timingTrack.compact ? 1 : 3
                                    columnSpacing: 24
                                    rowSpacing: 2
                                    RowLayout {
                                        spacing: 6
                                        Layout.alignment: Qt.AlignTop
                                        Layout.preferredWidth: timingTrack.nameWidth
                                        Layout.minimumWidth: timingTrack.nameWidth
                                        Layout.maximumWidth: timingTrack.nameWidth
                                        Label {
                                            objectName: "timingLabel-" + summaryRow.resultId
                                            text: summaryRow.resultId
                                            textFormat: Text.PlainText
                                            Accessible.name: summaryRow.detail
                                        }
                                        Label {
                                            objectName: "pick-" + summaryRow.resultId
                                            text: "★"
                                            opacity: summaryRow.picked ? 1 : 0
                                            color: Material.color(Material.Amber, Material.Shade700)
                                            Accessible.name: summaryRow.picked ? summaryRow.resultId + " algorithm pick" : ""
                                            Layout.preferredWidth: timingTrack.starWidth
                                        }
                                        Item { Layout.fillWidth: true }
                                    }
                                    ColumnLayout {
                                        spacing: 0
                                        Layout.alignment: Qt.AlignTop
                                        Layout.fillWidth: true
                                        Layout.preferredWidth: 1
                                        Layout.minimumWidth: 0
                                        RowLayout {
                                            spacing: 8
                                            Layout.fillWidth: true
                                            Label {
                                                visible: timingTrack.compact
                                                text: "Time"
                                                color: window.helperColor
                                                Layout.preferredWidth: timingTrack.tagWidth
                                            }
                                            Label {
                                                objectName: "timeValue-" + summaryRow.resultId
                                                text: summaryRow.responseState !== "success"
                                                    ? summaryRow.responseState.charAt(0).toUpperCase() + summaryRow.responseState.slice(1)
                                                    : summaryRow.seconds != null ? summaryRow.seconds.toFixed(2) + " s" : "—"
                                                horizontalAlignment: Text.AlignRight
                                                Accessible.ignored: true
                                                Layout.preferredWidth: timingTrack.valueWidth
                                                Layout.minimumWidth: timingTrack.valueWidth
                                            }
                                            Item {
                                                objectName: "timingLane-" + summaryRow.resultId
                                                Layout.fillWidth: true
                                                Layout.preferredWidth: 220
                                                Layout.minimumWidth: 0
                                                Layout.maximumWidth: 220
                                                implicitHeight: 10
                                                Accessible.name: summaryRow.resultId + " " + summaryRow.responseState + " " + summaryRow.timingBasis
                                                Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width; height: 2; color: window.helperColor; opacity: 0.3 }
                                                Rectangle {
                                                    visible: summaryRow.responseState === "success" && summaryRow.seconds != null
                                                    anchors.verticalCenter: parent.verticalCenter
                                                    width: Math.max(2, parent.width * Math.min(1, summaryRow.seconds / summaryRow.timeScale))
                                                    height: 3
                                                    color: window.Material.accent
                                                }
                                                Rectangle {
                                                    visible: summaryRow.responseState === "success" && summaryRow.seconds != null
                                                    x: Math.max(0, (parent.width - width) * Math.min(1, summaryRow.seconds / summaryRow.timeScale))
                                                    width: 3; height: 10; color: window.Material.foreground
                                                }
                                            }
                                            Item { Layout.fillWidth: true }
                                        }
                                        Label {
                                            objectName: "timingBasis-" + summaryRow.resultId
                                            visible: !timingTrack.commonBasis
                                            text: timingTrack.basisLabel(summaryRow.timingBasis)
                                            font: window.helperFont
                                            color: window.helperColor
                                            wrapMode: Text.WordWrap
                                            Accessible.ignored: true
                                            Layout.fillWidth: true
                                        }
                                    }
                                    RowLayout {
                                        spacing: 8
                                        Layout.alignment: Qt.AlignTop
                                        Layout.fillWidth: true
                                        Layout.preferredWidth: 1
                                        Layout.minimumWidth: 0
                                        Label {
                                            visible: timingTrack.compact
                                            text: "Jev"
                                            color: window.helperColor
                                            Layout.preferredWidth: timingTrack.tagWidth
                                        }
                                        Label {
                                            objectName: "jevValue-" + summaryRow.resultId
                                            text: summaryRow.responseState === "success" && summaryRow.score != null
                                                ? Math.round(summaryRow.score * 100) + "%" : "—"
                                            horizontalAlignment: Text.AlignRight
                                            Accessible.ignored: true
                                            Layout.preferredWidth: timingTrack.valueWidth
                                            Layout.minimumWidth: timingTrack.valueWidth
                                        }
                                        ProgressBar {
                                            objectName: "jevScore-" + summaryRow.resultId
                                            Layout.fillWidth: true
                                            Layout.preferredWidth: 220
                                            Layout.minimumWidth: 0
                                            Layout.maximumWidth: 220
                                            from: 0; to: 1
                                            value: summaryRow.score == null ? 0 : summaryRow.score
                                            opacity: summaryRow.score == null ? 0 : 1
                                            Material.accent: summaryRow.scoreTone === "red" ? Material.Red : summaryRow.scoreTone === "amber" ? Material.Amber : Material.Green
                                            Accessible.name: summaryRow.resultId + " Jev probability for this comparison: " + (summaryRow.score == null ? "not judged" : Math.round(summaryRow.score * 100) + "%")
                                        }
                                        Item { Layout.fillWidth: true }
                                    }
                                }
                            }
                        }
                    }
                    GridLayout {
                        objectName: "answerGrid"
                        // Two columns only while each stays readable at this text size.
                        columns: width >= window.font.pointSize * 36 + columnSpacing ? 2 : 1
                        uniformCellWidths: true
                        uniformCellHeights: true
                        columnSpacing: 10
                        rowSpacing: 10
                        Layout.fillWidth: true
                        Layout.fillHeight: window.wide
                        Layout.minimumWidth: 0
                        Repeater {
                            id: comparisons
                            model: presentation.comparisonModel
                            Frame {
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
                                required property var score
                                required property string scoreTone
                                required property string responseState
                                required property string responseDetail
                                objectName: "comparison-" + resultId
                                Layout.fillWidth: true
                                Layout.fillHeight: window.wide && (on || segments.length > 0)
                                Layout.minimumWidth: 0
                                Layout.preferredWidth: 1
                                Layout.alignment: Qt.AlignTop
                                padding: 1
                                background: Rectangle {
                                    color: "transparent"
                                    radius: 6
                                    border.color: resultCard.chosen ? window.Material.accent : window.lineColor
                                }
                                ColumnLayout {
                                    anchors.fill: parent
                                    spacing: 0
                                    RowLayout {
                                        id: modelHeader
                                        objectName: "modelHeader-" + resultCard.resultId
                                        Layout.fillWidth: true
                                        Layout.leftMargin: 4
                                        Layout.rightMargin: 4
                                        Layout.preferredHeight: modelTitle.implicitHeight + 12
                                        Layout.maximumHeight: Layout.preferredHeight
                                        spacing: Math.min(8, Math.max(0, (width - modelCheck.implicitWidth
                                            - (copyModel.visible ? copyModel.implicitWidth : 0)
                                            - (chosenMark.visible ? chosenMark.implicitWidth : 0)
                                            - modelNameMetrics.advanceWidth) / (1 + (copyModel.visible ? 1 : 0) + (chosenMark.visible ? 1 : 0))))
                                        TextMetrics { id: modelNameMetrics; font: modelTitle.font; text: resultCard.resultId }
                                        CheckBox {
                                            id: modelCheck
                                            objectName: "modelToggle-" + resultCard.resultId
                                            Layout.minimumHeight: 0
                                            Layout.maximumHeight: modelHeader.Layout.preferredHeight
                                            Layout.fillHeight: true
                                            checked: resultCard.on
                                            Accessible.name: resultCard.resultId
                                            enabled: !resultCard.locked
                                            onToggled: presentation.setModelOn(resultCard.resultId, checked)
                                        }
                                        Label {
                                            id: modelTitle
                                            objectName: "modelTitle-" + resultCard.resultId
                                            text: resultCard.resultId
                                                + (resultCard.responseDetail ? " · " + resultCard.responseDetail : resultCard.responseState === "success" ? "" : " · " + resultCard.responseState)
                                            textFormat: Text.PlainText
                                            elide: Text.ElideRight
                                            Layout.fillWidth: true
                                            Layout.minimumWidth: 0
                                            ToolTip.visible: titleHover.hovered
                                            ToolTip.text: text
                                            HoverHandler { id: titleHover }
                                        }
                                        Label {
                                            id: chosenMark
                                            visible: resultCard.chosen
                                            text: resultCard.chosen ? "✓" : ""
                                            color: Material.color(Material.Green, Material.Shade700)
                                            Accessible.name: resultCard.chosen ? resultCard.resultId + " your choice" : ""
                                        }
                                        ToolButton {
                                            id: copyModel
                                            objectName: "copyModel-" + resultCard.resultId
                                            Layout.minimumHeight: 0
                                            Layout.maximumHeight: modelHeader.Layout.preferredHeight
                                            Layout.fillHeight: true
                                            icon.source: Qt.resolvedUrl("../../data/edit-copy-symbolic.svg")
                                            icon.width: 16
                                            icon.height: 16
                                            visible: resultCard.segments.length > 0
                                            Accessible.name: "Copy " + resultCard.resultId + "'s text"
                                            onClicked: presentation.copyResult(resultCard.resultId, resultCard.revision)
                                        }
                                    }
                                    Rectangle {
                                        visible: resultBody.visible
                                        Layout.fillWidth: true
                                        implicitHeight: 1
                                        color: window.lineColor
                                    }
                                    DiffView {
                                        id: resultBody
                                        objectName: "result-" + resultCard.resultId
                                        segments: resultCard.segments
                                        passage: window.view.passage
                                        canChoose: resultCard.canChoose
                                        visible: resultCard.on || resultCard.segments.length > 0
                                        placeholderText: resultCard.responseDetail || (resultCard.responseState === "waiting" ? "Waiting for dictation" : resultCard.responseState)
                                        accessibleTitle: resultCard.resultId + "'s text"
                                        Layout.fillWidth: true
                                        Layout.preferredHeight: 150
                                        Layout.minimumHeight: 120
                                        Layout.fillHeight: window.wide
                                        onChosen: presentation.chooseResult(resultCard.resultId, resultCard.revision)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }  // panes
    }  // page
    Settings {
        id: settings
        editor: settingsEditor
        presenter: presentation
        font: window.font
        helperFont: window.helperFont
        helperColor: window.helperColor
    }
}
