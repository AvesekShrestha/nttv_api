from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, model_validator


class LeaderboardQueryDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date is None and self.end_date is None:
            return self

        if self.start_date is None or self.end_date is None:
            raise ValueError(
                "Both start_date and end_date must be provided together"
            )

        if self.start_date > self.end_date:
            raise ValueError(
                "start_date cannot be greater than end_date"
            )

        return self

class LeaderboardDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    rank: int
    agent_id: str
    total_points: int

class AgentScoreHistoryQueryDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date is None and self.end_date is None:
            return self

        if self.start_date is None or self.end_date is None:
            raise ValueError(
                "Both start_date and end_date must be provided together"
            )

        if self.start_date > self.end_date:
            raise ValueError(
                "start_date cannot be greater than end_date"
            )

        return self

class ActivityScoreBreakdownDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    activity_type: str
    total_points: int
    occurred_at : datetime


class AgentScoreHistoryDTO(BaseModel):

    model_config = ConfigDict(frozen=True)

    agent_id: str
    total_points: int
    activity_breakdown: list[ActivityScoreBreakdownDTO]
