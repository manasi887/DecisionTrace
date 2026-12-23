# DecisionTrace — System Architecture

**Version:** 2.0
**Desktop:** Tauri + React
**Backend:** Python + FastAPI
**Database:** PostgreSQL
**Communication:** HTTPS and WSS/WebSockets
**Status:** Initial Release Architecture

## 1. Architecture Overview

DecisionTrace is an installable desktop meeting assistant backed by a
cloud-hosted FastAPI service. The desktop shell captures and controls a meeting,
the React UI displays live and editable results, and the backend runs audio,
transcription, speaker analysis, NLP, consistency, summarisation, and report
processing.

PostgreSQL stores conversations and, according to the meeting storage policy,
audio references or metadata, transcript segments, findings, evidence,
timestamps, revisions, reports, users, and role assignments.

## 2. High-Level Architecture

```text
                MEETING PARTICIPANTS
                        |
                        v
       +--------------------------------+
       | Tauri Desktop Application      |
       | React UI + capture controls    |
       | visible recording indicator    |
       +---------------+----------------+
                       | HTTPS / WSS
                       v
       +--------------------------------+
       | Cloud-hosted FastAPI Backend   |
       | Pydantic validation            |
       +---------------+----------------+
                       |
       +---------------+----------------+
       | Audio capture and transcription|
       | Whisper-compatible STT        |
       | Diarisation + timestamps       |
       +---------------+----------------+
                       |
       +---------------+----------------+
       | NLP and analysis pipeline      |
       | spaCy                         |
       | Sentence Transformers         |
       | NLI + contextual analysis      |
       | hybrid summarisation / MoM     |
       +---------------+----------------+
                       |
       +---------------+----------------+
       | PostgreSQL                     |
       | findings, evidence, reports    |
       | users, roles, retention policy |
       +--------------------------------+
```

## 3. Desktop Component

The Tauri shell owns device audio capture and native application lifecycle
functions. The React frontend owns meeting controls and result presentation.

Responsibilities:

- Start, pause where supported, and stop meeting capture.
- Obtain explicit recording consent and display a visible indicator.
- Select cloud or device-only persistent storage before capture.
- Stream or submit captured audio to the backend during online operation.
- Display live transcription, speaker labels, timestamps, and interim analysis.
- Generate editable meeting notes and MoM reports.
- Export reports to user-selected formats.
- Prevent external AI calls without disclosure and permission.

Tauri and React do not determine meeting facts independently. The backend
returns validated findings with evidence.

## 3.1 Audio Capture and Resilience

The initial release distinguishes two audio sources:

- **Microphone audio:** audio selected by the operating system's microphone
  device or the user.
- **System audio:** audio output that may include remote participants or meeting
  applications. System-audio capture is platform-dependent and is not claimed as
  implemented by this specification. It requires a separate platform capability
  decision before implementation.

Capture produces numbered audio chunks with a meeting-relative timestamp and
source identifier. The desktop may temporarily buffer chunks in memory or a
device-local temporary file while audio is being sent. Chunk buffering must be
bounded and must not become persistent cloud storage.

Capture failures must be visible in the UI and must set the processing state
appropriately. The desktop should stop or suspend capture when microphone or
device permissions are lost, and must preserve already captured audio locally
for cloud meetings unless retention rules require deletion.

For WSS reconnection:

- use meeting and session identifiers plus chunk sequence numbers;
- pause or buffer new chunks within defined local limits;
- resume only after authenticated reconnection;
- acknowledge and replay unacknowledged chunks when safe;
- mark irrecoverable gaps in the transcript rather than filling them with invented text;
- transition to `failed` if processing can no longer continue or preserve evidence.

## 4. Backend Component

FastAPI provides REST endpoints for meeting setup, authentication, storage
policy, reporting, and review operations. WebSockets provide live transcript,
speaker, finding, status, and report updates.

Responsibilities:

- Validate requests and events with Pydantic.
- Authenticate users and enforce role-based access.
- Create and manage meeting sessions.
- Coordinate audio ingestion and processing.
- Stream live updates.
- Run transcript, analysis, summarisation, and report services.
- Store or delete information according to meeting and retention policies.

All live and final processing state changes must be validated and published
through Pydantic models and WebSockets.

## 5. Audio and Transcription Pipeline

The desktop sends audio to the backend with session and consent metadata.
A Whisper-compatible model generates text. A diarisation component assigns
speaker labels and the pipeline retains segment start and end timestamps.

The transcript pipeline must:

- Preserve original text and segment order.
- Keep timestamps for live evidence.
- Avoid assigning real-world identities from speaker labels alone.
- Mark uncertain or incomplete diarisation clearly.
- Reconcile final text with live interim transcripts where possible.

Live transcription may use partial and final segments. Microphone audio and
system audio, if enabled and permitted later, must remain source-labelled so
diarisation and timestamps cannot imply that different speakers were identified
without evidence.

## 6. NLP and Analysis Pipeline

### 6.1 Text and Semantic Analysis

- spaCy performs segmentation and linguistic preprocessing.
- Sentence Transformers identify semantically related statements.
- spaCy and contextual rules extract candidates for decisions, commitments,
  action items, deadlines, owners, and unresolved questions.

### 6.2 Consistency Analysis

NLI and contextual rules compare related statements. Semantic similarity alone
does not establish a contradiction or revision.

- Explicit replacement is a revision and preserves original and new values.
- Conflicting values without replacement evidence are potential contradictions.
- Insufficient context is unresolved or uncertain.
- Suggestions are not approved decisions or commitments.

### 6.3 Summarisation and MoM

The summarisation service uses a hybrid approach:

- Models that run on the user's device may generate initial summaries or reports
  and remain available for device-only processing where the implementation
  supports them.
- Models that run on the DecisionTrace cloud backend perform centrally managed
  Whisper, spaCy, embedding, NLI, and summarisation work for cloud meetings.
- Optional external LLM APIs run outside the user's device and
  DecisionTrace-managed backend. External processing requires clear disclosure,
  explicit user permission, provider selection, and a meeting-level record.
- Generated text must remain editable and clearly distinguish AI-generated notes.
- Source evidence should be available alongside generated findings.

The storage policy is independent of the execution location: device-only meetings
must not persist content in DecisionTrace cloud databases, object storage, or
backups even when a cloud-hosted model is selected only for temporary processing.

## 7. Data Flow

1. The user authenticates and creates a meeting.
2. The user selects storage policy and confirms recording consent.
3. Tauri starts audio capture and a WSS session.
4. Audio chunks are streamed to the backend.
5. Whisper-compatible STT creates timestamped text.
6. Diarisation assigns speaker labels.
7. The backend publishes live segments and interim status.
8. spaCy and embeddings extract candidate findings.
9. NLI and contextual analysis classify revisions and contradictions.
10. Evidence links findings to segment IDs and timestamps.
11. Summarisation creates meeting notes and MoM content.
12. The React UI presents editable findings and reports.
13. PostgreSQL persists content permitted by the meeting storage policy.

## 7.1 Meeting Processing Lifecycle

The canonical live processing states are:

- `starting`: authentication, consent, storage selection, and session setup are
  in progress.
- `recording`: audio capture and live processing are active.
- `processing`: capture has stopped or the live phase has ended and final
  transcription, analysis, or report generation is in progress.
- `completed`: required processing finished and the available report and findings
  are final for the meeting.
- `failed`: processing could not continue, with a recorded error category and
  safe retry or recovery options.
- `stopped`: the user explicitly stopped capture or cancelled processing before
  completion.

Approved transitions are:

- `starting` -> `recording`, `stopped`, or `failed`
- `recording` -> `processing`, `stopped`, or `failed`
- `processing` -> `completed`, `stopped`, or `failed`
- `stopped` -> `processing` when post-processing is authorised, or `completed`
  if no further processing is required

Terminal states are `completed`, `failed`, and `stopped`. A stopped meeting may
retain recoverable device-local data according to the selected storage policy.
Cloud-meeting recovery and retries must not bypass consent or storage controls.

## 8. Storage Policy

`MeetingStoragePolicies.storage_scope` is authoritative. The policy is selected
and confirmed before capture begins.

**Cloud meetings** persist audio, transcripts, findings, reports, backups, and
associated evidence in controlled DecisionTrace systems according to the meeting
storage policy and retention period.

**Device-only meetings** persist audio, transcripts, findings, reports, and
temporary processing output on the user's device only. They must never persist
any of these meeting-content categories in PostgreSQL, object storage, cloud
backups, logs containing recoverable meeting content, or external-provider
systems.

This prohibition includes persistent database records for raw transcripts,
speakers, transcript segments, findings, evidence, meeting reports, and audio
artifacts. A device-only conversation must keep `raw_transcript` empty.

For temporary cloud processing requested for a device-only meeting:

- disclose the exact content and purpose before processing;
- require explicit per-meeting permission;
- record consent and provider/model choices locally or in a non-content cloud
  consent record;
- use encrypted transfer and a non-persistent execution path;
- do not stage temporary content in ordinary PostgreSQL meeting, transcript,
  finding, report, evidence, or audio tables before deletion;
- delete transmitted audio, text, findings, and provider responses from temporary
  storage and provider-side resources at the end of the operation;
- verify deletion or record provider deletion limits before proceeding; and
- discard cloud processing errors or logs unless they contain no meeting content.

The initial release is online. Offline operation is not a promised MVP feature.

## 9. Evidence and Canonical Data

All findings use the canonical taxonomy and status values documented in
`datasets/evaluation/README.md`. Evidence references must include a valid
segment ID and timestamp when available.

The six existing transcripts and ground-truth files remain validation assets.
The architecture must not imply that analysis evidence invents missing facts.

## 10. Security Architecture

- Authenticate users and enforce role-based access.
- Use HTTPS and WSS for network communication.
- Encrypt data in transit and at rest.
- Store secrets in secure environment-specific secret management.
- Encrypt backups and enforce retention and deletion rules.
- Show recording consent and a visible recording indicator.
- Disclose external AI processing and require permission.
- Avoid absolute-security or zero-leakage claims.

## 11. API and WebSocket Groups

Representative REST resources:

- Authentication and session management.
- Meetings and meeting storage policy.
- Audio and live session control.
- Transcript segments and speaker labels.
- Findings and evidence.
- Meeting notes and MoM reports.
- Reports, export, retention, and deletion.

Representative WebSocket events:

- `meeting.starting`, `meeting.recording`, `meeting.processing`
- `meeting.completed`, `meeting.failed`, and `meeting.stopped`
- `transcript.partial`
- `transcript.final`
- `speaker.updated`
- `finding.created` and `finding.updated`
- `report.updated`
- `processing.status`
- `meeting.error`

Event shapes and endpoint paths require implementation-phase Pydantic models.
No application feature is implemented by this specification.

---

**End of System Architecture — Version 2.0**
