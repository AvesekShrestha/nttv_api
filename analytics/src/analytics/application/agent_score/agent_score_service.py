from analytics.application.agent_score.agent_score_service_interface import (
    IAgentScoreService,
)
from analytics.application.interfaces.agent_score_repository_interface import (
    IAgentScoreRepository,
)
from analytics.application.agent_score.dto.agent_score_dto import (
    LeaderboardQueryDTO, LeaderboardDTO, AgentScoreHistoryDTO, AgentScoreHistoryQueryDTO, ActivityScoreBreakdownDTO
)

class AgentScoreService(IAgentScoreService):

    def __init__(
        self,
        agent_score_repository: IAgentScoreRepository,
    ):
        self._agent_score_repository = agent_score_repository

    async def get_leaderboard(
        self,
        query: LeaderboardQueryDTO,
    ) -> list[LeaderboardDTO]:

        return await self._agent_score_repository.get_leaderboard(
            query=query
        )

    async def get_agent_score_history(
        self,
        agent_id: str,
        query: AgentScoreHistoryQueryDTO,
    ) -> AgentScoreHistoryDTO:

        return await self._agent_score_repository.get_agent_score_history(
            agent_id=agent_id,
            query=query,
        )

    async def get_all_agents_score_history(self, query: AgentScoreHistoryQueryDTO) -> list[AgentScoreHistoryDTO]:
        return await self._agent_score_repository.get_all_agents_score_history(query=query)
