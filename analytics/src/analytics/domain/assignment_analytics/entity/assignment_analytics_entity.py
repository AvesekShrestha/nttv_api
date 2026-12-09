from datetime import datetime
from typing import Optional

from analytics.domain.shared.entity import Entity


class AssignmentAnalyticsEntity(Entity[str]):

    def __init__(
        self,
        assignment_id: str,
        ticket_id: str,
        assigned_at: datetime,
        agent_id: Optional[str] = None,
        team_id: Optional[str] = None,
        assignment_type: Optional[str] = None,
        previous_assignment_id: Optional[str] = None,
        previous_agent_id: Optional[str] = None,
        acknowledged_at: Optional[datetime] = None,
        exited_at: Optional[datetime] = None,
        exit_type: Optional[str] = None,
        acknowledgment_time_seconds: Optional[float] = None,
        handling_time_seconds: Optional[float] = None,
        acknowledgment_sla_deadline: Optional[datetime] = None,
        resolution_sla_deadline: Optional[datetime] = None,
        acknowledgment_sla_breached_at: Optional[datetime] = None,
        resolution_sla_breached_at: Optional[datetime] = None,
    ):
        super().__init__(assignment_id)

        self._ticket_id = ticket_id
        self._agent_id = agent_id
        self._team_id = team_id
        self._assignment_type = assignment_type
        self._previous_assignment_id = previous_assignment_id
        self._previous_agent_id = previous_agent_id
        self._assigned_at = assigned_at
        self._acknowledged_at = acknowledged_at
        self._exited_at = exited_at
        self._exit_type = exit_type
        self._acknowledgment_time_seconds = acknowledgment_time_seconds
        self._handling_time_seconds = handling_time_seconds
        self._acknowledgment_sla_deadline = acknowledgment_sla_deadline
        self._resolution_sla_deadline = resolution_sla_deadline
        self._acknowledgment_sla_breached_at = acknowledgment_sla_breached_at
        self._resolution_sla_breached_at = resolution_sla_breached_at

    @staticmethod
    def create(
        assignment_id: str,
        ticket_id: str,
        assigned_at: datetime,
        agent_id: Optional[str] = None,
        team_id: Optional[str] = None,
        assignment_type: Optional[str] = None,
        previous_assignment_id: Optional[str] = None,
        previous_agent_id: Optional[str] = None,
        acknowledgment_sla_deadline: Optional[datetime] = None,
        resolution_sla_deadline: Optional[datetime] = None,
    ) -> "AssignmentAnalyticsEntity":

        return AssignmentAnalyticsEntity(
            assignment_id=assignment_id,
            ticket_id=ticket_id,
            assigned_at=assigned_at,
            agent_id=agent_id,
            team_id=team_id,
            assignment_type=assignment_type,
            previous_assignment_id=previous_assignment_id,
            previous_agent_id=previous_agent_id,
            acknowledgment_sla_deadline=acknowledgment_sla_deadline,
            resolution_sla_deadline=resolution_sla_deadline,
        )

    @property
    def assignment_id(self) -> str:
        return self.id

    @property
    def ticket_id(self) -> str:
        return self._ticket_id

    @property
    def agent_id(self) -> Optional[str]:
        return self._agent_id

    @property
    def team_id(self) -> Optional[str]:
        return self._team_id

    @property
    def assignment_type(self) -> Optional[str]:
        return self._assignment_type

    @property
    def previous_assignment_id(self) -> Optional[str]:
        return self._previous_assignment_id

    @property
    def previous_agent_id(self) -> Optional[str]:
        return self._previous_agent_id

    @property
    def assigned_at(self) -> datetime:
        return self._assigned_at

    @property
    def acknowledged_at(self) -> Optional[datetime]:
        return self._acknowledged_at

    @property
    def exited_at(self) -> Optional[datetime]:
        return self._exited_at

    @property
    def exit_type(self) -> Optional[str]:
        return self._exit_type

    @property
    def acknowledgment_time_seconds(self) -> Optional[float]:
        return self._acknowledgment_time_seconds

    @property
    def handling_time_seconds(self) -> Optional[float]:
        return self._handling_time_seconds

    @property
    def acknowledgment_sla_deadline(self) -> Optional[datetime]:
        return self._acknowledgment_sla_deadline

    @property
    def resolution_sla_deadline(self) -> Optional[datetime]:
        return self._resolution_sla_deadline

    @property
    def acknowledgment_sla_breached_at(self) -> Optional[datetime]:
        return self._acknowledgment_sla_breached_at

    @property
    def resolution_sla_breached_at(self) -> Optional[datetime]:
        return self._resolution_sla_breached_at

    def acknowledge(self, acknowledged_at: datetime) -> None:
        self._acknowledged_at = acknowledged_at
        self._acknowledgment_time_seconds = (
            acknowledged_at - self._assigned_at
        ).total_seconds()

    def close_assignment(
        self,
        exited_at: datetime,
        exit_type: str,
    ) -> None:
        self._exited_at = exited_at
        self._exit_type = exit_type

        if self._acknowledged_at is not None:
            self._handling_time_seconds = (
                exited_at - self._acknowledged_at
            ).total_seconds()

    def mark_acknowledgment_sla_breached(
        self,
        breached_at: datetime,
    ) -> None:
        self._acknowledgment_sla_breached_at = breached_at

    def mark_resolution_sla_breached(
        self,
        breached_at: datetime,
    ) -> None:
        self._resolution_sla_breached_at = breached_at
    def assign_to(
        self,
        agent_id: str,
        team_id: str,
    ) -> None:
        if self.agent_id is not None and self.agent_id != agent_id:
            raise ValueError("Assignment already belongs to another agent")

        if self.team_id is not None and self.team_id != team_id:
            raise ValueError("Assignment already belongs to another team")

        self._agent_id = agent_id
        self._team_id = team_id
