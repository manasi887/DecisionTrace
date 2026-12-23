# DecisionTrace — Database Design

**Version:** 1.0  
**Database:** PostgreSQL  
**Status:** Initial Database Specification

## 1. Introduction

The DecisionTrace database will store uploaded conversations, transcript segments, speaker information, extracted findings, supporting evidence, and decision revision history.

The database is designed to support independent conversation analysis while maintaining relationships between extracted information and its original transcript.

## 2. Database Tables

The initial database will contain six main tables.

### Table 1: Conversations

Stores information about each uploaded conversation.

| Column | Data Type | Description |
|---|---|---|
| conversation_id | UUID | Primary key |
| title | VARCHAR(255) | Conversation title |
| input_type | VARCHAR(20) | Labelled or unlabelled |
| original_filename | VARCHAR(255) | Uploaded filename |
| raw_transcript | TEXT | Original transcript content |
| status | VARCHAR(30) | Processing status |
| created_at | TIMESTAMP | Upload date and time |

### Table 2: Speakers

Stores speaker information when labels are available.

| Column | Data Type | Description |
|---|---|---|
| speaker_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| speaker_label | VARCHAR(100) | Speaker name or label |
| identity_known | BOOLEAN | Whether a speaker label is available |

For unlabelled transcripts, speaker information will remain unknown.

### Table 3: Transcript Segments

Stores individual statements extracted from the original transcript.

| Column | Data Type | Description |
|---|---|---|
| segment_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| speaker_id | UUID | Nullable foreign key |
| segment_index | INTEGER | Original sequence number |
| text | TEXT | Original statement |
| start_offset | INTEGER | Starting character position |
| end_offset | INTEGER | Ending character position |

Character offsets allow the system to locate and highlight the original statement.

### Table 4: Findings

Stores information extracted by the NLP processing system.

| Column | Data Type | Description |
|---|---|---|
| finding_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| finding_type | VARCHAR(30) | Decision, commitment, deadline, contradiction, question |
| description | TEXT | Extracted information |
| status | VARCHAR(30) | Current finding status |
| confidence | FLOAT | Model confidence score |
| attributes | JSONB | Structured information such as dates, assignees and decision values |
| created_at | TIMESTAMP | Finding creation time |

The `attributes` field allows different finding types to store relevant structured information without requiring a separate table for every category.

### Table 5: Evidence

Connects extracted findings to their original transcript segments.

| Column | Data Type | Description |
|---|---|---|
| evidence_id | UUID | Primary key |
| finding_id | UUID | Foreign key |
| segment_id | UUID | Foreign key |
| evidence_role | VARCHAR(30) | Supporting, conflicting or revision |
| explanation | TEXT | Why this segment supports the finding |

Every important finding should have supporting transcript evidence.

### Table 6: Decision Events

Stores the chronological history of decisions and their changes.

| Column | Data Type | Description |
|---|---|---|
| event_id | UUID | Primary key |
| finding_id | UUID | Associated finding |
| event_type | VARCHAR(30) | Created, revised, accepted or superseded |
| previous_value | TEXT | Previous decision value |
| new_value | TEXT | Updated decision value |
| segment_id | UUID | Transcript segment responsible for the event |
| event_order | INTEGER | Chronological event sequence |

This table allows DecisionTrace to maintain a history instead of simply displaying the latest decision.

## 3. Database Relationships

The following relationships will be maintained:

1. One conversation can contain multiple speakers.
2. One conversation can contain multiple transcript segments.
3. One conversation can contain multiple findings.
4. One speaker can be associated with multiple transcript segments.
5. One finding can have multiple evidence records.
6. One transcript segment can support multiple findings.
7. One finding can have multiple decision events.

## 4. Relationship Diagram

```text
                 CONVERSATIONS
                       |
          +------------+------------+
          |            |            |
          |            |            |
       SPEAKERS     SEGMENTS      FINDINGS
          |            |            |
          |            |       +----+------+
          |            |       |           |
          +------------+    EVIDENCE  DECISION_EVENTS
                       |       |           |
                       +-------+-----------+
```

The diagram represents the main relationships. Evidence connects findings to transcript segments.

## 5. Important Database Rules

1. Every conversation must have a unique conversation ID.
2. Every transcript segment must belong to one conversation.
3. Speaker information must be optional.
4. Every finding must belong to one conversation.
5. Evidence must reference valid findings and transcript segments.
6. Evidence and its finding must belong to the same conversation.
7. Decision events must preserve the chronological history of changes.
8. Original transcript content must remain available for evidence verification.
9. Each conversation must be analysed independently.

## 6. Finding Types

The `finding_type` field must use the canonical evaluation taxonomy:

- `project_objective`
- `requirement`
- `commitment`
- `deadline`
- `deadline_revision`
- `budget_information`
- `potential_contradiction`
- `pending_action`
- `planned_action`
- `unresolved_question`
- `proposal`
- `feature_proposal`
- `technology_proposal`
- `design_proposal`

## 7. Finding Statuses

The `status` field must use the canonical evaluation taxonomy:

- `accepted`
- `active`
- `proposed`
- `pending`
- `planned`
- `revised`
- `contested`
- `unresolved`

The system must distinguish between the type of a finding and its current status.

For example, a deadline revision can have the status `revised`, while a question
can have the status `unresolved`.

## 8. Database Technology

**PostgreSQL** will be used because it supports:

- Relational data management.
- Foreign key relationships.
- UUID identifiers.
- JSONB structured data.
- Transactions and data integrity.
- Efficient querying and indexing.

## 9. Future Considerations

The following improvements can be considered after the initial implementation:

- User management and authentication.
- Multi-user conversation ownership.
- Database indexing for large datasets.
- Advanced conversation search.
- Long-term decision history.
- Cloud storage integration.

---

**End of Database Design — Version 1.0**