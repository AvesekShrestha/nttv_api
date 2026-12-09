from abc import ABC, abstractmethod
from datetime import datetime

from analytics.application.report.dto.agent_report_dto import (
    AgentReportSummaryDTO,
    AgentCompletedTicketDTO,
)
from analytics.application.report.dto.team_report_dto import (
    TeamReportSummaryDTO,
    TeamCompletedTicketDTO,
)
from analytics.application.report.dto.ticket_report_dto import (
    TicketReportDTO,
)


class IReportRepository(ABC):

    # ---------------------------
    # Agent reports
    # ---------------------------

    @abstractmethod
    async def get_agent_report_summary(
        self,
        agent_id: str,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> AgentReportSummaryDTO:
        pass

    @abstractmethod
    async def get_agent_completed_tickets(
        self,
        agent_id: str,
        start_date: datetime | None,
        end_date: datetime | None,
        page: int,
        limit: int,
    ) -> tuple[list[AgentCompletedTicketDTO], int]:
        pass

    @abstractmethod
    async def get_agent_ticket_report(
        self,
        agent_id: str,
        ticket_id: str,
    ) -> TicketReportDTO | None:
        pass

    # ---------------------------
    # Team reports
    # ---------------------------

    @abstractmethod
    async def get_team_report_summary(
        self,
        team_id: str,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> TeamReportSummaryDTO:
        pass

    @abstractmethod
    async def get_team_completed_tickets(
        self,
        team_id: str,
        start_date: datetime | None,
        end_date: datetime | None,
        page: int,
        limit: int,
    ) -> tuple[list[TeamCompletedTicketDTO], int]:
        pass

    @abstractmethod
    async def get_team_ticket_report(
        self,
        team_id: str,
        ticket_id: str,
    ) -> TicketReportDTO | None:
        pass

    # ---------------------------
    # Ticket reports
    # ---------------------------

    @abstractmethod
    async def get_completed_tickets(
        self,
        start_date: datetime | None,
        end_date: datetime | None,
        page: int,
        limit: int,
    ) -> tuple[list, int]:
        pass

    @abstractmethod
    async def get_ticket_report(
        self,
        ticket_id: str,
    ) -> TicketReportDTO | None:
        pass
