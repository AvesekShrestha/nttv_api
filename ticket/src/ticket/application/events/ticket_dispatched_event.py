from pydantic import BaseModel


class TicketDispatchedEvent(BaseModel):

    ticket_id: str
    assignment_id: str

    assignment_type: str

    team_id: str

    primary_agent_id: str
    responsible_agent_id: str

    eligible_agent_ids: list[str]
