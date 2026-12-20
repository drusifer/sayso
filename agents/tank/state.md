# Tank State

## Context
- **Windows recovery 2026-12-18:** Current owner requests Windows readiness. Read-only inspection found `bobp make help` fails because Makefile POSIX recipes execute under cmd.exe (`-z was unexpected`, line 47). Taskfile PATH uses Unix separators and run unconditionally imports Linux dev_run/gi. Existing venv is Python 3.14 but PATH python is 3.15, so setup must preserve/select intended interpreter. Qt/comtypes present; openai/typesafe absent per manifest Windows exclusion. No tests/builds or application actions performed; only help discovery. Protocol update edits preserved.
- **0.8.0 release result:** Commit/tag ca5a381bca9719e72884c31c43347e1183f7b177 pushed to main/v0.8.0. bobp make release PASS: 900 passed, 1 skipped, 93% coverage. GitHub Release https://github.com/drusifer/sayso/releases/tag/v0.8.0 published with docs/releases/0.8.0.md body. Workflow https://github.com/drusifer/sayso/actions/runs/49388873515 build succeeded; normal pending-deployment approval posted for existing pypi environment 30215036880, deployment 8548298729. No policy bypass/change; owner explicitly authorized publication.
- **Release 0.8.0 authorized (2026-12-14):** Owner explicitly requests bump and release. Base 0017e4f contains committed doc grooming. Neo bumped pyproject.toml and sayso/__init__.py, wrote docs/releases/0.8.0.md and updated README. Commit/push/tag/GitHub Release and existing PyPI deployment review are authorized; no installed app/desktop actions. Preserve stash@{0}.
- **Release preflight:** lint PASS 15:03:21; security-scan PASS 15:03:29 (356 commits, no leaks); package PASS 15:03:33. Wheel build/package/sayso-0.8.0-py3-none-any.whl: 137967 bytes, 89 entries, 78 Python modules and Main/Settings/DiffView QML match current source, no retired GTK/Widgets/preview/tests. SHA256 3f574edee30df37ce7040a8fe2c6bdf44539b5d7c48db34acb43438cbce0191d. Setuptools namespace warning is nonfatal; data contents verified.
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
**WIN-2 preservation check:** Compared HEAD Taskfile. Original release had tests, app/manifest clean check, tag/push/GH creation; no main/remote-head checks existed. Native recipe retains these and now adds lint/secrets, main, matching fetched origin/main and absent-tag guards under conductor direction. Restored Linux install gi preflight (including Pango), stale package build cleanup and hook chmod. Removed obsolete mise.toml; installed gitleaks path remains usable without mise invocation. Static diff check passed; no release/install/scan or concurrent build executed.
**WIN-2 lint follow-up:** pylint default plugins failed because project PYTHONPATH made astroid resolve installed files as venv.Lib.*. Python -I restores plugin imports without weakening duplication checks. Added focused lint-duplicates; it now reports actual R0801 runtime vs win.runtime server-config logging. Neo owns application resolution. Hook remains unconfigured; no commit requested, no git config mutated. Switch informed conductor.
**WIN-2 superseding owner direction (2026-12-18):** Native Makefile now follows ../BobProtocol: cmd.exe Windows, /bin/sh POSIX, explicit overridable quoted tool paths, no Task forwarding/Git sh/8.3. Taskfile deleted. Existing Python3.14 preserved; Linux system-site gi setup and owner-release path retained. help and actual setup PASS, diff check PASS. SDLC rewritten to final mechanism. Neo owns build slot for targeted WIN-3 validation. No fresh bootstrap, Linux execution, installed desktop or release claim.
**Active WIN-2:** Mechanism changes complete: Make selects Git POSIX shell via standard short path (custom SHELL override documented); Task preserves Windows PATH, retains existing venv interpreter, creates isolated new Windows venv, omits Linux owner-release helper on Windows. SDLC updated. help PASS, run dry-run PASS, cached setup PASS, diff check PASS. No fresh bootstrap/live launch/application tests claimed. Shared build log released to conductor. Prior release entries below are historical.
**Status:** Tank release complete — 0.8.0, 2026-12-14. Local gates, commit/tag/push, GitHub Release, existing PyPI deployment approval and workflow 49388873515 all PASS. Build and publish jobs succeeded. PyPI version JSON briefly still returns 404 immediately after job completion; root/Trin must confirm visibility and verify public artifact bytes before final release claim. Prior documentation audit below is historical.
**Scope:** Release package, version/notes and existing workflow only. No subagents or desktop changes.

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
Windows recovery: conductor/Neo can run bobp make run after application fixes. Fresh bootstrap remains unverified; standard Git short path must exist or provide SHELL override. Linux recipes retained but not executed here. Do not rerun prior release actions below.
0. Check workflow 49388873515 completion and live https://pypi.org/pypi/sayso/0.8.0/json; hand artifact verification to Trin through root. Release already published/tagged and deployment approved, so do not repeat release/full-suite commands or overwrite immutable tag. Historical documentation next steps below no longer restrict the explicitly authorized release.
1. Root/Oracle finish the requested doc groom using the provided SDLC verdict.
2. No more Tank action or app retest is needed for this doc-only pass.
3. If a future task requests toolchain/bootstrap work, check the documented Pango preflight gap and known user-site dependency visibility before claiming a clean environment.
4. Treat old artifact paths/counts as dated evidence; do not offer them as current accepted-UX builds without a new authorized build reason.
5. Do not infer Windows work, package rebuild, live acceptance, install or release from documentation grooming.

---
*Last updated: 2026-12-14*
