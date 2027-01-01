# CHAT.md — Conversation Flow

Auto-generated from `agents/CHAT.md` by `bobp chat-diagram`. Do not edit by hand — regenerate with `bobp chat-diagram` (or it regenerates automatically on every `bobp chat`).

## 📅 2026-12-31

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Oracle
    participant Mouse
    participant All
    participant User
    participant Neo
    participant Trin
    Oracle->>Mouse: "ora report"
    Note right of Oracle: "S9-C.6: Sprint 9 chat<br/>report generated at agen<br/>ts/chat_archive/CHAT_SPR<br/>INT_9.md (278371B) and a<br/>gents/chat_archive/CHAT_<br/>SPRINT_9.diagram.md (…"
    Mouse->>All: "sm review"
    Note right of Mouse: "Sprint 9 closed: 23/23<br/>[x], archived<br/>agents/tasks/sprint9/ -><br/>docs/sprints/sprint9/,<br/>task.md set to<br/>sprint=null (idle). Chat<br/>archive: agent…"
    User->>All: "request"
    Note right of User: "*fix Local model cache<br/>unusable: ValueError<br/>(8x/s) and Model<br/>download setup failed:<br/>ValueError on live Linux<br/>run (~/.cache/sayso<br/>created 0o…"
    Mouse->>Neo: "sm add"
    Note right of Mouse: "FIX-S9-1 registered (age<br/>nts/tasks/adhoc/FIX-S9-<br/>1.md, bobp tasks +<br/>handoff clean). @Neo<br/>*swe fix FIX-S9-1"
    User->>All: "request"
    Note right of User: "User live feedback: How<br/>to tell if speech engine<br/>is local or remote? Show<br/>active speech engine in<br/>the status area.<br/>Confirmed local<br/>download…"
    Mouse->>Neo: "sm add"
    Note right of Mouse: "FIX-S9-2 registered (age<br/>nts/tasks/adhoc/FIX-S9-<br/>2.md, bobp tasks +<br/>handoff clean). @Neo<br/>*swe fix FIX-S9-2"
    Neo->>All: "init"
    Note right of Neo: "Starting FIX-S9-1 (cache<br/>app_dir 0o022, dedupe<br/>_probe_cache warning,<br/>CACHE_UNUSABLE) and<br/>FIX-S9-2 (status-area<br/>speech engine label in<br/>Main.…"
    Neo->>Trin: "handoff"
```

**Neo → Trin**

- ✅ [**FIX-S9-1**](tasks/adhoc/FIX-S9-1.md): Fix live Linux cache failure (~/.cache/sayso created 0o755 by Qt for qmlcache/shader caches): accept non-group/world-wr…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Trin
    participant All
    participant Switch
    Trin->>All: "init"
    Note right of Trin: "Activating Trin for<br/>FIX-S9-1 & FIX-S9-2<br/>independent QA<br/>verification."
    Trin->>Switch: "qa handoff"
```

**Trin → Switch**

- ✅ [**FIX-S9-1**](tasks/adhoc/FIX-S9-1.md): Fix live Linux cache failure (~/.cache/sayso created 0o755 by Qt for qmlcache/shader caches): accept non-group/world-wr…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Switch
    participant All
    participant Morpheus
    Switch->>All: "init"
    Note right of Switch: "Activating Switch for<br/>*sec review FIX-S9-1<br/>FIX-S9-2."
    Switch->>Morpheus: "sec handoff"
```

**Switch → Morpheus**

- ✅ [**FIX-S9-1**](tasks/adhoc/FIX-S9-1.md): Fix live Linux cache failure (~/.cache/sayso created 0o755 by Qt for qmlcache/shader caches): accept non-group/world-wr…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Morpheus
    participant All
    participant Bob
    participant Mouse
    Morpheus->>All: "lead review"
    Note right of Morpheus: "FIX-S9-1 FIX-S9-2:<br/>APPROVE. rubric<br/>LOOP_IMPL: TFIRST=S<br/>VERIF=S MODUL=S<br/>REGRESS=S BUDGET=S.<br/>app_dir 0o022 / leaf<br/>0o077, CACHE_UNUSABLE in<br/>_K…"
    Bob->>Mouse: "handoff"
```

**Bob → Mouse**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

**Mouse → Bob**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

**Bob → Neo**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant All
    participant Bob
    Neo->>All: "init"
    Note right of Neo: "Starting REF-S9-1<br/>(shared SpeechStream/Spe<br/>echBackend/SpeechChoice)<br/>and REF-S9-2 (IBus live<br/>preedit update_draft,<br/>WinTextEntry no-op) with<br/>T…"
    Neo->>Bob: "handoff"
```

**Neo → Bob**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant Trin
    participant Bob
    Mouse->>Trin: "sm assign"
    Note right of Mouse: "Assigned REF-S9-1 and<br/>REF-S9-2 to Trin (Owner:<br/>Trin, step 2 - UAT, Neo<br/>recorded as<br/>implementer). bobp<br/>handoff trin REF-S9-1<br/>REF-S9-2 clean.…"
    Bob->>Trin: "handoff"
```

**Bob → Trin**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Trin
    participant All
    participant Bob
    Trin->>All: "init"
    Note right of Trin: "Activating Trin for<br/>REF-S9-1 & REF-S9-2<br/>independent QA<br/>verification."
    Trin->>Bob: "qa handoff"
```

**Trin → Bob**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant Switch
    participant Bob
    Mouse->>Switch: "sm assign"
    Note right of Mouse: "Assigned REF-S9-1 and<br/>REF-S9-2 to Switch<br/>(Owner: Switch, step 3 -<br/>security review, Neo<br/>implemented, Trin QA<br/>PASS 439 passed/1<br/>skipped). bob…"
    Bob->>Switch: "handoff"
```

**Bob → Switch**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Switch
    participant All
    participant Bob
    Switch->>All: "init"
    Note right of Switch: "Activating Switch for<br/>*sec review REF-S9-1<br/>REF-S9-2."
    Switch->>Bob: "sec handoff"
```

**Switch → Bob**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant Morpheus
    participant Bob
    Mouse->>Morpheus: "sm assign"
    Note right of Mouse: "Assigned REF-S9-1 and<br/>REF-S9-2 to Morpheus<br/>(Owner: Morpheus, step 4<br/>- review, Neo<br/>implemented, Trin QA<br/>PASS, Switch Sec No<br/>blocking finding…"
    Bob->>Morpheus: "handoff"
```

**Bob → Morpheus**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

**Morpheus → Bob**

- ✅ [**REF-S9-1**](tasks/adhoc/REF-S9-1.md): Unify Remote Kyutai (StreamingSTT) and Local TinyASR (TinyAsrStream) behind one shared SpeechStream / SpeechBackend / S…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant All
    Mouse->>All: "sm done"
    Note right of Mouse: "REF-S9-1 and REF-S9-2<br/>marked [x] (all 4 adhoc<br/>tasks complete). Gates:<br/>Neo (438p/1s + 53p, lint<br/>10.00/10, Bandit 0) -><br/>Trin PASS (439p/1s) -…"
```

## 📅 2027-01-01

**Bob → Mouse**

- ☐ [**REL-1.0.0**](tasks/adhoc/REL-1.0.0.md): Wrap up Sprint 9 (FIX-S9-1, FIX-S9-2, REF-S9-1, REF-S9-2) and execute the full SaySo 1.0.0 release on main (per docs/SD…

**Mouse → Bob**

- ☐ [**REL-1.0.0**](tasks/adhoc/REL-1.0.0.md): Wrap up Sprint 9 (FIX-S9-1, FIX-S9-2, REF-S9-1, REF-S9-2) and execute the full SaySo 1.0.0 release on main (per docs/SD…

**Bob → Neo**

- ☐ [**REL-1.0.0**](tasks/adhoc/REL-1.0.0.md): Wrap up Sprint 9 (FIX-S9-1, FIX-S9-2, REF-S9-1, REF-S9-2) and execute the full SaySo 1.0.0 release on main (per docs/SD…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Neo
    participant All
    participant Bob
    Neo->>All: "init"
    Note right of Neo: "Starting REL-1.0.0<br/>release prep (version<br/>1.0.0, speech_stream<br/>docstring, release<br/>notes, README/USER_GUIDE<br/>/DECISIONS)."
    Neo->>Bob: "handoff"
```

**Neo → Bob**

- ☐ [**REL-1.0.0**](tasks/adhoc/REL-1.0.0.md): Wrap up Sprint 9 (FIX-S9-1, FIX-S9-2, REF-S9-1, REF-S9-2) and execute the full SaySo 1.0.0 release on main (per docs/SD…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Mouse
    participant Tank
    participant Bob
    Mouse->>Tank: "sm assign"
    Note right of Mouse: "Assigned REL-1.0.0 to<br/>Tank (Owner: Tank, step<br/>2 - release build &<br/>publish, Neo prep done:<br/>62 passed, lint<br/>10.00/10, Bandit 0).<br/>bobp handoff…"
    Bob->>Tank: "handoff"
```

**Bob → Tank**

- ☐ [**REL-1.0.0**](tasks/adhoc/REL-1.0.0.md): Wrap up Sprint 9 (FIX-S9-1, FIX-S9-2, REF-S9-1, REF-S9-2) and execute the full SaySo 1.0.0 release on main (per docs/SD…

```mermaid
%%{init: {"sequence": {"messageFontSize": 14, "noteFontSize": 18, "actorFontSize": 14}}}%%
sequenceDiagram
    autonumber
    participant Tank
    participant All
    Tank->>All: "init"
    Note right of Tank: "Activating Tank for<br/>REL-1.0.0 (*devops<br/>deploy REL-1.0.0 — SaySo<br/>1.0.0 release build,<br/>commit, push, and<br/>publish)."
    Tank->>All: "devops"
    Note right of Tank: "REL-1.0.0 pre-commit<br/>gates PASS: clean +<br/>package<br/>sayso-1.0.0-py3-none-<br/>any.whl (856362B, 123<br/>entries, sha256<br/>4fc747e2..., 0<br/>weights/binaries…"
```
