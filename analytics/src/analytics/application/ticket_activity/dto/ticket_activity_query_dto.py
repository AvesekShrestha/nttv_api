from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AgentActivitySummaryQueryDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    user_id: str = Field(min_length=1)

    start_time: datetime | None = None
    end_time: datetime | None = None

    @model_validator(mode="after")
    def validate_time_range(self):
        if (self.start_time is None) != (self.end_time is None):
            raise ValueError(
                "Both start_time and end_time must be provided together."
            )

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.start_time >= self.end_time
        ):
            raise ValueError("start_time must be earlier than end_time.")

        if (
            self.start_time is not None
            and self.start_time.tzinfo is None
        ):
            raise ValueError("start_time must include a timezone.")

        if (
            self.end_time is not None
            and self.end_time.tzinfo is None
        ):
            raise ValueError("end_time must include a timezone.")

        return self
