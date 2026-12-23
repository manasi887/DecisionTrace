# DecisionTrace

DecisionTrace is an AI-powered desktop meeting assistant for recording,
transcribing, analysing, and documenting meetings.

The initial release is a user-controlled, installable desktop application that
captures meeting audio, provides live transcription and speaker labels,
generates meeting notes and Minutes of Meeting (MoM), and extracts decisions,
commitments, action items, deadlines, revisions, contradictions, unresolved
questions, and supporting evidence.

## Architecture

- Desktop: Tauri + React
- Backend: Python + FastAPI
- Database: PostgreSQL
- Communication: HTTPS and WebSockets
- Speech-to-text: Whisper-compatible model
- Speaker diarisation: timestamped speaker labels
- NLP: spaCy and Sentence Transformers
- Consistency analysis: NLI and contextual analysis
- Summarisation and MoM: hybrid local AI with optional disclosed external LLM APIs
- Validation: Pydantic
- Deployment: cloud-hosted backend

The desktop application communicates with a cloud-hosted FastAPI backend during
online operation. The agreed MVP is not feature-implemented yet.

## Core Features

- User-controlled meeting start, stop, and live audio capture.
- Live transcription with timestamps and speaker labels.
- Automatic meeting notes and editable, downloadable MoM reports.
- Extraction of decisions, commitments, action items, deadlines, and owners.
- Detection of explicit decision revisions separately from potential contradictions.
- Identification of unresolved questions and supporting transcript evidence.
- Preservation of source evidence and timestamps where available.
- Cloud or device-only persistent storage selected for each meeting.
- Authentication and role-based access controls.
- Recording consent and visible recording indicators.

## Storage and Privacy

Each meeting may use cloud persistent storage or device-only storage. Device-only
storage must not persist meeting content in cloud storage. Temporary cloud
processing is allowed only where it is disclosed and required for a selected
operation.

External AI services are used only with appropriate disclosure and user
permission. All meeting data is protected with HTTPS/WSS, encryption in transit
and at rest, retention controls, secure secrets management, and encrypted
backups.

These controls reduce risk but do not provide a claim of zero data leakage or
absolute security.

## Evidence Principles

Every finding uses the canonical Phase 1 finding taxonomy and status taxonomy.
Source statements must be retained as evidence. When timestamps are available,
they must accompany the evidence.

DecisionTrace must:

- Never invent speakers, owners, decisions, or commitments.
- Distinguish suggestions from approved decisions.
- Treat an explicit revision as a revision, not automatically as a contradiction.
- Keep conflicting statements unresolved until the evidence establishes otherwise.
- Preserve unknown identities as unknown.

## Existing Evaluation Assets

The existing dataset is retained:

- Six sample transcripts in `datasets/sample_transcripts/`
- Six matching annotation documents
- Six JSON ground-truth files
- Evaluation taxonomy documentation
- Automated ground-truth validation tests

These assets remain evidence and regression baselines for future implementation.

## Documentation

- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Database design](docs/database_design.md)
- [Transcript format](docs/transcript_format.md)
- [Evaluation dataset](datasets/evaluation/README.md)
