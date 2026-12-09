from pydantic import BaseModel, Field


class TicketDispatchedEvent(BaseModel):
    ticket_id: str
    assignment_id: str
    assignment_type: str
    responsible_agent_id: str
    team_id: str
    primary_agent_id: str

    eligible_agent_ids: list[str] = Field(default_factory=list)
