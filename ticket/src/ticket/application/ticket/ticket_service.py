from sqlalchemy import event
from sqlalchemy.engine import create
from sqlalchemy.sql.functions import now, user

from ticket.application.events.kafka_event import KafkaEvent
from ticket.application.events.ticket_acknowledge_event import TicketAcknowledgedEvent
from ticket.application.events.ticket_completed_event import TicketCompletedEvent
from ticket.application.shared.pagination_response_dto import PaginatedResponse
from ticket.application.ticket.dto.activity_response_dto import TicketActivityResponseDTO
from ticket.application.ticket.dto.ticket_query_dto import TicketQueryDTO
from ticket.domain.assignment.exceptions.assignment_exception import AlreadyAcknowledged, AssignmentNotFound, IneligibleRecipient
from ticket.domain.outbox.entity.outbox_event_entity import OutboxEvent
from ticket.domain.ticket.entity.ticket_activity_entity import TicketActivityEntity
from ticket.domain.ticket.ticket_activity_type import TicketActivityType
from ticket.domain.ticket.ticket_aggregate import TicketAggregrate
from ticket.domain.ticket.ticket_priority import TicketPriority
from ticket.domain.ticket.ticket_status import TicketStatus


from ticket.application.ticket.dto.ticket_create_dto import TicketCreateDTO
from ticket.application.ticket.dto.ticket_response_dto import TicketResponseDTO
from ticket.application.shared.id_generator_interface import IIdGenerator
from ticket.application.interfaces.ticket_repository_interface import ITicketRepository
from ticket.application.shared.date_time_provider_interface import IDateTimeProvider
from ticket.application.events.ticket_created_event import TicketCreatedEvent
from ticket.application.exceptions.ticket_exception import TicketNotFound
from ticket.application.ticket.ticket_service_interface import ITicketService
from ticket.application.interfaces.outbox_repository_interface import IOutboxRepository
from ticket.application.interfaces.assignment_repository_interface import IAssignmentRepository


from ticket.infrastructure.persistence.sqlalchemy.models import activities_model
from ticket.infrastructure.persistence.sqlalchemy.models.activities_model import TicketActivity
from ticket.infrastructure.persistence.sqlalchemy.unit_of_work import IUnitOfWork



class TicketService(ITicketService) : 

    def __init__(
        self,
        id_generator : IIdGenerator,
        ticket_repository : ITicketRepository,
        outbox_repository : IOutboxRepository,
        assignment_repository : IAssignmentRepository,
        datetime_provider : IDateTimeProvider,
        unit_of_work : IUnitOfWork

    ) : 
        self.id_generator = id_generator
        self.ticket_repository = ticket_repository
        self.outbox_repository = outbox_repository
        self.assignment_repository = assignment_repository
        self.datetime_provider = datetime_provider
        self.unit_of_work = unit_of_work

    async def get_by_id(self, ticket_id: str) -> TicketResponseDTO:

        ticket = await self.ticket_repository.get_by_id(ticket_id=ticket_id)

        if ticket is None: 
            raise TicketNotFound(f"Ticket with id:{ticket_id} not found")

        return self._to_response(ticket)

    async def get_all(self, query : TicketQueryDTO) -> PaginatedResponse[TicketResponseDTO]:

        tickets = await self.ticket_repository.get_all(query=query)

        return PaginatedResponse(
            items=[
                self._to_response(ticket)
                for ticket in tickets.items
            ],
            total=tickets.total,
            page=tickets.page,
            limit=tickets.limit
        )

    async def create(self, payload : TicketCreateDTO, user_id : str) -> TicketResponseDTO:

        now = self.datetime_provider.now()

        ticket_id = self.id_generator.generate_ticket_id()
        ticket = TicketAggregrate.create(
            id=ticket_id,
            title=payload.title,
            description=payload.description,
            priority=TicketPriority.from_string(payload.priority),
            category_id=payload.category_id,
            created_by=user_id
        )

        ticket_activity_id = self.id_generator.generate_ticket_activities_id()
        ticket.record_activity(
            activity_id=ticket_activity_id,
            activity_type=TicketActivityType.CREATED,
            actor_id=user_id,
            created_at=now
        )

        await self.ticket_repository.add(ticket)

        event_data : TicketCreatedEvent = TicketCreatedEvent(
            ticket_id=ticket_id,
            category_id=payload.category_id,
            priority=payload.priority,
            created_by=user_id
        )
        event =  OutboxEvent.create(
            key=user_id,
            event_id=self.id_generator.generate_event_id(),
            event_type="ticket.created",
            occurred_at=self.datetime_provider.now(),
            data=event_data.model_dump(mode="json")
        )

        await self.outbox_repository.add(event=event)

        await self.unit_of_work.commit()

        return self._to_response(ticket)

    async def delete(self, ticket_id: str) -> bool:
        await self.ticket_repository.delete(ticket_id=ticket_id)
        return True

    async def acknowldege(self, ticket_id: str, user_id: str) -> TicketResponseDTO:

        now = self.datetime_provider.now()

        ticket = await self.ticket_repository.get_by_id(ticket_id=ticket_id)
        if ticket is None : raise TicketNotFound(f"Ticket with id : {ticket_id} is not found")

        assignment = await self.assignment_repository.get_by_id(assignment_id=ticket.get_current_assignment_id())
        if assignment is None : raise AssignmentNotFound(f"Assignment not founnd")

        if assignment.acknowledged_at is not None : 
            raise AlreadyAcknowledged(f"Ticket with id : {ticket.id} has already been acknowledged")

        assignment.acknowledge(
            agent_id=user_id,
            at=now
        )

        ticket.acknowldege()

        activity_id : str = self.id_generator.generate_ticket_activities_id()

        ticket.record_activity(
            activity_id=activity_id,
            activity_type=TicketActivityType.ACKNOWLEDGE,
            actor_id=user_id,
            created_at=now
        )

        await self.ticket_repository.update(ticket)
        await self.assignment_repository.update(aggregate=assignment)

        event_data : TicketAcknowledgedEvent = TicketAcknowledgedEvent(
            ticket_id=ticket_id,
            assignment_id=assignment.id,
            actor_id=user_id,
            agent_id=user_id,
            team_id=assignment.responsible_team_id,
            assigned_at= assignment.assigned_at if assignment.assigned_at is not None else now,
            acknowledgment_sla_deadline=assignment.acknowledgment_deadline_at if assignment.acknowledgment_deadline_at else now
        )

        event_id = self.id_generator.generate_event_id()
        event = OutboxEvent.create(
            key=user_id,
            event_id=event_id,
            event_type="ticket.acknowledged",
            occurred_at=now,
            data=event_data.model_dump(mode="json")
        )

        await self.outbox_repository.add(event=event)

        await self.unit_of_work.commit()
        return self._to_response(aggregate=ticket)

    async def complete(self, ticket_id: str, user_id: str) -> TicketResponseDTO:

        now = self.datetime_provider.now()

        ticket = await self.ticket_repository.get_by_id(ticket_id=ticket_id)
        if ticket is None : raise TicketNotFound(f"Ticket with id : {ticket_id} is not found")

        assignment = await self.assignment_repository.get_by_id(assignment_id=ticket.get_current_assignment_id())
        if assignment is None : raise AssignmentNotFound(f"Assignment not founnd")

        if assignment.responsible_agent_id != user_id : 
            raise IneligibleRecipient("You don't have ticket access")

        assignment.mark_completed(at=now)

        ticket.complete(at=now)

        activity_id : str = self.id_generator.generate_ticket_activities_id()

        ticket.record_activity(
            activity_id=activity_id,
            activity_type=TicketActivityType.COMPLETED,
            actor_id=user_id,
            created_at=now
        )

        await self.assignment_repository.update(assignment)
        await self.ticket_repository.update(ticket)

        event_data : TicketCompletedEvent = TicketCompletedEvent(
            ticket_id=ticket_id,
            assignment_id=assignment.id,
            actor_id=user_id,
            agent_id=user_id,
            team_id=assignment.responsible_team_id,
            resolution_sla_deadline=assignment.resolution_deadline_at
        )

        event_id = self.id_generator.generate_event_id()
        event = OutboxEvent.create(
            key=user_id,
            event_id=event_id,
            event_type="ticket.completed",
            occurred_at=now,
            data=event_data.model_dump(mode="json")
        )

        await self.outbox_repository.add(event=event)

        await self.unit_of_work.commit()
        return self._to_response(aggregate=ticket)


    def _to_response(
        self,
        aggregate: TicketAggregrate,
    ) -> TicketResponseDTO:

        return TicketResponseDTO(
            id=aggregate.id,
            title=aggregate.title,
            description=aggregate.description,
            priority=aggregate.priority.value,
            status=aggregate.status.value,
            category_id=aggregate.category_id,
            created_by=aggregate.created_by,
            current_assignment_id=aggregate.current_assignment_id,

            activities=[
                TicketActivityResponseDTO(
                    id=activity.id,
                    ticket_id=activity.ticket_id,
                    activity_type=activity.activity_type,
                    actor_id=activity.actor_id,
                    created_at=activity.created_at,
                )
                for activity in aggregate.activities
            ],

            created_at=aggregate.created_at,
            updated_at=aggregate.updated_at,
            resolved_at=aggregate.resolved_at,
        )
