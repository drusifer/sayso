# WIN-FIX-1 self-focus diagnosis

Read-only investigation, 2026-12-18. Owner-operated PID21476/session49854 left untouched. No builds, native probes, or behavior changes.

## Confirmed boundary

Owner confirms external T3 focus streams into both T3 and Sayso Output, whereas Sayso focus yields neither. Earlier diagnostic capture contains STT word events followed by UIA COMError, missing identity and abandoned passage. Live log at22:36:50 onward confirms successful external SendInput and retention. Exact HRESULT and failing UIA operation are not logged, so the first attempt's complete root cause remains unconfirmed.

`CleanupMode.drain` runs delivery on the main thread and only appends transcript when `commit_passage` permits retention. `WinTextEntry` synchronously calls `Privacy.focused`; that method waits on a worker Event for300ms. The worker requests focused-element metadata with200ms UIA timeouts. Qt's Windows UIA provider declares its provider STA with UseComThreading. Blocking the GUI thread can therefore prevent its own COM provider from servicing the worker request until timeout. This is a strong source-supported explanation for the self-focus-only errors, not a measured HRESULT diagnosis.

Output is already `readOnly: true` and bound to `window.view.transcript` in Main.qml. No editability change is required. SendInput success is also not proof that a read-only control accepted text; presentation must not depend on injecting into Sayso.

References: [Microsoft UIA threading guidance](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading), [Qt6.10 Windows UIA provider, get_ProviderOptions](https://github.com/qt/qtbase/blob/6.10/src/plugins/platforms/windows/uiautomation/qwindowsuiamainprovider.cpp), [Qt accessibility state](https://doc.qt.io/qt-6/qaccessible-state.html). Qt source is design evidence; installed provider HRESULT/stack was not probed.

## Proposed bounded change

At the Windows edge, identify own focused Qt window by matching its actual HWND to the native foreground window. Obtain local Qt focus/accessibility metadata synchronously on the GUI thread and return only primitive identity/privacy data. Do not route own-window metadata through worker COM. For positively classified public own-app focus, permit transcript-only delivery without SendInput. Retain existing desktop, stale-word, window/control identity, stop/invalidation and sticky sensitivity checks. External targets continue through current UIA/input path.

Do not treat every own-process window/control as public: Settings contains a password/API-key field. Unknown/invalid local metadata must fail closed, and sensitive focus must revoke retained text just as external password focus does. Local metadata must inspect focus identity/state only, never field contents. A trusted explicit public main-surface classification may be needed when Qt focus is a window/container; it must not extend to Settings or arbitrary unknown controls. Place any Qt inspection in the existing system/UI adapter boundary and inject it from Windows host composition; no OS branches in shared core or QML.

Regression scope: narrow local snapshot contract for public Output/main surface, password and unknown metadata; adapter contract proves public own focus retains transcript with zero UIA/SendInput calls and rejects focus/desktop changes. Reuse shared transcript/privacy policy coverage. Keep native owner self-focus retry as acceptance after independent review. No speculative STA/MTA-only change: apartment mode alone would not free a synchronously blocked GUI provider thread.

## Implemented and self-validated

After conductor closed source gracefully and preserved build/win-self-focus-before-fix.out, implemented the approved minimal edge fix. `system/qt_focus.py` matches actual foreground HWND to own Qt window, reads focus metadata on the GUI thread, uses stable native QObject identity, and returns a primitive snapshot. Main content surface and recognized public controls allow transcript-only retention. Settings popup remains unknown except the semantic serverKey, which remains private even revealed. Unknown/destroyed metadata fails closed. Windows host injects the callback; shared core/QML are unchanged.

External UIA now supplies separate editability metadata: Value.IsReadOnly property30046 for Edit/Document and explicit known noneditable controls. Unknown editability never injects keys. Public retained speech no longer requires successful SendInput; only accepted actual input appends token.landed. Before/after privacy/identity and desktop guards remain. Private/unknown live state reports why Output is withheld. Existing UIA thread configuration is unchanged.

Evidence: `bobp make test-q ARGS="tests/test_qt_focus.py tests/test_win_app.py tests/test_win_privacy.py tests/test_cleanup_mode.py tests/test_presentation.py tests/test_import_boundaries.py tests/test_win_imports.py"`85passed1.41s. Final stable-QObject identity and input-refusal notice changes: targeted first3modules27passed0.74s. Final `bobp make lint`PASS22:44:27. Initial focused run exposed existing test_win_app QCoreApplication fixture preventing a later real Qt fixture; it now reuses tests.quick_helpers.app. One mistyped test filename ran no tests, corrected immediately. Ruff assertion formatting fixed; no unresolved gate loops.

No real mic/provider/native key injection during implementation. No editable Output change, dependency change, STT/network workaround, restart, commit or push. Source/build idle; independent Trin/Switch/Morpheus review and owner self-focus retry remain required. Public noneditable classification is intentionally narrow; unrecognized Settings/non-main controls remain unknown with explanation.
