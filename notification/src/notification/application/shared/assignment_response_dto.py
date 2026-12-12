from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AssignmentAgentRecipientDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    agent_id: str
    can_claim: bool
    notified_at: datetime | None = None
    acknowledged_at: datetime | None = None
    claimed_at: datetime | None = None


class AssignmentTeamRecipientDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    team_id: str
    agents: list[AssignmentAgentRecipientDTO]


class AssignmentResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    ticket_id: str
    assigned_by: str | None = None
    assignment_type: str
    status: str

    primary_agent_id: str | None = None
    responsible_agent_id: str | None = None
    responsible_team_id: str | None = None

    team_recipients: list[AssignmentTeamRecipientDTO]

    assigned_at: datetime | None = None
    acknowledged_at: datetime | None = None
    acknowledgment_deadline_at: datetime | None = None
    resolution_deadline_at: datetime | None = None

    acknowledgment_sla_breached_at: datetime | None = None
    resolution_sla_breached_at: datetime | None = None

    completed_at: datetime | None = None

    created_at: datetime | None = None
    updated_at: datetime | None = None
