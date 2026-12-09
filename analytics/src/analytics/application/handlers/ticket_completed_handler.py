from pydantic import ValidationError

from analytics.application.assignment_analytics.exceptions.assignement_not_found_exception import AssignmentNotFound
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

from analytics.application.ticket_analytics.exceptions.ticket_not_found_exception import TicketNotFound
from analytics.domain.events.kafka_event import KafkaEvent
from analytics.domain.events.ticket_complete_event import TicketCompletedEvent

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

from analytics.config import settings


class TicketCompletedHandler(IEventHandler):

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
        return "ticket.completed"

    async def handle(self, event: KafkaEvent) -> None:

        try:
            payload = TicketCompletedEvent.model_validate(event.data)
        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Invalid ticket.completed event: {e}"
            )

        # 2. Fetch assignment analytics.
        assignment = await self._assignment_analytics_repository.get_by_assignmnet_id(
            payload.assignment_id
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

        if assignment.agent_id is None:
            raise MissingRequiredAttributeException(
                f"Agent ID is missing for assignment: {payload.assignment_id}"
            )

        # 3. Close assignment and calculate agent handling time.
        assignment.close_assignment(
            exited_at=event.occurred_at,
            exit_type=TicketActivityType.COMPLETED.value,
        )
        await self._assignment_analytics_repository.save(assignment)

        # 5. Fetch ticket analytics.
        ticket = await self._ticket_analytics_repository.get_by_ticket_id(
            payload.ticket_id
        )

        if ticket is None:
            raise TicketNotFound(
                f"Ticket analytics not found: {payload.ticket_id}"
            )
        ticket.update_status(TicketStatus.COMPLETED)
        ticket.mark_completed(at=event.occurred_at, by=payload.actor_id)

        await self._ticket_analytics_repository.save(ticket)

        # 7. Record completion activity.
        activity = TicketActivityEntity.create(
            activity_id=self._id_generator.generate_random_id(),
            source_event_id=event.id,
            ticket_id=assignment.ticket_id,
            assignment_id=assignment.assignment_id,
            actor_id=payload.actor_id,
            agent_id=assignment.agent_id,
            team_id=assignment.team_id,
            activity_type=TicketActivityType.COMPLETED.value,
            occurred_at=event.occurred_at,
        )

        await self._ticket_activity_repository.save(activity)

        # 8. Update agent performance metrics.
        await self._update_performance_metric(
            dimension_type="AGENT",
            dimension_id=assignment.agent_id
        )

        # 9. Update team performance metrics.
        if assignment.team_id is not None:
            await self._update_performance_metric(
                dimension_type="TEAM",
                dimension_id=assignment.team_id,
            )

        # 10. Award resolution points.
        await self._award_resolution_points(
            event=event,
            ticket_id=assignment.ticket_id,
            agent_id=assignment.agent_id,
        )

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

        metric.record_ticket_resolved()

        await self._performance_metric_repository.save(metric)

    async def _award_resolution_points(
        self,
        event: KafkaEvent,
        ticket_id: str,
        agent_id: str,
    ) -> None:

        score = AgentScoreEntity.create(
            score_id=self._id_generator.generate_random_id(),
            agent_id=agent_id,
            ticket_id=ticket_id,
            source_event_id=event.id,
            activity_type=TicketActivityType.COMPLETED.value,
            points=abs(settings.RESOLUTION_POINTS),
            occurred_at=event.occurred_at,
        )

        await self._agent_score_repository.save(score)
