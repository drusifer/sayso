# SEC-015: Late or stale words are typed into whatever window has focus (ARCH_SPRINT6 section 4)

- **Severity:** Medium - server-supplied text can arrive seconds after stop, lock or a hung target and be typed as keystrokes into a different app; Enter is filtered, but single-key shortcuts still act.
- **Status:** Open - design wording confirmed 2026-12-10 (ARCH_SPRINT6 section 4, with Switch's corrections); (a), (c) verified at Phase 2a Gate 5a, (b) at Phase 3. Residual added: same-window field or tab changes are not detected
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-10 / Switch
- **Affected:** `docs/sprints/ARCH_SPRINT6.md` section 4 (steps 4 and 6, single delivery worker, lock bullet)
- **Class / reference:** CWE-367 (state changes between check and use); unintended input destination

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Add the "stop typing, keep per rule, say so" conditions below to section 4 | Before Phase 2 |
| Neo | Implement; Trin tests each condition with a fake foreground and clock | Phase 2 (lock case Phase 3 at latest) |

## Evidence

- **Detect:** step 6 "Late words follow the same path"; `stt_stream.py` allows 1.5 s tail plus 5 s flush, and keeps 5 s of speech while reconnecting; the design bounds no age for queued words and the lock rule only calls `Dictation.stop()`.
- **Observed:** document review only.
- **Confidence:** High for the design gap; Low for how often it matters.

## Impact and Reachability

Release the key, click elsewhere, and the tail lands there (a terminal, a mail client with single-key commands). A worker stalled on a hung app releases its backlog into the next app. After a lock, queued words can be typed once the session is unlocked. While the mic is on, words following focus is intended (story 20.2, same as Linux).

## Recommendation

- **Fix:** do not type a word (keep it under the SEC-014 / password rules, and say so) when: (a) it arrives after stop or release and the foreground window differs from the one that received the previous word, or from the one in front at stop if none was typed; (b) the session was locked or disconnected since the dictation began; (c) it has waited in the queue more than about 5 s.
- **Verify:** unit tests per condition; owner switches window right after release.
- **Alternatives rejected:** binding the whole dictation to one window (breaks 20.2 and the Start-button flow).

## Risk Acceptance

Not accepted. Residual: while the mic is on, a window that takes focus receives the words; the guide should say so.
