from datetime import datetime
from typing import Optional

from sqlalchemy import (
    DateTime,
    Float,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from analytics.infrastructure.persistence.sqlalchemy.database import Base


class AssignmentAnalyticsModel(Base):
    __tablename__ = "assignment_analytics"

    __table_args__ = (
        UniqueConstraint(
            "assignment_id",
            name="uq_assignment_analytics_assignment_id",
        ),
        Index(
            "ix_assignment_analytics_agent_assigned",
            "agent_id",
            "assigned_at",
        ),
        Index(
            "ix_assignment_analytics_team_assigned",
            "team_id",
            "assigned_at",
        ),
        Index(
            "ix_assignment_analytics_ticket",
            "ticket_id",
        ),
    )

    # --------------------------------------------------
    # Identity
    # --------------------------------------------------

    id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    ticket_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    assignment_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # --------------------------------------------------
    # Assignment ownership
    # --------------------------------------------------

    agent_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )

    team_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )

    assignment_type: Mapped[Optional[str]] = mapped_column(
        String(30),
        nullable=True,
    )

    # --------------------------------------------------
    # Previous assignment relationship
    # --------------------------------------------------

    previous_assignment_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )

    previous_agent_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
    )

    # --------------------------------------------------
    # Assignment lifecycle timestamps
    # --------------------------------------------------

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    exited_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    exit_type: Mapped[Optional[str]] = mapped_column(
        String(30),
        nullable=True,
    )

    # --------------------------------------------------
    # Calculated durations (seconds)
    # --------------------------------------------------

    acknowledgment_time_seconds: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )

    handling_time_seconds: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )

    # --------------------------------------------------
    # SLA information
    # --------------------------------------------------

    acknowledgment_sla_deadline: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    resolution_sla_deadline: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    acknowledgment_sla_breached_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    resolution_sla_breached_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
