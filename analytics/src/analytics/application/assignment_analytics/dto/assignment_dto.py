from pydantic import BaseModel, ConfigDict


class TicketDurationDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    ticket_id: str
    total_acknowledgment_time_seconds: float
    total_hold_time_seconds: float
