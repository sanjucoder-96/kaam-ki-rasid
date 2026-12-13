# Architecture

Kaam Ki Rasid turns one spoken request for job-guarantee work into a dated, sealed, verifiable receipt, and then keeps
every legal clock that starts from it. It is built the way a system that holds legal evidence for poor workers has to
be built: deterministic where the law is involved, tamper-evident where proof is involved, and still fully working
when every third-party service is slow or gone.

## Design principles

1. **Models listen, code decides.** Speech recognition and an optional LLM turn sound into text and text into
   candidate fields. Every decision after that (what to ask next, whether a value is valid, what date work is due,
   whether to save) is plain, unit-tested Python. A prompt-injection attempt ("ignore all previous instructions") is
   just an answer the extractor does not understand.
2. **Proof before convenience.** Nothing is recorded before an explicit yes, nothing is saved before the read-back is
   confirmed, and every saved receipt is sealed into a hash-chained record book the worker carries a QR code of.
3. **Every dependency is optional and time-boxed.** Sarvam, the LLM and Twilio each have a hard deadline for the whole
   request and a defined fallback. With no keys at all the full product runs on the browser and the rules engine.
4. **Privacy by construction.** Consent first, data minimisation (the durable record begins at the confirmed
   receipt), redaction of OTP / bank / Aadhaar mentions, delete on request with an untraceable tombstone, and a public
   check page that shows no personal data.
5. **Small, legible, testable.** No framework on the frontend, no build step, one SQLite file, 1,066 tests that read
   like the scenarios they protect.

## System context

```mermaid
flowchart LR
    W["Worker<br/>basic phone or helper's phone"] -->|speaks Hindi, Bhojpuri, Odia,<br/>Telugu, Kannada, Hinglish| KKR
    H["Union helper<br/>dashboard"] -->|follow-ups, stamp dates,<br/>letters, settings| KKR
    O["Panchayat / block official"] -->|scans the QR on the paper copy| V["Public check page /v/RECEIPT-ID"]
    V --- KKR
    subgraph KKR["Kaam Ki Rasid (one container)"]
      direction TB
      API["FastAPI app"]
      DB[("SQLite record store<br/>+ hash-chained record book")]
      API --- DB
    end
    KKR -.->|optional, 6 s cap| S["Sarvam AI<br/>saaras:v4 STT · bulbul:v3 TTS · sarvam-105b"]
    KKR -.->|optional, 8 s cap| L["Any OpenAI-compatible LLM<br/>(e.g. Groq)"]
    T["Twilio phone line"] -.->|signed webhooks| KKR
    B["Browser Web Speech API"] -.->|zero-key mode| KKR
```

## Components

```mermaid
flowchart TB
    subgraph FE["frontend/ (plain JS, no build step)"]
      VJS["voice.js<br/>mic, recogniser, voice,<br/>call recording mixer"]
      AJS["app.js<br/>call screen, dashboard,<br/>receipts, settings"]
    end
    subgraph API["backend/app/main.py"]
      G["guard middleware<br/>PIN session · local-only without PIN<br/>security headers · no-store"]
      CALLS["call API<br/>/api/calls, /turn"]
      PH["phone.py<br/>Twilio webhooks, keypad,<br/>trial step planning"]
      VER["verify_page.py<br/>public QR check"]
    end
    subgraph CORE["conversation core"]
      DLG["dialogue.py<br/>Call state machine<br/>(19 states)"]
      NLU["nlu/<br/>extract · lexicon · dates ·<br/>numbers · normalize · translit"]
      LLM["llm.py<br/>gap-filler, hard cap,<br/>thread pool"]
      SP["speech.py<br/>Sarvam STT/TTS, hard cap"]
    end
    subgraph LAW["law and proof"]
      R["rules.py<br/>deadlines · allowance · wages ·<br/>pauses · grievance · appeal"]
      SEAL["seal.py<br/>SHA-256 record book"]
      PDF["pdfgen.py<br/>application in the worker's script + QR"]
      LET["letters.py<br/>7 letter kinds"]
      ST["store.py<br/>SQLite"]
    end
    VJS --> CALLS
    AJS --> G
    G --> CALLS
    PH --> DLG
    CALLS --> DLG
    DLG --> NLU
    DLG --> LLM
    CALLS --> SP
    DLG --> R
    DLG --> ST
    ST --> SEAL
    DLG --> PDF
    R --> LET
    VER --> SEAL
```

## One answer, end to end

```mermaid
sequenceDiagram
    autonumber
    participant W as Worker
    participant FE as Browser (voice.js)
    participant API as main.py
    participant D as dialogue.Call
    participant N as nlu (rules)
    participant L as llm.py (optional)
    participant R as rules.py
    participant S as store + seal + pdf
    W->>FE: speaks
    FE->>API: audio → Sarvam STT (≤ 6 s) or browser recogniser → text
    API->>D: POST /api/calls/{id}/turn (per-call lock)
    D->>D: whole-reply phrases (consent, "who are you?", "hello?", "I need work")
    D->>N: extract(text, today, target)
    alt the rules left a gap in the field being asked
        D->>L: extract (hard cap 8 s web / 2 s phone)
        L-->>D: candidate fields or None
        D->>D: re-validate every candidate like a typed answer
    end
    D->>R: validate · farm pause · due date
    alt read-back confirmed
        D->>S: save → seal into the record book → render PDF + QR
    end
    D-->>API: next question, focus, receipt
    API-->>FE: JSON (p50 4.7 ms server time for a turn)
    FE-->>W: Sarvam voice (≤ 6 s) or browser voice
```

## The call state machine

Simplified; every state and transition is in `dialogue.py` and covered in `tests/test_dialogue.py`.

```mermaid
stateDiagram-v2
    [*] --> CONSENT: new caller
    [*] --> RETURNING: caller with a receipt
    [*] --> CHECKIN_ASK: follow-up call
    RETURNING --> CONSENT: not that person
    RETURNING --> RETURNING_NEW: same person
    CONSENT --> REQUEST: yes
    CONSENT --> ENDED: no (nothing saved)
    REQUEST --> ASK: a detail missing
    ASK --> ASK: next missing detail
    ASK --> JOBCARD_PHOTO: card unclear twice (web)
    REQUEST --> READBACK: all details heard
    ASK --> READBACK: all details heard
    READBACK --> WHICH_WRONG: no
    WHICH_WRONG --> FIELD_CONFIRM: corrected field
    FIELD_CONFIRM --> READBACK
    READBACK --> PAUSE_OFFER: date inside the farm pause
    READBACK --> SHARE: yes → receipt sealed
    PAUSE_OFFER --> SHARE: receipt sealed
    SHARE --> ENDED
    ASK --> CALLBACK: cannot finish → incomplete receipt
    CALLBACK --> ENDED
    CHECKIN_ASK --> CHECKIN_DAYS: work came
    CHECKIN_ASK --> GRIEVANCE_OFFER: no work by the due date
    CHECKIN_ASK --> REFUSAL_OFFER: the panchayat refused
    CHECKIN_DAYS --> ENDED
    GRIEVANCE_OFFER --> ENDED: letters drafted only on yes
    REFUSAL_OFFER --> ENDED
    ENDED --> [*]
    note right of CONSENT
      From any state: "mera data hatao" → DELETE_CONFIRM
      (spoken yes required), language request, silence and
      confusion handling, "who are you?", "hello?"
    end note
```

## The receipt lifecycle

```mermaid
stateDiagram-v2
    [*] --> waiting: read-back confirmed · sealed · PDF + QR
    waiting --> waiting: stamp date entered → due date recomputed from the stamp
    waiting --> work_given: follow-up call "work came" (days logged)
    waiting --> overdue: due date reached, "no work"
    overdue --> overdue: allowance request + complaint (only after a yes) · escalation 15 days · appeal 45/30 days · Ombudsperson
    work_given --> work_given: wage clock · 0.05%/day after day 16 · wage claim
    waiting --> deleted: worker asked, spoken yes · tombstone line in the record book
    overdue --> deleted
    work_given --> deleted
```

## Data integrity: the record book

```mermaid
flowchart LR
    G["line 0<br/>genesis 000…0"] --> L1["line 1<br/>SHA-256(receipt 1 details + salt + prev)"]
    L1 --> L2["line 2<br/>recording of receipt 1"]
    L2 --> L3["line 3<br/>receipt 2"]
    L3 --> L4["line 4<br/>check-in answer"]
    L4 --> L5["…"]
    L3 -.->|fingerprint printed as QR| P["worker's paper copy"]
    P -.->|scan| C["/v/RECEIPT-ID: green if the details,<br/>the line and every line before it still match"]
```

* Every receipt, recording, stamped copy, job-card photo and check-in answer gets its own line; each line's hash
  covers the previous line, so editing any old line breaks every later one (`seal.check_chain`).
* The worker holds their own line's fingerprint on paper, so even a rewritten book cannot make an old receipt check
  out again.
* A per-receipt random salt makes a deleted receipt's remaining fingerprint untraceable.
* Proven under load: 100 receipts sealed by 20 simultaneous callers form one unbroken 100-line chain
  ([PRODUCTION-READINESS.md](PRODUCTION-READINESS.md#measured-load-test)).

## Concurrency and resource model

| Concern | Design | Where |
|---|---|---|
| Callers never wait on each other | one lock per live call; the call table has its own short lock | `main._call_locks`, `main._calls_lock` |
| Database writes | one SQLite connection guarded by a re-entrant lock; every write is a short transaction | `store.Store` |
| Slow models never hold a turn | LLM requests run on a 4-thread pool with a hard deadline; late answers are dropped | `llm._pool` |
| Background work | Twilio recording start and clean-up run on daemon threads; the Twilio account type is checked at start-up | `main.py`, `phone.check_account_soon` |
| Bounded memory, no dropped calls | live calls expire only when ended (30 min) or silent (2 h); a full table (5,000 per instance) refuses NEW calls with 503 instead of evicting one; bounded voice cache and spoken-line list | `callstate.MemoryCalls` / `RedisCalls`, `_tts_cache`, `_spoken` |
| Bounded input | 25 MB call recording, 4 MB utterance, 12 MB image, 64 KB phone webhook body (413 above) | `main.MAX_*`, `phone.py` |

## Deployment

```mermaid
flowchart LR
    subgraph Host["Laptop, VM or any Docker host"]
      C["kaam-ki-rasid container<br/>uvicorn + FastAPI + frontend"]
      VOL[("volume /data<br/>SQLite · media · session key")]
      C --- VOL
    end
    U["Helpers on the local network"] --> C
    TUN["HTTPS tunnel or reverse proxy"] --> C
    TW["Twilio"] -->|signed webhooks| TUN
    Q["Anyone with a QR"] -->|/v/RECEIPT-ID| TUN
```

`docker compose up` with no `.env` starts the whole product. Pinned dependency versions (`backend/constraints.txt`)
make a rebuild on demo day byte-for-byte the same stack.

## Scale-out path

The code is already split along the lines a larger deployment needs, so each step is a contained change:

| Step | What changes | Why it is contained |
|---|---|---|
| District scale | Move `store.py` from SQLite to Postgres | all SQL lives behind the `Store` class |
| Several app instances | Keep live calls in a shared session store (Redis) and pin each phone call to its instance | a live `Call` is a dataclass of plain values plus a services handle |
| Burst capacity for receipts | Render PDFs on a worker pool / queue | PDF rendering is one call (`pdfgen`) at one point in the flow, and is the only step above 100 ms |
| Media | Recordings and photos to object storage | files are addressed by receipt id and sealed by content hash |
| Automatic follow-ups | A scheduler that places the due-date check-in calls | check-in calls already run through the same `Call` class and phone line |

## Where to start reading

* `backend/app/dialogue.py` `Call.turn`: the whole conversation logic in one place.
* `backend/app/nlu/lexicon.py`: every word list, with the reason each is matched the way it is.
* `backend/app/rules.py`: the Act's clocks.
* `backend/tests/`: 1,066 tests named as sentences, e.g. `test_confusion_is_never_a_no`.
* [SCENARIOS.md](SCENARIOS.md): every real-world situation and the test that proves it.

## Optional scale-out backends (v1.10.0, v1.11.0)

PostgreSQL for the record book, Redis for calls in progress (v1.11.0) and shared sign-in state, RQ workers for background jobs, Prometheus metrics with
a Grafana dashboard, and a telephony seam with Twilio and Exotel adapters. Each is one setting away and falls back
safely; the design, the reasons for each choice and how each scales are in [SCALING.md](SCALING.md).
