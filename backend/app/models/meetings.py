from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Float,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as SQLAlchemyUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from backend.app.models.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

    __table_args__ = (
        CheckConstraint(
            "input_type IN ('labelled', 'unlabelled', 'live_audio')",
            name="ck_conversations_input_type",
        ),
        CheckConstraint(
            "processing_status IN ('starting', 'recording', 'processing', "
            "'completed', 'failed', 'stopped')",
            name="ck_conversations_processing_status",
        ),
        Index("ix_conversations_owner_user_id", "owner_user_id"),
        Index("ix_conversations_processing_status", "processing_status"),
    )

    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    owner_user_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    input_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    original_filename: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    raw_transcript: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    processing_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="starting",
        server_default="starting",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    owner: Mapped["User"] = relationship(
        "User",
        foreign_keys=[owner_user_id],
        back_populates="owned_conversations",
    )
    speakers: Mapped[list["Speaker"]] = relationship(
        "Speaker",
        foreign_keys="Speaker.conversation_id",
        back_populates="conversation",
    )
    meeting_participants: Mapped[list["MeetingParticipant"]] = relationship(
        "MeetingParticipant",
        foreign_keys="MeetingParticipant.conversation_id",
        back_populates="conversation",
    )
    transcript_segments: Mapped[list["TranscriptSegment"]] = relationship(
        "TranscriptSegment",
        foreign_keys="TranscriptSegment.conversation_id",
        back_populates="conversation",
    )
    findings: Mapped[list["Finding"]] = relationship(
        "Finding",
        foreign_keys="Finding.conversation_id",
        back_populates="conversation",
    )
    evidence: Mapped[list["Evidence"]] = relationship(
        "Evidence",
        foreign_keys="Evidence.conversation_id",
        back_populates="conversation",
    )
    decision_events: Mapped[list["DecisionEvent"]] = relationship(
        "DecisionEvent",
        foreign_keys="DecisionEvent.conversation_id",
        back_populates="conversation",
    )
    meeting_reports: Mapped[list["MeetingReport"]] = relationship(
        "MeetingReport",
        foreign_keys="MeetingReport.conversation_id",
        back_populates="conversation",
    )
    consent_records: Mapped[list["ConsentRecord"]] = relationship(
        "ConsentRecord",
        foreign_keys="ConsentRecord.conversation_id",
        back_populates="conversation",
    )
    meeting_storage_policy: Mapped["MeetingStoragePolicy | None"] = relationship(
        "MeetingStoragePolicy",
        foreign_keys="MeetingStoragePolicy.conversation_id",
        back_populates="conversation",
        uselist=False,
    )
    processing_states: Mapped[list["ProcessingState"]] = relationship(
        "ProcessingState",
        foreign_keys="ProcessingState.conversation_id",
        back_populates="conversation",
    )
    temporary_processing_records: Mapped[list["TemporaryProcessingRecord"]] = relationship(
        "TemporaryProcessingRecord",
        foreign_keys="TemporaryProcessingRecord.conversation_id",
        back_populates="conversation",
    )
    cloud_audio_artifacts: Mapped[list["CloudAudioArtifact"]] = relationship(
        "CloudAudioArtifact",
        foreign_keys="CloudAudioArtifact.conversation_id",
        back_populates="conversation",
    )


class Speaker(Base):
    __tablename__ = "speakers"

    __table_args__ = (
        UniqueConstraint(
            "speaker_id",
            "conversation_id",
            name="uq_speakers_speaker_conversation",
        ),
        Index("ix_speakers_conversation_id", "conversation_id"),
        Index("ix_speakers_user_id", "user_id"),
    )

    speaker_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    speaker_label: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    identity_known: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    user_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="speakers",
    )
    confirmed_user: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="speaker_links",
    )
    meeting_participants: Mapped[list["MeetingParticipant"]] = relationship(
        "MeetingParticipant",
        primaryjoin=(
            "and_(Speaker.speaker_id == MeetingParticipant.speaker_id, "
            "Speaker.conversation_id == MeetingParticipant.conversation_id)"
        ),
        foreign_keys="MeetingParticipant.speaker_id,MeetingParticipant.conversation_id",
        back_populates="speaker",
        overlaps="meeting_participants",
    )
    transcript_segments: Mapped[list["TranscriptSegment"]] = relationship(
        "TranscriptSegment",
        primaryjoin=(
            "and_(Speaker.speaker_id == TranscriptSegment.speaker_id, "
            "Speaker.conversation_id == TranscriptSegment.conversation_id)"
        ),
        foreign_keys="TranscriptSegment.speaker_id",
        viewonly=True,
    )


class MeetingParticipant(Base):
    __tablename__ = "meeting_participants"

    __table_args__ = (
        CheckConstraint(
            "participant_role IN ('host', 'presenter', 'attendee', 'guest')",
            name="ck_meeting_participants_participant_role",
        ),
        ForeignKeyConstraint(
            ["speaker_id", "conversation_id"],
            ["speakers.speaker_id", "speakers.conversation_id"],
            name="fk_meeting_participants_speaker_conversation",
        ),
        Index("ix_meeting_participants_conversation_id", "conversation_id"),
        Index("ix_meeting_participants_user_id", "user_id"),
        Index("ix_meeting_participants_speaker_id", "speaker_id"),
    )

    participant_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    user_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True,
    )
    speaker_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=True,
    )
    participant_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="meeting_participants",
        overlaps="meeting_participants",
    )
    confirmed_user: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="meeting_participant_links",
    )
    speaker: Mapped["Speaker | None"] = relationship(
        "Speaker",
        primaryjoin=(
            "and_(MeetingParticipant.speaker_id == Speaker.speaker_id, "
            "MeetingParticipant.conversation_id == Speaker.conversation_id)"
        ),
        foreign_keys="[MeetingParticipant.speaker_id, MeetingParticipant.conversation_id]",
        back_populates="meeting_participants",
        overlaps="conversation,meeting_participants",
    )


class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"

    __table_args__ = (
        UniqueConstraint(
            "segment_id",
            "conversation_id",
            name="uq_transcript_segments_segment_conversation",
        ),
        ForeignKeyConstraint(
            ["speaker_id", "conversation_id"],
            ["speakers.speaker_id", "speakers.conversation_id"],
            name="fk_transcript_segments_speaker_conversation",
        ),
        CheckConstraint(
            "transcript_kind IN ('partial', 'final', 'imported')",
            name="ck_transcript_segments_transcript_kind",
        ),
        Index("ix_transcript_segments_conversation_id", "conversation_id"),
        Index("ix_transcript_segments_speaker_id", "speaker_id"),
    )

    segment_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    speaker_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=True,
    )
    segment_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    start_offset: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    end_offset: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    start_time_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    end_time_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    transcript_kind: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="transcript_segments",
        overlaps="transcript_segments",
    )
    speaker: Mapped["Speaker | None"] = relationship(
        "Speaker",
        primaryjoin=(
            "and_(TranscriptSegment.speaker_id == Speaker.speaker_id, "
            "TranscriptSegment.conversation_id == Speaker.conversation_id)"
        ),
        foreign_keys="[TranscriptSegment.speaker_id]",
        back_populates="transcript_segments",
        overlaps="conversation",
    )
    evidence: Mapped[list["Evidence"]] = relationship(
        "Evidence",
        foreign_keys="[Evidence.segment_id, Evidence.conversation_id]",
        back_populates="segment",
        overlaps="evidence",
    )
    decision_events: Mapped[list["DecisionEvent"]] = relationship(
        "DecisionEvent",
        foreign_keys="[DecisionEvent.segment_id, DecisionEvent.conversation_id]",
        back_populates="segment",
        overlaps="decision_events",
    )

    @validates("conversation")
    def validate_conversation(
        self,
        key: str,
        conversation: "Conversation | None",
    ) -> "Conversation | None":
        if (
            conversation is not None
            and self.speaker is not None
            and self.speaker.conversation_id != conversation.conversation_id
        ):
            raise ValueError(
                "TranscriptSegment conversation cannot differ from its Speaker conversation"
            )
        return conversation

    @validates("speaker")
    def validate_speaker(
        self,
        key: str,
        speaker: "Speaker | None",
    ) -> "Speaker | None":
        if speaker is None:
            self.speaker_id = None
            return None

        conversation_id = (
            self.conversation_id
            if self.conversation_id is not None
            else getattr(self.conversation, "conversation_id", None)
        )
        if (
            conversation_id is not None
            and speaker.conversation_id != conversation_id
        ):
            raise ValueError(
                "Speaker must belong to the TranscriptSegment conversation"
            )

        self.speaker_id = speaker.speaker_id
        return speaker


class Finding(Base):
    __tablename__ = "findings"

    __table_args__ = (
        UniqueConstraint(
            "finding_id",
            "conversation_id",
            name="uq_findings_finding_conversation",
        ),
        CheckConstraint(
            "finding_type IN ("
            "'project_objective', "
            "'requirement', "
            "'commitment', "
            "'deadline', "
            "'deadline_revision', "
            "'budget_information', "
            "'potential_contradiction', "
            "'pending_action', "
            "'planned_action', "
            "'unresolved_question', "
            "'proposal', "
            "'feature_proposal', "
            "'technology_proposal', "
            "'design_proposal'"
            ")",
            name="ck_findings_finding_type",
        ),
        CheckConstraint(
            "status IN ("
            "'accepted', "
            "'active', "
            "'proposed', "
            "'pending', "
            "'planned', "
            "'revised', "
            "'contested', "
            "'unresolved'"
            ")",
            name="ck_findings_status",
        ),
        Index("ix_findings_conversation_id", "conversation_id"),
        Index("ix_findings_responsible_user_id", "responsible_user_id"),
        Index("ix_findings_finding_type", "finding_type"),
        Index("ix_findings_status", "status"),
    )

    finding_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    finding_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )
    responsible_user_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True,
    )
    attributes: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="findings",
    )
    responsible_user: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[responsible_user_id],
        back_populates="responsible_findings",
    )
    evidence: Mapped[list["Evidence"]] = relationship(
        "Evidence",
        foreign_keys="[Evidence.finding_id, Evidence.conversation_id]",
        back_populates="finding",
        overlaps="evidence",
    )
    decision_events: Mapped[list["DecisionEvent"]] = relationship(
        "DecisionEvent",
        foreign_keys="[DecisionEvent.finding_id, DecisionEvent.conversation_id]",
        back_populates="finding",
        overlaps="decision_events",
    )


class Evidence(Base):
    __tablename__ = "evidence"

    __table_args__ = (
        ForeignKeyConstraint(
            ["finding_id", "conversation_id"],
            ["findings.finding_id", "findings.conversation_id"],
            name="fk_evidence_finding_conversation",
        ),
        ForeignKeyConstraint(
            ["segment_id", "conversation_id"],
            ["transcript_segments.segment_id", "transcript_segments.conversation_id"],
            name="fk_evidence_segment_conversation",
        ),
        CheckConstraint(
            "evidence_role IN ('supporting', 'conflicting', 'revision')",
            name="ck_evidence_evidence_role",
        ),
        Index("ix_evidence_conversation_id", "conversation_id"),
        Index("ix_evidence_finding_id", "finding_id"),
        Index("ix_evidence_segment_id", "segment_id"),
    )

    evidence_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    finding_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=False,
    )
    segment_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=False,
    )
    evidence_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    start_time_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    end_time_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    explanation: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="evidence",
        overlaps="evidence",
    )
    finding: Mapped["Finding"] = relationship(
        "Finding",
        foreign_keys="[Evidence.finding_id, Evidence.conversation_id]",
        back_populates="evidence",
        overlaps="conversation,evidence",
    )
    segment: Mapped["TranscriptSegment"] = relationship(
        "TranscriptSegment",
        foreign_keys="[Evidence.segment_id, Evidence.conversation_id]",
        back_populates="evidence",
        overlaps="conversation,finding,evidence",
    )


class DecisionEvent(Base):
    __tablename__ = "decision_events"

    __table_args__ = (
        ForeignKeyConstraint(
            ["finding_id", "conversation_id"],
            ["findings.finding_id", "findings.conversation_id"],
            name="fk_decision_events_finding_conversation",
        ),
        ForeignKeyConstraint(
            ["segment_id", "conversation_id"],
            ["transcript_segments.segment_id", "transcript_segments.conversation_id"],
            name="fk_decision_events_segment_conversation",
        ),
        CheckConstraint(
            "event_type IN ('created', 'revised', 'accepted', 'superseded')",
            name="ck_decision_events_event_type",
        ),
        Index("ix_decision_events_conversation_id", "conversation_id"),
        Index("ix_decision_events_finding_id", "finding_id"),
        Index("ix_decision_events_segment_id", "segment_id"),
        Index(
            "ix_decision_events_conversation_finding_order",
            "conversation_id",
            "finding_id",
            "event_order",
        ),
    )

    event_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    finding_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=False,
    )
    event_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    previous_value: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    new_value: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    segment_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=False,
    )
    event_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="decision_events",
        overlaps="finding,segment,decision_events",
    )
    finding: Mapped["Finding"] = relationship(
        "Finding",
        foreign_keys="[DecisionEvent.finding_id, DecisionEvent.conversation_id]",
        back_populates="decision_events",
        overlaps="conversation,segment,decision_events",
    )
    segment: Mapped["TranscriptSegment"] = relationship(
        "TranscriptSegment",
        foreign_keys="[DecisionEvent.segment_id, DecisionEvent.conversation_id]",
        back_populates="decision_events",
        overlaps="conversation,finding,decision_events",
    )


class MeetingReport(Base):
    __tablename__ = "meeting_reports"

    __table_args__ = (
        Index("ix_meeting_reports_conversation_id", "conversation_id"),
    )

    report_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    report_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    content: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )
    generated_by: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    source_disclosed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="meeting_reports",
    )


class RetentionPolicy(Base):
    __tablename__ = "retention_policies"

    policy_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    retention_days: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    delete_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    backup_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )
    meeting_storage_policies: Mapped[list["MeetingStoragePolicy"]] = relationship(
        "MeetingStoragePolicy",
        foreign_keys="MeetingStoragePolicy.retention_policy_id",
        back_populates="retention_policy",
    )
    cloud_audio_artifacts: Mapped[list["CloudAudioArtifact"]] = relationship(
        "CloudAudioArtifact",
        foreign_keys="CloudAudioArtifact.retention_policy_id",
        back_populates="retention_policy",
    )


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    __table_args__ = (
        UniqueConstraint(
            "consent_id",
            "conversation_id",
            name="uq_consent_records_consent_conversation",
        ),
        CheckConstraint(
            "consent_type IN ('recording', 'external_ai', "
            "'temporary_cloud_processing')",
            name="ck_consent_records_consent_type",
        ),
        Index("ix_consent_records_conversation_id", "conversation_id"),
        Index("ix_consent_records_authenticated_user_id", "authenticated_user_id"),
    )

    consent_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    authenticated_user_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True,
    )
    participant_reference: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    consent_type: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )
    disclosed_text_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    permission_granted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="consent_records",
    )
    authenticated_user: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[authenticated_user_id],
        back_populates="consent_records",
    )
    temporary_processing_records: Mapped[list["TemporaryProcessingRecord"]] = relationship(
        "TemporaryProcessingRecord",
        foreign_keys="[TemporaryProcessingRecord.consent_id, "
        "TemporaryProcessingRecord.conversation_id]",
        back_populates="consent",
        overlaps="temporary_processing_records",
    )


class MeetingStoragePolicy(Base):
    __tablename__ = "meeting_storage_policies"

    __table_args__ = (
        UniqueConstraint(
            "conversation_id",
            name="uq_meeting_storage_policies_conversation",
        ),
        CheckConstraint(
            "storage_scope IN ('cloud', 'device_only')",
            name="ck_meeting_storage_policies_storage_scope",
        ),
        CheckConstraint(
            "storage_scope != 'device_only' "
            "OR (cloud_persistence_allowed = false AND backup_allowed = false)",
            name="ck_meeting_storage_policies_device_only",
        ),
        Index("ix_meeting_storage_policies_conversation_id", "conversation_id"),
        Index("ix_meeting_storage_policies_retention_policy_id", "retention_policy_id"),
    )

    policy_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    storage_scope: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    cloud_persistence_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    temporary_cloud_processing_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    external_ai_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    retention_policy_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("retention_policies.policy_id"),
        nullable=False,
    )
    backup_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="meeting_storage_policy",
    )
    retention_policy: Mapped["RetentionPolicy"] = relationship(
        "RetentionPolicy",
        foreign_keys=[retention_policy_id],
        back_populates="meeting_storage_policies",
    )


class ProcessingState(Base):
    __tablename__ = "processing_states"

    __table_args__ = (
        CheckConstraint(
            "processing_status IN ('starting', 'recording', 'processing', "
            "'completed', 'failed', 'stopped')",
            name="ck_processing_states_processing_status",
        ),
        Index("ix_processing_states_conversation_id", "conversation_id"),
    )

    processing_event_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    processing_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    previous_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    reason_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    retryable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="processing_states",
    )


class TemporaryProcessingRecord(Base):
    __tablename__ = "temporary_processing_records"

    __table_args__ = (
        ForeignKeyConstraint(
            ["consent_id", "conversation_id"],
            ["consent_records.consent_id", "consent_records.conversation_id"],
            name="fk_temporary_processing_records_consent_conversation",
        ),
        CheckConstraint(
            "execution_location IN ('device', 'decisiontrace_cloud', 'external_llm')",
            name="ck_temporary_processing_records_execution_location",
        ),
        CheckConstraint(
            "deletion_status IN ('pending', 'deleted', "
            "'provider_deletion_limited', 'failed')",
            name="ck_temporary_processing_records_deletion_status",
        ),
        Index("ix_temporary_processing_records_conversation_id", "conversation_id"),
        Index("ix_temporary_processing_records_consent_id", "consent_id"),
    )

    temporary_processing_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    execution_location: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    provider_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    purpose: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    content_categories: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )
    consent_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        nullable=False,
    )
    deletion_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="temporary_processing_records",
        overlaps="temporary_processing_records",
    )
    consent: Mapped["ConsentRecord"] = relationship(
        "ConsentRecord",
        foreign_keys="[TemporaryProcessingRecord.consent_id, "
        "TemporaryProcessingRecord.conversation_id]",
        back_populates="temporary_processing_records",
        overlaps="conversation,temporary_processing_records",
    )


class CloudAudioArtifact(Base):
    __tablename__ = "cloud_audio_artifacts"

    __table_args__ = (
        CheckConstraint(
            "source IN ('microphone', 'system_audio')",
            name="ck_cloud_audio_artifacts_source",
        ),
        Index("ix_cloud_audio_artifacts_conversation_id", "conversation_id"),
        Index("ix_cloud_audio_artifacts_retention_policy_id", "retention_policy_id"),
    )

    artifact_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    conversation_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=False,
    )
    object_key: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    media_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    source: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )
    retention_policy_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("retention_policies.policy_id"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        foreign_keys=[conversation_id],
        back_populates="cloud_audio_artifacts",
    )
    retention_policy: Mapped["RetentionPolicy"] = relationship(
        "RetentionPolicy",
        foreign_keys=[retention_policy_id],
        back_populates="cloud_audio_artifacts",
    )
