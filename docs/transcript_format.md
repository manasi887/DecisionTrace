# DecisionTrace — Transcript Input Format

**Version:** 1.0  
**Status:** Initial Specification

## 1. Purpose

This document defines the accepted transcript formats for DecisionTrace.

The system must support both labelled and unlabelled text transcripts. Each uploaded transcript represents one independent conversation.

## 2. Supported File Format

- File extension: `.txt`
- Encoding: UTF-8
- Multiple conversations can be uploaded separately.
- Each file is analysed independently.
- Empty or invalid files must be rejected with an appropriate error message.

## 3. Labelled Transcript Format

A labelled transcript contains speaker identifiers before their respective statements.

### 3.1 Standard Format

Each speaker's statement should follow this structure:

`Speaker Name: Conversation text`

### 3.2 Example

```text
Manager: We need to complete the dashboard by Monday.

Developer: The frontend development is almost complete.

Manager: Can we finish the integration by Monday?

Developer: We need two additional days.

Manager: Okay, let's move the deadline to Wednesday.

Developer: I will complete the integration by Wednesday.
```

### 3.3 Expected System Behaviour

The system should:

- Identify the available speaker labels.
- Associate statements with their respective speakers.
- Divide the transcript into individual segments.
- Preserve the original statement text.
- Maintain the chronological order of statements.
- Extract decisions, commitments and deadlines.
- Identify changes and potential contradictions.

### 3.4 Speaker Representation

Each recognised speaker should have:

- Speaker ID
- Speaker label
- Identity-known status

Example:

| Speaker ID | Speaker Label | Identity Known |
|---|---|---|
| SPK-001 | Manager | Yes |
| SPK-002 | Developer | Yes |

Speaker labels are identifiers from the transcript. They are not independently verified real-world identities.

## 4. Unlabelled Transcript Format

An unlabelled transcript contains conversation text without explicit speaker identifiers.

### 4.1 Standard Format

The transcript may contain:

- Individual lines of text.
- Paragraphs separated by blank lines.
- Multiple statements without speaker labels.

### 4.2 Example

```text
We need to complete the dashboard by Monday.

The frontend development is almost complete.

Can we finish the integration by Monday?

We need two additional days.

Okay, let's move the deadline to Wednesday.

I will complete the integration by Wednesday.
```

### 4.3 Expected System Behaviour

The system should:

- Divide the text into individual segments.
- Assign sequential segment IDs.
- Preserve the original text.
- Maintain the original order.
- Extract decisions, commitments and deadlines.
- Analyse revisions and potential contradictions.
- Avoid inventing speaker identities.

### 4.4 Segment Representation

| Segment ID | Speaker | Identity Known |
|---|---|---|
| SEG-001 | Unknown | No |
| SEG-002 | Unknown | No |
| SEG-003 | Unknown | No |
| SEG-004 | Unknown | No |

The system must not assume that every consecutive segment belongs to a different speaker.

## 5. Internal Transcript Representation

Regardless of the uploaded format, the system should convert the transcript into a common internal representation.

Each segment should contain:

| Field | Description |
|---|---|
| segment_id | Unique segment identifier |
| conversation_id | Associated conversation |
| segment_index | Original position in the transcript |
| speaker_id | Speaker reference, nullable |
| speaker_label | Original speaker label, if available |
| text | Original statement |
| start_offset | Starting character position |
| end_offset | Ending character position |

Character offsets will help the system locate and highlight evidence in the original transcript.

## 6. Parsing Rules

1. Preserve the original transcript.
2. Do not change the meaning of statements during preprocessing.
3. Remove unnecessary whitespace only where safe.
4. Preserve chronological order.
5. Assign unique segment IDs.
6. Use existing speaker labels whenever available.
7. For unlabelled transcripts, keep speaker information unknown.
8. Do not merge statements from different speakers.
9. Do not automatically interpret every sentence as a decision or commitment.
10. Preserve enough source information to locate every extracted finding.

## 7. Error Handling

The system should handle:

- Empty transcripts.
- Unsupported file extensions.
- Invalid text encoding.
- Missing speaker labels.
- Malformed speaker-label patterns.
- Very long transcripts.
- Transcripts containing only general discussion without decisions.

## 8. Important Limitations

- Plain text cannot reliably establish a person's real identity.
- Unlabelled transcripts do not provide reliable speaker attribution.
- Automatic audio-based speaker diarisation is outside the MVP.
- The system must not infer missing conversation context.
- Ambiguous statements should be marked uncertain rather than treated as confirmed facts.

## 9. Expected Output

Both input formats must produce a common structured transcript representation that can be passed to subsequent NLP processing modules.

This representation will be used for:

1. Decision extraction.
2. Commitment extraction.
3. Deadline identification.
4. Revision detection.
5. Contradiction analysis.
6. Evidence linking.

---

**End of Transcript Input Format — Version 1.0**