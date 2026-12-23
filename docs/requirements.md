# DecisionTrace — Software Requirements Specification

**Version:** 2.0
**Project:** AI-Powered Installable Desktop Meeting Assistant
**Status:** Initial Release Specification

---

## 1. Project Overview

DecisionTrace captures meetings, creates live and post-meeting transcripts,
generates meeting notes and Minutes of Meeting (MoM), and analyses decisions and
commitments. It is an installable desktop assistant built with Tauri and React,
backed by a Python FastAPI service hosted in the cloud.

The initial release operates online. It uses Whisper-compatible speech-to-text,
speaker diarisation, spaCy, Sentence Transformers, NLI, and contextual analysis.
Hybrid local AI and optional external LLM APIs produce summaries and MoM content.
Pydantic validates application and API data.

## 2. Problem Statement

Meeting information is often fragmented across recordings, notes, and memory.
Decisions may be revised, responsibilities may be unclear, and contradictions
may be difficult to identify. DecisionTrace provides a traceable record that
links every finding to transcript segments and timestamps.

## 3. Project Objectives

1. Capture live meeting audio only after explicit user start and consent.
2. Provide live transcription with speaker labels and timestamps.
3. Generate editable meeting notes and a Minutes of Meeting report.
4. Extract decisions, commitments, action items, deadlines, and explicit owners.
5. Preserve evidence and distinguish proposals from approved decisions.
6. Distinguish explicit revisions from potential contradictions.
7. Identify unresolved questions and insufficient context.
8. Support cloud or device-only persistent storage selected per meeting.
9. Protect meeting information with authentication and privacy controls.

## 4. Scope

### 4.1 Initial Release

- Installable Tauri desktop application.
- User-controlled start/stop of meeting capture.
- Live audio capture and streaming for processing.
- Live transcript segments with timestamps and diarisation labels.
- Automatic and editable meeting notes.
- Automatic MoM generation and downloadable reports.
- Decision, commitment, action-item, deadline, and responsibility extraction.
- Decision revision history.
- Potential contradiction detection.
- Unresolved-question detection.
- Source evidence linked to transcript segments and timestamps.
- Cloud or device-only persistent storage selected per meeting.
- Authentication and role-based access.
- HTTPS/WSS transport security.
- Local and optional disclosed external LLM summarisation.

### 4.2 Deferred or Unspecified

- Cross-meeting decision intelligence.
- Video capture or screen recording.
- Automatic task assignment or delivery to external systems.
- Slack, Teams, Zoom, or calendar integrations.
- Offline operation after the initial release.
- Mobile applications.
- Guaranteed speaker identity across devices.

## 5. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Start and stop capture only through explicit user controls. | Must |
| FR-02 | Capture live meeting audio on the desktop. | Must |
| FR-03 | Show a visible recording indicator and require consent controls. | Must |
| FR-04 | Stream capture data to the backend over a WSS channel. | Must |
| FR-05 | Produce live transcription segments with timestamps. | Must |
| FR-06 | Attach speaker diarisation labels to segments. | Must |
| FR-07 | Generate and update meeting notes during and after a meeting. | Must |
| FR-08 | Generate an editable and downloadable MoM. | Must |
| FR-09 | Extract decisions using the canonical finding taxonomy. | Must |
| FR-10 | Extract commitments and action items. | Must |
| FR-11 | Extract deadlines and explicit owners. | Must |
| FR-12 | Preserve decision revisions separately from contradictions. | Must |
| FR-13 | Identify potential contradictions and unresolved statements. | Must |
| FR-14 | Reference every finding to source segments and timestamps where available. | Must |
| FR-15 | Allow report editing and export. | Must |
| FR-16 | Select and confirm cloud or device-only persistent storage before capture starts. | Must |
| FR-17 | Authenticate users and enforce role-based access. | Must |
| FR-18 | Preserve existing `.txt` transcript and annotation compatibility. | Must |
| FR-19 | Disclose and obtain permission before external AI processing. | Must |
| FR-20 | Encrypt meeting data in transit and at rest. | Must |
| FR-21 | Support consent, retention, deletion, and backup controls. | Must |
| FR-22 | Distinguish microphone capture from system-audio capture. | Must |
| FR-23 | Preserve numbered audio chunks and sequence gaps across reconnects. | Must |
| FR-24 | Support a disclosed and permission-based temporary-cloud-processing mode. | Must |
| FR-25 | Represent the starting, recording, processing, completed, failed, and stopped states. | Must |
| FR-26 | Record the meeting owner, role assignments, consent, storage policy, and processing status. | Must |

## 5.1 Audio Capture Requirements

- Microphone audio is an explicit supported capture source.
- System-audio capture is not claimed as implemented in the initial release.
  Platform support and the required consent model must be resolved before
  implementation.
- Audio chunks must carry meeting-relative sequence and source information.
- Temporary microphone or system-audio buffering must be bounded and visible as
  device-local temporary processing.
- Capture permission loss, unavailable devices, decode failures, transport
  failures, and reconnection failures must produce a user-visible error state.
- Interrupted chunks must not be silently treated as continuous speech.
- Reconnection must preserve sequence information and permit replay only within
  approved local limits.
- Cloud-meeting capture recovery must preserve consent and storage controls.
- Device-only capture must not copy recoverable audio or transcripts into cloud
  database, object-storage, backup, or logging systems.

## 5.2 AI Execution Requirements

AI execution must distinguish:

- **Device-local models:** optional models or rules running on the user's
  workstation, where supported.
- **DecisionTrace cloud models:** Whisper-compatible, spaCy, embedding, NLI,
  contextual, or summarisation workloads executed by our cloud backend.
- **External LLM APIs:** third-party model services selected outside
  DecisionTrace's managed cloud execution.

External API processing requires pre-operation disclosure, explicit permission,
provider and purpose information, and a meeting-level consent record. Device-only
meetings may use temporary cloud or external processing only with separate
disclosure and permission, no persistent meeting-content storage, and deletion
of temporary provider and infrastructure copies according to the confirmed
provider capability.

## 6. Canonical Analysis Behaviour

### 6.1 Finding Taxonomy

The existing evaluation taxonomy is mandatory:
`project_objective`, `requirement`, `commitment`, `deadline`,
`deadline_revision`, `budget_information`, `potential_contradiction`,
`pending_action`, `planned_action`, `unresolved_question`, `proposal`,
`feature_proposal`, `technology_proposal`, and `design_proposal`.

Statuses remain: `accepted`, `active`, `proposed`, `pending`, `planned`,
`revised`, `contested`, and `unresolved`.

### 6.2 Revision and Contradiction

An explicit revision replaces or updates an earlier decision or deadline and
must retain both values. A revised decision is not automatically a
contradiction. Conflicting statements without sufficient evidence of replacement
remain potential contradictions.

### 6.3 Evidence

Every finding must include supporting transcript evidence. Evidence must include
segment IDs and timestamps when the meeting provides them. Text files use segment
IDs and have no timestamps unless timestamps are supplied in a compatible format.

### 6.4 Attribution

Known transcript labels or verified diarisation labels may be attached to
segments. Diarisation labels are not proof of real-world identity. Unknown
speaker identities remain unknown. Owners and responsibilities must not be
inferred unless stated or accepted in the conversation.

### 6.5 Suggestions and Decisions

Suggestions, ideas, options, and offers are not approved decisions or firm
commitments. Positive interest is not approval unless the conversation indicates
confirmation. A commitment requires an explicit undertaking.

## 7. Data and Storage Requirements

- `MeetingStoragePolicies.storage_scope` is authoritative for every meeting.
  Cloud or device-only storage is selected and confirmed before capture begins;
  it must not be inferred from a retention or backup setting.
- **Cloud meetings** persist audio, transcript, findings, reports, evidence,
  backups, and meeting metadata in controlled cloud systems according to the
  selected retention policy.
- **Device-only meetings** persist audio, transcripts, findings, reports, and
  temporary processing output on the user's device only. Device-only meetings
  must not persist these categories in PostgreSQL, cloud object storage,
  provider systems, cloud backups, or recoverable application logs.
  In particular, persistent cloud database records are prohibited for
  `raw_transcript`, speakers, transcript segments, findings, evidence,
  meeting reports, and audio artifacts for that meeting.
- Temporary cloud processing for a device-only meeting must be disclosed and
  individually permitted. It must identify the content sent and processing
  purpose.
- Temporary cloud processing must use a non-persistent execution path. It must
  not rely on ordinary PostgreSQL transcript, finding, report, evidence, or
  audio tables followed by deletion.
- Temporary audio, text, findings, provider responses, and provider-side copies
  must be deleted after processing or at the shortest provider-supported deletion
  window. Deletion failure must be reported rather than assumed complete.
- Cloud consent and ownership metadata must not be used to encode recoverable
  meeting content for a device-only meeting.
- The initial release is online and requires backend connectivity.
- Storage policy must be visible before meeting start.
- Retention and deletion controls must cover stored meeting content and backups.

## 7.1 Live Meeting Lifecycle

The meeting processing lifecycle uses these states:

| State | Meaning |
|---|---|
| starting | Authentication, consent, storage policy, and session setup are active. |
| recording | Capture and live processing are active. |
| processing | Capture stopped and final transcription, analysis, or reporting is running. |
| completed | Required processing is complete and available reports/findings are final. |
| failed | Processing cannot continue; the failure category and recovery options are available. |
| stopped | Capture or processing was explicitly stopped before completion. |

Valid transitions are:

- starting -> recording, stopped, or failed
- recording -> processing, stopped, or failed
- processing -> completed, stopped, or failed
- stopped -> processing when authorised, or completed when no processing remains

Failed and completed are terminal lifecycle states. Stopped is a terminal or
pre-processing state as described above and must never be interpreted as an
implicit successful completion.

## 8. Security and Privacy Requirements

| ID | Requirement |
|---|---|
| SEC-01 | Authentication is required for protected resources. |
| SEC-02 | Role-based access controls are required for viewing and reporting. |
| SEC-03 | HTTPS is required for REST traffic and WSS for live events. |
| SEC-04 | Meeting content is encrypted in transit and at rest. |
| SEC-05 | Secrets must use secure, environment-specific secret management. |
| SEC-06 | Backups are encrypted and subject to retention controls. |
| SEC-07 | Recording requires visible consent and indicator behavior. |
| SEC-08 | External AI processing requires disclosure and permission. |
| SEC-09 | Device-only meetings do not persist content in cloud storage. |
| SEC-10 | Temporary cloud processing must be clearly disclosed. |

DecisionTrace must not claim zero data leakage or absolute security.

Consent records distinguish an authenticated application user's consent from
meeting-participant consent or notice. A participant may not have a
DecisionTrace account and must not be assigned an account identity merely for
diarisation or consent. Participant references use only the meeting context
available to the application and must not invent a real-world identity.

## 9. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Pydantic must validate API and application payloads. |
| NFR-02 | Live updates must be delivered through WebSockets. |
| NFR-03 | Transcript and finding processing must remain traceable. |
| NFR-04 | NLP modules must be independently testable. |
| NFR-05 | Existing sample transcripts and ground truth must remain unchanged. |
| NFR-06 | Reports must remain editable after generation. |
| NFR-07 | Processing failures must preserve recoverable recording and transcript data only within the selected storage policy and retention rules. Device-only recovery remains device-local; cloud recovery remains cloud-persisted only for cloud meetings. |
| NFR-08 | The system must communicate uncertainty rather than present predictions as facts. |

## 10. Technology Stack

| Component | Technology |
|---|---|
| Desktop shell | Tauri |
| Desktop UI | React |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| Live communication | WebSockets over WSS |
| Speech-to-text | Whisper-compatible model |
| Speaker analysis | Diarisation and timestamps |
| NLP | spaCy |
| Semantic embeddings | Sentence Transformers |
| Analysis | NLI and contextual rules |
| Summarisation | Hybrid local AI + optional external LLM APIs |
| Validation | Pydantic |
| Deployment | Cloud-hosted backend |

## 11. Acceptance Principles

- The system is not implemented by this documentation update.
- Existing transcripts, annotations, JSON files, and tests must remain intact.
- The database and APIs must support evidence and timestamp traceability.
- Reports must clearly identify AI-generated content and uncertainty.
- External-provider use must be optional and controlled.

---

**End of Requirements Specification — Version 2.0**
