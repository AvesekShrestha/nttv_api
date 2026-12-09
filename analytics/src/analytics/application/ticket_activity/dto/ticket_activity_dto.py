from datetime import datetime
from pydantic import BaseModel, ConfigDict

class TicketActivityDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    source_event_id: str
    ticket_id: str
    assignment_id: str | None = None
    actor_id: str | None = None
    agent_id: str | None = None
    team_id: str | None = None
    activity_type: str
    occurred_at: datetime
