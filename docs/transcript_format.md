# DecisionTrace — Transcript and Live Segment Format

**Version:** 2.0
**Status:** Initial Specification

## 1. Purpose

This document defines text transcript compatibility and live timestamped meeting
segment formats. It preserves the existing `.txt` sample transcript format while
adding live speech, timestamps, and diarisation data.

## 2. Supported Inputs

- UTF-8 `.txt` transcripts for labelled or unlabelled conversations.
- Live audio produces timestamped final and partial transcript segments.
- A Whisper-compatible model performs speech-to-text.
- Speaker diarisation adds labels and timestamps.
- The system does not need to require platform-specific diarisation identities.

## 3. Labelled Text Transcript Format

Each labelled statement may use:

```text
Speaker Name: Conversation text
```

Example:

```text
Manager: We need to complete the dashboard by Monday.
Developer: I will complete the integration by Wednesday.
```

The speaker label is a source label, not proof of an independently verified
identity. The system preserves sequential segments and original text.

## 4. Unlabelled Text Transcript Format

```text
We need to develop a new system.

We should discuss responsibilities at the next meeting.
```

The system assigns segment IDs and retains speaker state as unknown. It must not
infer changes of speaker from line breaks or assume identity.

## 5. Live Segment Representation

Each live or recorded meeting segment should use:

| Field | Type | Description |
|---|---|---|
| segment_id | UUID or stable string | Unique segment identifier |
| conversation_id | UUID | Associated meeting |
| segment_index | Integer | Chronological segment position |
| speaker_id | UUID, nullable | Diarisation or known speaker reference |
| speaker_label | String, nullable | Temporary or source label |
| identity_known | Boolean | Whether a real identity is established |
| text | String | Transcript text |
| segment_kind | String | partial or final |
| start_time_ms | Integer | Meeting-relative start time |
| end_time_ms | Integer | Meeting-relative end time |
| start_offset | Integer, nullable | Text-source start character |
| end_offset | Integer, nullable | Text-source end character |

For imported text transcripts, timestamps are unknown unless separately
supplied. Segment IDs are required; offsets are optional for live audio.

## 6. Live Transcript Rules

1. Capture begins only after explicit user start and consent.
2. Partial segments may be replaced or extended by final segments.
3. Final segments become the stable evidence record.
4. Every segment keeps meeting-relative timestamps.
5. Speaker labels may be provisional until diarisation stabilises.
6. The UI must distinguish interim and final transcript text.
7. Never infer real-world identity from a provisional diarisation label.
8. Preserve original text as far as the transcription pipeline permits.

## 7. Text Transcript Rules

1. Preserve original statement text.
2. Assign unique segment IDs.
3. Preserve chronological order.
4. Use existing labels only when explicitly present.
5. Keep unknown speaker identities unknown.
6. Do not merge statements from different source speakers.
7. Do not turn suggestions into decisions or commitments.
8. Preserve enough text to locate evidence.

## 8. Evidence Representation

Every finding should contain:

- Finding ID.
- Canonical finding type.
- Canonical status.
- One or more evidence segment IDs.
- Source timestamps where available.
- Optional source character offsets for text transcripts.
- A concise evidence explanation.

Example:

```json
{
  "segment_id": "SEG-001",
  "speaker_label": "Speaker 1",
  "identity_known": false,
  "text": "We should move the review to Friday.",
  "start_time_ms": 125400,
  "end_time_ms": 128900
}
```

The example label is illustrative. It does not establish a person’s identity.

## 9. Canonical Findings

Finding types and statuses must match the evaluation dataset taxonomy:

- Types: `project_objective`, `requirement`, `commitment`, `deadline`,
  `deadline_revision`, `budget_information`, `potential_contradiction`,
  `pending_action`, `planned_action`, `unresolved_question`, `proposal`,
  `feature_proposal`, `technology_proposal`, and `design_proposal`.
- Statuses: `accepted`, `active`, `proposed`, `pending`, `planned`, `revised`,
  `contested`, and `unresolved`.

Aliases and human-readable labels must not replace canonical values.

## 10. Parsing and Validation

- FastAPI and Pydantic validate segment and finding payloads.
- Empty live segments should not become evidence.
- Unsupported or malformed text encodings should produce a clear error.
- Missing speaker labels must remain unknown.
- Missing timestamps must remain unknown, not zero or invented.
- Very long meetings must preserve segment ordering.
- Invalid evidence references must be rejected or reported.

## 11. Important Limitations

- Text transcripts cannot prove speaker identity or audio timing.
- Diarisation is probabilistic and may merge or split speakers.
- Meeting timestamps are relative unless a source supplies absolute time.
- Whisper-compatible transcription may contain errors or omissions.
- Ambiguous statements must remain uncertain.
- AI evidence must not add names, decisions, owners, or commitments absent from
  the source.

## 12. Compatibility

The existing six sample transcripts must remain unchanged. Existing segment
IDs and JSON ground truth remain valid for text evaluation. Live meetings may
add timestamps and diarisation fields while preserving the same finding and
evidence principles.

---

**End of Transcript and Live Segment Format — Version 2.0**
