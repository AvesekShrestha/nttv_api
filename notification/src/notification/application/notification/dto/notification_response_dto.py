from datetime import datetime
from pydantic import BaseModel, ConfigDict


class NotificationResponseDTO(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    message: str
    notification_type: str
    reference_id: str | None
    is_read: bool
    read_at: datetime | None
    created_at: datetime
