# SaySo: neutral Python presentation with a thin Qt adapter

**Implemented; production Material architecture/DRY/KISS gate passed, 2026-12-12.**
One QGui/QML entry uses the neutral presenter and real runtime/settings/comparison. Old Widgets,
QSS/custom painting and fake preview/code/tests/targets are removed. Main/Settings/DiffView.qml
and required adapters are the sole UI. Comparison model preserves selection; settings wrapper
uses one SettingsDraft; literal document formatter has real consumers. No speculative framework
or parallel product. Actual app launch loaded without QML errors; dictation/native acceptance
is not exhaustively established. The owner accepted the running UX on 2026-12-14 after
native font/accent, layout and spacing corrections. Tank's 2026-12-12 wheel proof
(78 Python/3 QML files, 135600 bytes/89 entries) predates those UX changes; it is
historical packaging evidence, not a byte-match proof for the current source.

**Second host, 2026-12-14:** `sayso tui` (Textual) consumes the same `AppPresentation`/`PresentationState`
unchanged ([ADR-0024](../DECISIONS.md)); it adds no state, rules or capture path.

## Three parts

Use **MVVM-style presentation**: View → thin host binding → plain Python presentation → core.
The three responsibilities remain View, Presentation and Core; the QObject is only Qt wiring
inside the presentation boundary, not another source of rules or state.
Qt's **Model/View** additionally provides list models and delegates for collections;
it is not a new name for the entire application architecture.

| Part | Owns |
|---|---|
| QML Material Dense | Stock controls, layout, focus, selection, scrolling, dialog visibility |
| Python presentation | Plain immutable published state and explicit action methods; Qt adapter translates properties/signals/slots and model roles |
| Existing Python core | Dictation/jobs, settings validation, privacy, result decisions, persistence/services |

The Linux host reads GNOME font and accent preferences through Gio/Pango. Qt uses the
desktop font family/size/style with regular weight and the native accent; QML follows
`Material.System`. Compact spacing, stable answer placeholders and independent comparison
scrolling are the accepted production layout, not a second renderer or custom control set.

One plain `AppPresentation` in `sayso/presentation.py` and one `QtAppPresentation(QObject)` in
`sayso/ui/presentation.py`. The implemented Qt API is one read-only `state` QVariantMap copied
from the frozen plain snapshot plus a `meter` QVariantMap, with stateChanged/meterChanged and explicit slots.
This keeps the binding small; no scalar-property boilerplate until a real screen needs it.
`SettingsEditor(QObject)` wraps the active draft and `ComparisonModel(QAbstractListModel)`
maintains stable comparison delegates; both now have actual QML consumers.
No per-button/cell view-models, generic framework, event bus or service locator.

## Reuse and state ownership

Retain `DictationController`, `state_view`, `notice`, `cleanup_view`, `SettingsDraft`, Comparison,
Transcript and native/service ports. Widget-independent bindings were moved once from `ui/app.py`
into plain AppPresentation. Domain/session state stays in those existing objects. A small frozen
`PresentationState` dataclass contains the current published projection, not another session/job
store. Replace it when values change; host adapters consume that same state. No duplicate
transcript-history, result-policy, settings-validation or per-host presentation caches.

Plain state contains status/title/hint, toggle
label/eligibility/visibility, hold/cleanup choice, processing, mic name/level, transcript text/mode/
revision, cleanup status and recovery availability. Plain action methods forward intent to existing
core: toggle mic, set hold/cleanup/model/compare, choose/copy result, copy recovery and close.
QtAppPresentation exposes that state through read-only `Property(..., notify=...)` and forwards
Slots to the same methods. Plain presentation imports no Qt/QML, widget, clipboard or OS host APIs.

Simple model choices use a string-list property. Dynamic comparison uses stable model-name IDs,
not row indexes, with roles `resultId`, `revision`, `title`, `summary`, `enabled`, `locked`,
`picked`, `chosen`, `hasResult`, `canChoose`. Existing core Result/segments remain authoritative.
Qt model emits changed roles/insert/remove rows from the same immutable plain rows; do not reset
unchanged rows every poll. No copied QML ListModel or separate domain model per frontend.

## One flow and a small API

Start click → Qt slot → plain action → existing controller → Dictation/IBus/stream → queued results
→ plain tick/current-state projection → Qt NOTIFY/model roles → QML bindings.

```python
class AppPresentation:               # plain: no Qt imports
    def toggle_mic(self):
        if not self._closed:
            self.controller.toggle()
        return self.refresh()        # frozen PresentationState

class QtAppPresentation(QObject):    # binding only; abbreviated actual API
    stateChanged = Signal()
    @Property("QVariantMap", notify=stateChanged)
    def state(self):
        return asdict(self.plain.state)  # values only, no runtime/session objects
    @Slot()
    def toggleMic(self):
        self._publish(self.plain.toggle_mic())  # notify only actual changes
```

```qml
required property QtAppPresentation app
Button {
    text: app.state.microphone.toggle_label
    enabled: app.state.toggle_enabled
    visible: app.state.microphone.toggle_visible
    onClicked: app.toggleMic()
}
```

Composition constructs runtime → plain presenter → Qt adapter, registers the QML-visible type
and injects the adapter before QML loads. It keeps strong ownership for the engine lifetime.
Future TUI/Tauri hosts can call the same plain API; no new transport/schema/frontend is built.
This makes presentation reusable, not the current Qt-backed audio/IPC services automatically
headless or toolkit-free. Runtime service replacement is a separate concern, not part of this seam.

Retain one 250 ms core tick and separate 80 ms meter update initially, scheduled by the Qt host;
plain presentation owns the shared projection/action flow, not a new scheduler. QObject/list-model changes,
clipboard, native entry and audio lifecycle calls stay on Qt's main thread. Workers retain their
existing queues/generation guards; any new wakeup uses a queued main-thread connection. The core
imports no GUI. Quit stops host timers, plain close rejects late actions/releases runtime once,
and host closes the window. Move existing ui/app orchestration once; do not retain a second controller.

## Text, privacy and Settings

Use stock selectable TextArea/TextEdit; transcript/errors are plain text. Reuse existing diff
segments. If formatted changes need it, one small UI document adapter applies literal
`QTextCursor.insertText` formatting through QQuickTextDocument for main and comparison views;
never parse model output as HTML or custom-paint text. Unchanged revisions preserve selection/
scroll; streaming follows the end when appropriate, replacement opens at first line/change.
Dragging selects; explicit choice/Return sends an ID and revision, never rewrites the external field.

Plain `copy_result(id,revision)` / `choose_result(id,revision)` resolve the current core-owned payload;
QML never supplies answer text. Fixed recovery kinds are output/cleaned/old/said. Recheck current
passage, revision and eligibility before acting. If missing, expose one small toolkit-free core
query reusing its existing private/closed/current-session guards; do not copy those predicates
into QML. New/private passage or Quit clears published text/models/documents and invalidates stale
commands. Existing core generation/late-result rejection remains the only job authority.
Copy returns a tiny explicit `CopyIntent(text,revision)` or None; the host executes clipboard
work immediately on its owning thread, never from QML-supplied text. The existing automatic
correction callback emits that same intent to one injected host callback. No generic effect/event
bus, retained effect queue or async replay. Other future hosts implement their own clipboard binding.

Qt SettingsEditor wraps **one existing plain SettingsDraft**; typed field setters edit that draft, with
no second QML form dictionary. Save delegates whole-edit validation/preflight and changed-only
writing. Cancel/Escape destroys the draft; Restore changes it until Save. Preserve unreadable
locks, hidden/revealable key and safe errors. Opening writes nothing/calls no provider; filesystem
failure is still not a multi-file atomic transaction.

## UX and direct production migration

Use built-in Material with `Variant=Dense`: stock buttons/switches/fields/dialogs/layouts,
no custom control backgrounds/arrows/scrollbars. QML owns grouping/responsive sizing/tab order;
Python helpers supply status/recovery wording. Show off, connecting, on, processing, empty results,
missing config and recoverable error states explicitly; Mic on still requires connected. Keep
recovery actions available, focus visible, controls named and meanings independent of color.
QML-load failure exits cleanly before mic startup.

Move the existing Main.qml into production and bind it to the approved neutral presenter/Qt
adapter and real runtime. Complete real SettingsDraft-backed editing and comparison/recovery
actions; no fake controls, sample-data frontend or spike executable. Move, do not copy, the useful
QML. Remove the fake preview/target and superseded QWidget views/bindings/tests in this migration,
preserving meaningful core/presentation coverage and replacing actual UI interaction coverage.
One app entry and one production renderer; no preview-approval gate or further planning ceremony.
Test fixtures still inject safe fake resources, which are test data, not another runnable product.

Keep most tests in existing core/settings/protocol suites. Test plain snapshots/actions/copy
intent refusal with injected resources, including import with Qt/GUI modules blocked. Add focused property-NOTIFY/slot/model
tests and a few real QML interactions: click/keyboard, literal text/selection, stale/private
copy/choice, staged Save. A genuinely running application at target DPI/theme/keyboard conditions
must pass UX review; green offscreen checks alone are insufficient.

Files now: `presentation.py` (plain), `ui/presentation.py` (thin Qt adapter). Files when needed: `ui/settings_editor.py`, `ui/comparison_model.py`,
`ui/qml/Main.qml` and small screens. Keep `runtime.py` and existing core/services. Tank owns QML/
config/resource wheel inclusion, Material selection before engine creation and available QML
load/lint project targets. Existing Qt packages suffice in principle; verify imports/resources.
Routine build approval is delegated to Tank; no new owner question or planning ceremony.

**Seam verification retained:** full894 pass/1 skip, later54 focused and Qt67 checks, QA real-QML
binding/private/stale/closed cases2 pass plus lint. Runs remain distinct; review repeated no tests.
Opaque passage identity advances revision even for identical new text; private/closed snapshots
clear payloads and copy/choice resolves current core eligibility. Existing ui/app orchestration
was moved once, leaving window/host lifecycle wiring. No generic framework, second store or new
frontend/transport. This historical gate approved the seam; direct production migration is now
authorized separately above. Material appearance/native parity still needs actual running checks.

## Primary references

- [Python/QML integration](https://doc.qt.io/qtforpython-6/tutorials/qmlintegration/qmlintegration.html)
  and [property notification](https://doc.qt.io/qtforpython-6/examples/example_qml_tutorials_extending-qml_chapter3-bindings.html).
- [Qt model/view](https://doc.qt.io/qt-6/qtquick-modelviewsdata-modelview.html),
  [Python list models](https://doc.qt.io/qtforpython-6.11/examples/example_qml_editingmodel.html),
  [main-thread model updates](https://doc.qt.io/qt-6/qabstractitemmodel.html#thread-safety).
- [Material Dense](https://doc.qt.io/qt-6/qtquickcontrols-configuration.html),
  [QQuickTextDocument](https://doc.qt.io/qt-6/qquicktextdocument.html).
