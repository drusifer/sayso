# Tank State

## Context
- Current base: main `a67db2f`, the migration/accepted Qt Quick UX/consolidated security reviews were committed and pushed before this documentation pass. No commit/push is authorized for this new pass.
- One production Qt Quick Controls Material app; Python core/presentation/services shared. No maintained GTK/Widgets fallback, fake Material preview, preview targets/aliases, custom mic painting or QSS helpers.
- Preserve accepted December 14 UX: system font family/size/style with regular weight, native accent read through Gio/Pango, compact spacing and label geometry. Owner visually accepted and exercised dictation/comparison; logs recorded cleanup applied. This is not exhaustive O1–O6 native/accessibility/upgrade certification.
- Linux startup imports Gio/GLib and Pango 1.0 through system gi; desktop preference reads do not write settings. Missing GNOME schema/read errors use Qt appearance defaults, but the Pango typelib itself is a startup prerequisite. Existing Makefile lists python3-gobject/ibus-libs; check-system-deps checks IBus only. Fresh minimal-OS Pango preflight remains a documented gap, not a toolchain change made here.
- Windows app work remains parked. Reusable APIs live in sayso/win; probe/test/guide remain outside shipped app in spikes/windows_trial. No Windows runtime verification claimed.
- Build entrypoints: Taskfile via Makefile/bobp. run prepares setup, executes bounded dev_run release helper, then real main; no install. install explicitly uses pipx plus installed setup. Ordinary startup/setup remain conservative. package builds an inspection wheel; no app/runtime install.
- Existing Vulture recognizes exact @Slot/@Property; Ruff external=[V] preserves narrow caller annotations. Parked Windows caller is Vulture input only. No generated whitelist/QML parser or dummy callers.
- Historical wheel evidence is retained in docs/SDLC.md and CHAT: December 12 artifact /tmp/sayso-material-final.2UB34P/build/package/sayso-0.7.0-py3-none-any.whl, 135600 bytes/89 entries, SHA256 63321176ec351cfb0cbc6fb51aa2dd08b2f1e90d321ecf8e4ac77d39b0e9a134. It matched that day's 78 Python/3 QML snapshot, but predates later font/spacing/UI corrections and does not match current source.
- Routine build/SDLC approval is delegated to Tank (owner December 10 instruction). Actual launch/install/config/input/release actions need applicable user authorization; this pass is documentation-only. Preserve unrelated work/stash.

## Current Task
**Status:** Complete — bounded SDLC freshness audit for the requested doc groom, 2026-12-14.
**Scope:** docs/SDLC.md plus this state/CHAT only. Oracle owns other documentation; root conducts the pass. No subagents.

### Completed
- Inspected current Makefile, Taskfile.yml, pyproject.toml, mise.toml, release workflow, CLI/main/Qt composition, linux/startup preference reads, and recorded user acceptance/limits.
- Removed the never-built GJS extension from the current toolchain table; Windows now clearly parked/unimplemented rather than an available install target.
- Documented required Pango/Gio native appearance path and read-only settings/fallback; disclosed current IBus-only preflight without changing the recipe/check.
- Corrected current CLI wording: no verb means show unless --background. Added descriptions of the actual release and security-scan-secrets targets.
- Replaced stale current-source wheel claims with dated December 12 snapshot evidence. Recorded later accepted visual/dictation evidence separately from exhaustive O1–O6 claims.
- Footer now states documentation-only inspection against a67db2f, dated December 14; no fresh-environment conformance claim.
- git diff --check -- docs/SDLC.md passed. git diff --numstat for sayso/tests/Makefile/Taskfile/pyproject/mise was empty: source and tooling unchanged.
- SDLC doc-inspection rubric PASS: TRUE=S WHOLE=A CLEAN=A CLASS=S CHECK=A GAPS=S. CLEAN/CHECK are static documentation findings; fresh bootstrap/conformance remains unperformed.
- Reported rubric/findings to Oracle/root; no conflicts with Oracle's file ownership.

### Not Performed
No builds, tests, package refresh, runtime imports, app launch/install/setup, gsettings/config/input changes, toolchain/source edits, external mirrors/ignored-skill regeneration, commits or pushes.

## Next Steps
1. Root/Oracle finish the requested doc groom using the provided SDLC verdict.
2. No more Tank action or app retest is needed for this doc-only pass.
3. If a future task requests toolchain/bootstrap work, check the documented Pango preflight gap and known user-site dependency visibility before claiming a clean environment.
4. Treat old artifact paths/counts as dated evidence; do not offer them as current accepted-UX builds without a new authorized build reason.
5. Do not infer Windows work, package rebuild, live acceptance, install or release from documentation grooming.

---
*Last updated: 2026-12-14*
