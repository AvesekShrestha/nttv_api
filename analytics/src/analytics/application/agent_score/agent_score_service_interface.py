from abc import ABC, abstractmethod
from analytics.application.agent_score.dto.agent_score_dto import (
    LeaderboardQueryDTO, LeaderboardDTO, AgentScoreHistoryDTO, AgentScoreHistoryQueryDTO, ActivityScoreBreakdownDTO
)


class IAgentScoreService(ABC):

    @abstractmethod
    async def get_leaderboard(
        self,
        query: LeaderboardQueryDTO,
    ) -> list[LeaderboardDTO]:
        pass

    @abstractmethod
    async def get_agent_score_history(
        self,
        agent_id: str,
        query: AgentScoreHistoryQueryDTO,
    ) -> AgentScoreHistoryDTO:
        pass

    @abstractmethod
    async def get_all_agents_score_history(
        self,
        query : AgentScoreHistoryQueryDTO
    ) -> list[AgentScoreHistoryDTO] : pass
