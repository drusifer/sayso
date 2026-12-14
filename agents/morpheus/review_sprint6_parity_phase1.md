# Linux parity Phase 1 architecture review

2026-12-10, Morpheus. **APPROVE** the source increment after Trin UAT-P1-01..07
PASS and Switch's clear Phase 1 gate. Owner O1 desktop acceptance remains pending.

`rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`

- Shared `controller.py` owns toggle/poll decisions, state strings and presentation,
  notice decisions and independent-resource teardown. GTK imports those definitions;
  Qt binds them to widgets and a timer. `runtime.py` moves the prior composition once,
  so both shells use the existing Dictation/CleanupMode word handler and model setup.
- Qt modules never import the GTK main/app/window path. Runtime's delayed Linux imports
  require IBus/GLib/Gio, not Gtk/Gdk/Adw; subprocess import guards cover the dependency
  path. Preview clears direct IBus client environment before QApplication creation and
  rejects a non-GLib dispatcher before bridge/runtime actions.
- Bridge uses the existing bounded no-activation known-owner quit, refuses remote/racing
  ownership and exports only fixed actions. Preview cleanup and signals converge on
  idempotent teardown. Independent cleanup continues across exceptions. Phase 1 uses
  the existing Linux capture/sound/notification implementations deliberately; Phase 2a
  replaces these, Phase 3 injects cleanup seams, Phase 7 completes import placement.
- Private/late-result protection remains in the one existing cleanup path and is tested
  through the controller. Output is plain text. Read-only/copy and minimal hold controls
  are present; full screens and recovery controls remain Phase 4/5 work.
- `manage_autostart=False` protects the installed login entry. Temporary hold-key binding
  ownership is still required and restored; changing the shared hold preference is an
  intentional settings write. The preview does not perform desktop setup or installation.
  Clarified task 1.3 wording to avoid claiming that no settings/binding change is possible.

Evidence reviewed, not rerun: new tests initially red, affected tests and lint pass;
full run 786 passed/1 skipped with the two known locked-GTK failures; unchanged exact
pair then passed on Tank's private Broadway display. QA's added failure/isolation tests
passed in a separate 12-test run with lint. Switch scan: 304 commits, no leaks.
These are combined evidence, not one second all-green full run.

Earlier synthetic tests could launch the real IBus restoration helper; historical impact
is unknown. Final flow fixtures install a fail-closed Popen barrier for their whole lifetime
and mock intentional teardown. No compensating desktop action was attempted. This review
made no new runtime or live desktop call and repeated no tests.

No blocking architecture/DRY finding. Preserve the existing migration ledger and O1
limitations; do not claim full R1-R7 or desktop parity yet. Next: Neo Phase 2a shared
audio, sound and notification services, with H3/H4 and fake device/service boundaries.
