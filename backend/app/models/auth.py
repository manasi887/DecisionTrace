from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as SQLAlchemyUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    display_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    role_assignments: Mapped[list["UserRoleAssignment"]] = relationship(
        "UserRoleAssignment",
        foreign_keys="UserRoleAssignment.user_id",
        back_populates="user",
    )
    granted_role_assignments: Mapped[list["UserRoleAssignment"]] = relationship(
        "UserRoleAssignment",
        foreign_keys="UserRoleAssignment.granted_by_user_id",
        back_populates="granted_by",
    )
    owned_conversations: Mapped[list["Conversation"]] = relationship(
        "Conversation",
        foreign_keys="Conversation.owner_user_id",
        back_populates="owner",
    )
    speaker_links: Mapped[list["Speaker"]] = relationship(
        "Speaker",
        foreign_keys="Speaker.user_id",
        back_populates="confirmed_user",
    )
    meeting_participant_links: Mapped[list["MeetingParticipant"]] = relationship(
        "MeetingParticipant",
        foreign_keys="MeetingParticipant.user_id",
        back_populates="confirmed_user",
    )
    responsible_findings: Mapped[list["Finding"]] = relationship(
        "Finding",
        foreign_keys="Finding.responsible_user_id",
        back_populates="responsible_user",
    )
    consent_records: Mapped[list["ConsentRecord"]] = relationship(
        "ConsentRecord",
        foreign_keys="ConsentRecord.authenticated_user_id",
        back_populates="authenticated_user",
    )


class Role(Base):
    __tablename__ = "roles"

    role_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    role_name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    permissions: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    role_assignments: Mapped[list["UserRoleAssignment"]] = relationship(
        "UserRoleAssignment",
        back_populates="role",
    )


class UserRoleAssignment(Base):
    __tablename__ = "user_role_assignments"

    __table_args__ = (
        Index(
            "ix_user_role_assignments_active_org",
            "user_id",
            "role_id",
            unique=True,
            postgresql_where="conversation_id IS NULL AND revoked_at IS NULL",
        ),
        Index(
            "ix_user_role_assignments_active_meeting",
            "user_id",
            "role_id",
            "conversation_id",
            unique=True,
            postgresql_where="conversation_id IS NOT NULL AND revoked_at IS NULL",
        ),
    )

    assignment_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False,
        index=True,
    )
    role_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("roles.role_id"),
        nullable=False,
        index=True,
    )
    conversation_id: Mapped[UUID | None] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("conversations.conversation_id"),
        nullable=True,
        index=True,
    )
    granted_by_user_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=False,
        index=True,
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

    user: Mapped["User"] = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="role_assignments",
    )
    granted_by: Mapped["User"] = relationship(
        "User",
        foreign_keys=[granted_by_user_id],
        back_populates="granted_role_assignments",
    )
    role: Mapped["Role"] = relationship(
        "Role",
        back_populates="role_assignments",
    )
