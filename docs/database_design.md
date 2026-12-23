# DecisionTrace — Database Design

**Version:** 2.0
**Database:** PostgreSQL
**Status:** Initial Database Specification

## 1. Introduction

The database stores meeting metadata, consent and storage policy, users and
roles, timestamped transcript segments, diarisation labels, extracted findings,
evidence, decision history, and editable meeting reports.

The existing conversation and transcript model remains compatible with the Phase
1 text transcripts and evaluation ground truth.

## 2. Database Tables

### Table 1: Conversations

Stores uploaded transcripts and live meetings.

| Column | Data Type | Description |
|---|---|---|
| conversation_id | UUID | Primary key |
| owner_user_id | UUID | Foreign key; required meeting owner |
| title | VARCHAR(255) | Meeting or transcript title |
| input_type | VARCHAR(30) | Labelled, unlabelled, or live_audio |
| original_filename | VARCHAR(255) | Nullable uploaded filename |
| raw_transcript | TEXT | Original transcript content when available |
| processing_status | VARCHAR(20) | starting, recording, processing, completed, failed, or stopped |
| created_at | TIMESTAMP | Creation time |
| ended_at | TIMESTAMP | Nullable meeting end time |

`owner_user_id` references `Users.user_id` and is immutable after meeting
creation except through an explicit ownership-transfer operation.

Cloud meetings may contain content. Device-only meetings must not contain
audio, transcripts, findings, reports, recoverable processing text, or temporary
processing output in PostgreSQL, object storage, backups, or provider records.
Only non-content ownership and policy metadata may exist in the cloud for a
device-only meeting. `raw_transcript` must remain NULL or empty for device-only
meetings.

### Table 2: Speakers

Stores known transcript labels and diarisation labels.

| Column | Data Type | Description |
|---|---|---|
| speaker_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| speaker_label | VARCHAR(100) | Transcript or diarisation label |
| identity_known | BOOLEAN | Whether a real identity is established |
| user_id | UUID | Nullable confirmed account identity |

Add a composite unique constraint `(speaker_id, conversation_id)` so speaker
references cannot cross meeting boundaries.

A transcript label or diarisation label is not proof of real-world identity.

### Table 3: Transcript Segments

Stores timestamped transcript statements.

| Column | Data Type | Description |
|---|---|---|
| segment_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| speaker_id | UUID | Nullable foreign key |
| segment_index | INTEGER | Original sequence number |
| text | TEXT | Original or final transcribed statement |
| start_offset | INTEGER | Nullable character offset for text transcripts |
| end_offset | INTEGER | Nullable character offset for text transcripts |
| start_time_ms | INTEGER | Nullable source start timestamp |
| end_time_ms | INTEGER | Nullable source end timestamp |
| transcript_kind | VARCHAR(20) | Partial, final, or imported |

Add a composite unique constraint `(segment_id, conversation_id)`.

Every finding should reference the most direct source segment and timestamps
when available.

### Table 4: Findings

Stores extracted findings.

| Column | Data Type | Description |
|---|---|---|
| finding_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| finding_type | VARCHAR(30) | Canonical finding type |
| description | TEXT | Extracted information |
| status | VARCHAR(30) | Canonical current finding status |
| confidence | FLOAT | Nullable model confidence |
| responsible_user_id | UUID | Nullable confirmed assigned user |
| attributes | JSONB | Dates, values, assignees and revision details |
| created_at | TIMESTAMP | Finding creation time |

Add a composite unique constraint `(finding_id, conversation_id)`.

The `attributes` field stores category-specific structured information without
changing the database relationship model.

### Table 5: Evidence

Connects findings to source transcript segments.

| Column | Data Type | Description |
|---|---|---|
| evidence_id | UUID | Primary key |
| conversation_id | UUID | Foreign key; must equal the finding and segment conversation |
| finding_id | UUID | Foreign key |
| segment_id | UUID | Foreign key |
| evidence_role | VARCHAR(30) | Supporting, conflicting or revision |
| start_time_ms | INTEGER | Nullable evidence start |
| end_time_ms | INTEGER | Nullable evidence end |
| explanation | TEXT | Why this segment supports the finding |

Evidence must reference a finding and segment in the same conversation. Use
composite foreign keys:
`(finding_id, conversation_id) -> Findings(finding_id, conversation_id)` and
`(segment_id, conversation_id) -> TranscriptSegments(segment_id, conversation_id)`.

### Table 6: Decision Events

Stores chronological decision and revision history.

| Column | Data Type | Description |
|---|---|---|
| event_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| finding_id | UUID | Associated finding |
| event_type | VARCHAR(30) | Created, revised, accepted or superseded |
| previous_value | TEXT | Previous value |
| new_value | TEXT | Updated value |
| segment_id | UUID | Segment responsible for the event |
| event_order | INTEGER | Chronological event sequence |

Use `(finding_id, conversation_id) -> Findings(finding_id, conversation_id)` and
`(segment_id, conversation_id) -> TranscriptSegments(segment_id, conversation_id)`
for event evidence integrity.

## 3. Additional Initial Tables

The following tables support the desktop meeting architecture.

### Table 7: Users

| Column | Data Type | Description |
|---|---|---|
| user_id | UUID | Primary key |
| email | VARCHAR(255) | Account identifier |
| display_name | VARCHAR(100) | Optional display name |
| is_active | BOOLEAN | Account status |

### Table 8: Roles

| Column | Data Type | Description |
|---|---|---|
| role_id | UUID | Primary key |
| role_name | VARCHAR(50) | Viewer, editor or administrator |
| permissions | JSONB | Role permission set |

### Table 9: Meeting Participants

| Column | Data Type | Description |
|---|---|---|
| participant_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| user_id | UUID | Nullable account identity |
| speaker_id | UUID | Nullable diarisation or transcript label |
| participant_role | VARCHAR(30) | Host, presenter, attendee, or guest |

`participant_role` describes meeting participation only. It is separate from
application RBAC roles stored in `Roles` and `UserRoleAssignments`.

### Table 10: Meeting Reports

| Column | Data Type | Description |
|---|---|---|
| report_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| report_type | VARCHAR(30) | Meeting notes or MoM |
| content | JSONB | Editable report sections |
| generated_by | VARCHAR(30) | Local, external, rule, or hybrid |
| source_disclosed | BOOLEAN | External AI use was disclosed |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last edit time |

### Table 11: Retention Policies

| Column | Data Type | Description |
|---|---|---|
| policy_id | UUID | Primary key |
| retention_days | INTEGER | Nullable retention period |
| delete_at | TIMESTAMP | Nullable scheduled deletion |
| backup_enabled | BOOLEAN | Encrypted backup is permitted |

Retention policies are reusable settings. They do not determine storage scope;
that authority is `MeetingStoragePolicies.storage_scope`. Cloud backups and
delete timing are permitted only when the linked meeting is `cloud`. Device-only
retention and deletion are enforced through device-local metadata and storage.

### Table 12: User Role Assignments

Stores role assignments separately from meeting participation.

| Column | Data Type | Description |
|---|---|---|
| assignment_id | UUID | Primary key |
| user_id | UUID | Foreign key to Users |
| role_id | UUID | Foreign key to Roles |
| conversation_id | UUID | Nullable meeting scope; null is organisation scope |
| granted_by_user_id | UUID | Foreign key; user that granted the role |
| granted_at | TIMESTAMP | Assignment time |
| revoked_at | TIMESTAMP | Nullable revocation time |

The combination of `user_id`, `role_id`, `conversation_id`, and active status
must be unique. Meeting access must require an active assignment or explicit
meeting ownership.

### Table 13: Consent Records

Stores explicit consent events without adding raw meeting content.

| Column | Data Type | Description |
|---|---|---|
| consent_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| authenticated_user_id | UUID | Nullable foreign key; authenticated application user consenting |
| participant_reference | VARCHAR(100) | Nullable meeting-participant label or reference |
| consent_type | VARCHAR(40) | Recording, external_ai, or temporary_cloud_processing |
| disclosed_text_version | VARCHAR(50) | Disclosure text or policy version |
| permission_granted | BOOLEAN | Whether permission was granted |
| granted_at | TIMESTAMP | Consent time |
| revoked_at | TIMESTAMP | Nullable consent revocation time |
| expires_at | TIMESTAMP | Nullable consent expiry |

`authenticated_user_id` records consent by the signed-in application user.
`participant_reference` records participant consent or notice using a transient
meeting label only; it must be nullable and must not require or imply a
DecisionTrace account or real-world identity.

Consent for recording, external AI, and temporary cloud processing must be
separate. Revoking future permission must not erase the audit record or invent
permission retroactively.

### Table 14: Meeting Storage Policies

Stores the meeting-specific persistent and temporary-processing policy.

| Column | Data Type | Description |
|---|---|---|
| policy_id | UUID | Primary key |
| conversation_id | UUID | Foreign key with unique constraint |
| storage_scope | VARCHAR(20) | cloud or device_only |
| cloud_persistence_allowed | BOOLEAN | Whether recoverable meeting content may persist in cloud |
| temporary_cloud_processing_allowed | BOOLEAN | Whether disclosed temporary processing is permitted |
| external_ai_allowed | BOOLEAN | Whether external provider processing is permitted |
| retention_policy_id | UUID | Foreign key to Retention Policies |
| backup_allowed | BOOLEAN | Whether cloud backup is permitted |
| updated_at | TIMESTAMP | Latest policy change |

This table is authoritative for `storage_scope`. `Conversations`,
`RetentionPolicies`, `CloudAudioArtifacts`, and processing records must not
maintain an independent meeting storage-scope field.

For `device_only`, `cloud_persistence_allowed` and `backup_allowed` must remain
false. `temporary_cloud_processing_allowed` may be true only with active
recording and temporary-processing consent. `external_ai_allowed` may be true
only for separately disclosed, permitted, non-persistent temporary provider
processing and must not enable provider persistence or a cloud backup.

### Table 15: Processing States

Stores both the current state and processing transition history.

| Column | Data Type | Description |
|---|---|---|
| processing_event_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| processing_status | VARCHAR(20) | starting, recording, processing, completed, failed, or stopped |
| previous_status | VARCHAR(20) | Nullable preceding state |
| reason_code | VARCHAR(50) | Nullable failure or stop reason |
| started_at | TIMESTAMP | State entry time |
| ended_at | TIMESTAMP | Nullable state exit time |
| retryable | BOOLEAN | Whether recovery can be attempted |

The current status is a denormalised value in Conversations for efficient reads;
Processing States records the ordered transition history.

### Table 16: Temporary Processing Records

Records cloud processing without storing recoverable meeting content.

| Column | Data Type | Description |
|---|---|---|
| temporary_processing_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| execution_location | VARCHAR(30) | device, decisiontrace_cloud, or external_llm |
| provider_name | VARCHAR(100) | Nullable external provider |
| purpose | VARCHAR(100) | Processing purpose |
| content_categories | JSONB | Categories sent, no raw content |
| consent_id | UUID | Foreign key to Consent Records |
| deletion_status | VARCHAR(30) | pending, deleted, provider_deletion_limited, or failed |
| completed_at | TIMESTAMP | Processing completion |
| deleted_at | TIMESTAMP | Nullable deletion confirmation |

No raw audio, transcript text, findings, reports, or provider response bodies
belong in this table. Provider-side content is excluded after deletion or must
remain an unresolved `provider_deletion_limited` status, never as a successful
cloud-persistence result.

Temporary processing must use a non-persistent execution path. It must not
first write ordinary PostgreSQL transcript, finding, report, or artifact tables
and then delete them. Ephemeral in-memory or provider non-persistent execution
is separate from persistent database storage and is permitted only for the
selected and consented scope.

### Table 17: Cloud Audio Artifacts

Stores object-storage metadata only when cloud persistence is allowed.

| Column | Data Type | Description |
|---|---|---|
| artifact_id | UUID | Primary key |
| conversation_id | UUID | Foreign key |
| object_key | VARCHAR(500) | Encrypted cloud object key |
| media_type | VARCHAR(100) | Audio MIME type |
| source | VARCHAR(30) | microphone or system_audio |
| retention_policy_id | UUID | Foreign key to Retention Policies |
| created_at | TIMESTAMP | Upload time |

This table and all object-storage writes must be rejected if the authoritative
`MeetingStoragePolicies.storage_scope` is `device_only`.

System-audio support is not assumed by this table; `system_audio` metadata may
exist only after that platform capability is implemented and consented.

## 4. Database Relationships

Foreign-key constraints:

1. `Conversations.owner_user_id` → `Users.user_id`; required and ownership
   transfer is explicit.
2. `MeetingParticipants.conversation_id` → `Conversations.conversation_id`.
3. `MeetingParticipants.user_id` → `Users.user_id` when the participant is
   an account holder.
4. `UserRoleAssignments.user_id` → `Users.user_id`.
5. `UserRoleAssignments.role_id` → `Roles.role_id`.
6. `UserRoleAssignments.conversation_id` → `Conversations.conversation_id`;
   nullable for organisation-wide assignments.
7. `ConsentRecords.conversation_id` and `.authenticated_user_id` reference their
   meeting and authenticated consenting account when present.
   `participant_reference` is not a foreign key and does not imply account identity.
8. `MeetingStoragePolicies.conversation_id` references one unique conversation
   policy.
9. `RetentionPolicies` are reusable and selected by
   `MeetingStoragePolicies.retention_policy_id`; they have no conversation or
   storage-scope column.
10. `TranscriptSegments.conversation_id` references its conversation and its
    optional `(speaker_id, conversation_id)` tuple references
    `Speakers(speaker_id, conversation_id)` through an explicit composite foreign
    key.
11. `Findings.conversation_id` references its conversation.
12. `TranscriptSegments(segment_id, conversation_id)` and
    `Findings(finding_id, conversation_id)` are composite unique keys.
13. `Evidence.conversation_id` references the conversation and uses composite
    foreign keys for both `(finding_id, conversation_id)` and
    `(segment_id, conversation_id)`.
14. `DecisionEvents.conversation_id` uses the same composite finding and segment
    foreign-key pattern and rejects cross-conversation references.
15. `MeetingReports.conversation_id` references its meeting.
16. `ProcessingStates.conversation_id` references its meeting.
17. `CloudAudioArtifacts.conversation_id` and `.retention_policy_id` reference
    the meeting and a policy that permits cloud storage.
18. `TemporaryProcessingRecords.conversation_id` and `.consent_id` reference the
    meeting and required permission record. Use the composite foreign key
    `(consent_id, conversation_id) -> ConsentRecords(consent_id, conversation_id)`
    and a composite unique constraint `(consent_id, conversation_id)` on
    `ConsentRecords` to ensure the consent belongs to the same conversation.

Ownership constraints:

- A meeting is owned by exactly one `Users` row.
- Meeting owners require owner or administrator authority for deletion and
  storage-policy changes.
- Meeting participants are not owners unless `owner_user_id` confirms them.
- Role assignments do not override meeting ownership constraints.
- A device-only meeting cannot create cloud audio, report, transcript, finding,
  backup, or provider-content rows.

## 5. Relationship Diagram

```text
USERS ----< MEETING_PARTICIPANTS >---- CONVERSATIONS
  |                                        |
ROLES                       +-------------+--------------+
                            |             |              |
                        SPEAKERS      SEGMENTS       FINDINGS
                                          |              |
                                          +-- EVIDENCE   |
                                                         |
                                                   DECISION_EVENTS

CONVERSATIONS ---- MEETING_REPORTS
CONVERSATIONS ---- MEETING_STORAGE_POLICIES
                         |
                         +---- RETENTION_POLICIES
CONVERSATIONS ---- CONSENT_RECORDS
CONVERSATIONS ---- PROCESSING_STATES
CONVERSATIONS ---- TEMPORARY_PROCESSING_RECORDS
CONVERSATIONS ---- CLOUD_AUDIO_ARTIFACTS
USERS ----< USER_ROLE_ASSIGNMENTS >---- ROLES
```

## 6. Important Database Rules

1. Every conversation must have a unique conversation ID.
2. Every transcript segment must belong to one conversation.
3. Live timestamps must be retained where available.
4. Speaker information must be optional.
5. Every finding must belong to one conversation.
6. Evidence must reference valid findings and transcript segments.
7. Evidence and its finding must belong to the same conversation.
8. Decision events must preserve chronological changes.
9. Original transcript content must remain available for evidence verification.
10. For cloud meetings, original transcript content must remain available for
    evidence verification.
11. Device-only meetings must not create persistent cloud records for raw or
    processed meeting content, including `raw_transcript`, speakers,
    transcript segments, findings, evidence, reports, meeting reports, audio
    artifacts, or recoverable processing text.
12. `Conversations.raw_transcript` must remain NULL or empty for device-only
    meetings.
13. Temporary cloud processing must be disclosed and uses a non-persistent
    execution path; ordinary database rows must not be used as a temporary
    staging area.
14. Encrypted backups are required where cloud backup is enabled.
15. Retention and deletion rules must be enforceable.
16. A speaker label must not be promoted to real-world identity without evidence.
17. Meeting ownership is required and must point to an active or recoverable user record.
18. Role assignment revocation must not remove historical consent or evidence records.
19. MeetingStoragePolicies is the only authoritative source of meeting storage scope.

## 7. Finding Types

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

## 8. Finding Statuses

The `status` field must use the canonical evaluation taxonomy:

- `accepted`
- `active`
- `proposed`
- `pending`
- `planned`
- `revised`
- `contested`
- `unresolved`

An explicit revision is not automatically a potential contradiction.

## 9. Database Technology

PostgreSQL remains the database. It supports UUID identifiers, JSONB attributes,
foreign-key relationships, transactions, and indexes. Application encryption,
TLS, secret management, retention automation, and backup encryption are required
at the platform and infrastructure level.

---

**End of Database Design — Version 2.0**
