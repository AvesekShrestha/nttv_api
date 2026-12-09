

from pydantic import ValidationError

from analytics.application.assignment_analytics.exceptions.assignement_not_found_exception import (
    AssignmentNotFound,
)
from analytics.application.exceptions import MissingRequiredAttributeException
from analytics.application.interfaces.agent_score_repository_interface import (
    IAgentScoreRepository,
)
from analytics.application.interfaces.assignment_analytics_repository_interface import (
    IAssignmentAnalyticsRepository,
)
from analytics.application.interfaces.performance_metric_repository_interface import (
    IPerformanceMetricRepository,
)
from analytics.application.interfaces.ticket_activity_repository_interface import (
    ITicketActivityRepository,
)
from analytics.application.interfaces.ticket_analytics_repository_interface import (
    ITicketAnalyticsRepository,
)
from analytics.application.shared.event_handler_interface import IEventHandler
from analytics.application.shared.id_generator_interface import IIdGenerator
from analytics.application.ticket_analytics.exceptions.ticket_not_found_exception import (
    TicketNotFound,
)

from analytics.config import settings

from analytics.domain.events.kafka_event import KafkaEvent
from analytics.domain.events.ticket_acknowledge_event import (
    TicketAcknowledgedEvent,
)

from analytics.domain.ticket_activity.entity.ticket_activity_entity import (
    TicketActivityEntity,
)
from analytics.domain.ticket_activity.ticket_activity import TicketActivityType
from analytics.domain.ticket_analytics.ticket_status import TicketStatus

from analytics.domain.performance_mertic.entity.performance_matric_entity import (
    PerformanceMetricEntity,
)
from analytics.domain.agent_score.entity.agent_score_entity import (
    AgentScoreEntity,
)


class TicketAcknowledgedHandler(IEventHandler):

    def __init__(
        self,
        ticket_activity_repository: ITicketActivityRepository,
        ticket_analytics_repository: ITicketAnalyticsRepository,
        assignment_analytics_repository: IAssignmentAnalyticsRepository,
        performance_metric_repository: IPerformanceMetricRepository,
        agent_score_repository: IAgentScoreRepository,
        id_generator: IIdGenerator,
    ):
        self._ticket_activity_repository = ticket_activity_repository
        self._ticket_analytics_repository = ticket_analytics_repository
        self._assignment_analytics_repository = assignment_analytics_repository
        self._performance_metric_repository = performance_metric_repository
        self._agent_score_repository = agent_score_repository
        self._id_generator = id_generator

    @property
    def event_type(self) -> str:
        return "ticket.acknowledged"

    async def handle(self, event: KafkaEvent) -> None:

        # 1. Validate event payload.
        try:
            payload = TicketAcknowledgedEvent.model_validate(event.data)
        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Invalid ticket.acknowledged event: {e}"
            ) from e

        # 2. Validate agent and team information.
        if not payload.agent_id:
            raise MissingRequiredAttributeException(
                f"Agent ID is missing in acknowledgment event: {event.id}"
            )

        if not payload.team_id:
            raise MissingRequiredAttributeException(
                f"Team ID is missing in acknowledgment event: {event.id}"
            )

        # 3. Retrieve existing assignment.
        assignment = (
            await self._assignment_analytics_repository.get_by_assignmnet_id(
                payload.assignment_id
            )
        )

        if assignment is None:
            raise AssignmentNotFound(
                f"Assignment analytics not found: {payload.assignment_id}"
            )

        if assignment.ticket_id != payload.ticket_id:
            raise AssignmentNotFound(
                f"Assignment {payload.assignment_id} does not belong "
                f"to ticket {payload.ticket_id}"
            )

        # 4. Enrich assignment with the agent and team.
        #
        # A forwarded assignment initially has no agent/team.
        # These become available when an agent acknowledges it.

        if assignment.agent_id is not None and assignment.agent_id != payload.agent_id:
            raise MissingRequiredAttributeException(
                f"Assignment {payload.assignment_id} already belongs "
                f"to agent {assignment.agent_id}, but event specifies "
                f"{payload.agent_id}"
            )

        if assignment.team_id is not None and assignment.team_id != payload.team_id:
            raise MissingRequiredAttributeException(
                f"Assignment {payload.assignment_id} already belongs "
                f"to team {assignment.team_id}, but event specifies "
                f"{payload.team_id}"
            )

        assignment.assign_to(
            agent_id=payload.agent_id,
            team_id=payload.team_id,
        )

        # 5. Record acknowledgment and calculate duration.
        assignment.acknowledge(event.occurred_at)

        await self._assignment_analytics_repository.save(assignment)

        # 6. Update ticket status.
        ticket = await self._ticket_analytics_repository.get_by_ticket_id(
            payload.ticket_id
        )

        if ticket is None:
            raise TicketNotFound(
                f"Ticket analytics not found for ticket: {payload.ticket_id}"
            )

        ticket.update_status(TicketStatus.INPROCESS)

        await self._ticket_analytics_repository.save(ticket)

        # 7. Save acknowledgment activity.
        activity = TicketActivityEntity.create(
            activity_id=self._id_generator.generate_random_id(),
            source_event_id=event.id,
            ticket_id=assignment.ticket_id,
            assignment_id=assignment.assignment_id,
            actor_id=payload.actor_id,
            agent_id=payload.agent_id,
            team_id=payload.team_id,
            activity_type=TicketActivityType.ACKNOWLEDGED.value,
            occurred_at=event.occurred_at,
        )

        await self._ticket_activity_repository.save(activity)

        # 8. Update agent performance metrics.
        await self._update_performance_metric(
            dimension_type="AGENT",
            dimension_id=payload.agent_id,
        )

        # 9. Update team performance metrics.
        await self._update_performance_metric(
            dimension_type="TEAM",
            dimension_id=payload.team_id,
        )

        # 10. Record agent score.
        score = AgentScoreEntity.create(
            score_id=self._id_generator.generate_random_id(),
            agent_id=payload.agent_id,
            ticket_id=assignment.ticket_id,
            source_event_id=event.id,
            activity_type=TicketActivityType.ACKNOWLEDGED.value,
            points=settings.ACKNOWLEDGEMENT_POINTS,
            occurred_at=event.occurred_at,
        )

        await self._agent_score_repository.save(score)

    async def _update_performance_metric(
        self,
        dimension_type: str,
        dimension_id: str,
    ) -> None:

        metric = await self._performance_metric_repository.get_by_dimension(
            dimension_type=dimension_type,
            dimension_id=dimension_id,
        )

        if metric is None:
            metric = PerformanceMetricEntity.create(
                metric_id=self._id_generator.generate_random_id(),
                dimension_type=dimension_type,
                dimension_id=dimension_id,
            )

        metric.record_ticket_acknowledged()
        metric.record_ticket_received()

        await self._performance_metric_repository.save(metric)

