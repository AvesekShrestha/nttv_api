from sqlalchemy import Date, cast, func, select, case
from datetime import datetime, time, timedelta, timezone

from analytics.application.interfaces.ticket_analytics_repository_interface import ITicketAnalyticsRepository
from analytics.application.ticket_analytics.dto.ticket_analytics_dto import TicketAnalyticsDTO, TicketDistributionDTO, TicketDistributionResponseDTO, TicketSummaryResponseDTO
from analytics.application.ticket_analytics.dto.ticket_analytics_query_dto import TicketAnalyticsQueryDTO
from analytics.application.ticket_analytics.dto.ticket_distribution_query_dto import TicketDistributionQueryDTO
from analytics.application.ticket_analytics.exceptions.ticket_not_found_exception import TicketNotFound
from analytics.domain.ticket_analytics.entity.ticket_analytics_entity import TicketAnalyticsEntity
from analytics.infrastructure.persistence.sqlalchemy.models.ticket_analytics_model import TicketAnalyticsModel
from analytics.infrastructure.persistence.sqlalchemy.mappers.ticket_analytics_mapper import TicketAnalyticsMapper


class TicketAnalyticsRepository(ITicketAnalyticsRepository):

    def __init__(self, session):
        self.session = session

    async def get_by_ticket_id(self, ticket_id: str) -> TicketAnalyticsEntity | None:
        statemenet = select(TicketAnalyticsModel).where(TicketAnalyticsModel.ticket_id == ticket_id)

        result = await self.session.execute(statemenet)
        ticket = result.scalar_one_or_none()

        if ticket is None: return None

        return TicketAnalyticsMapper.to_domain(ticket)

    async def get_ticket_summary(
        self,
        query: TicketAnalyticsQueryDTO,
    ) -> TicketSummaryResponseDTO:

        statement = select(
            func.count(
                TicketAnalyticsModel.ticket_id
            ).label("total_tickets"),

            func.count(
                case(
                    (
                        TicketAnalyticsModel.current_status == "COMPLETED",
                        1,
                    )
                )
            ).label("resolved_tickets"),

            func.count(
                case(
                    (
                        TicketAnalyticsModel.current_status != "COMPLETED",
                        1,
                    )
                )
            ).label("unresolved_tickets"),
        )

        # Date filtering
        if query.start_date and query.end_date:

            start_datetime = datetime.combine(
                query.start_date,
                time.min,
                tzinfo=timezone.utc,
            )

            end_datetime = datetime.combine(
                query.end_date + timedelta(days=1),
                time.min,
                tzinfo=timezone.utc,
            )

            statement = statement.where(
                TicketAnalyticsModel.created_at >= start_datetime,
                TicketAnalyticsModel.created_at < end_datetime,
            )

        # Customer filtering
        if query.user_id:
            statement = statement.where(
                TicketAnalyticsModel.created_by == query.user_id
            )

        result = await self.session.execute(statement)

        row = result.one()

        return TicketSummaryResponseDTO(
            total_tickets=row.total_tickets or 0,
            resolved_tickets=row.resolved_tickets or 0,
            unresolved_tickets=row.unresolved_tickets or 0,
        )

    async def get_ticket_distribution(self, query: TicketDistributionQueryDTO) -> TicketDistributionResponseDTO:
        group_columns = {
            "status": TicketAnalyticsModel.current_status,
            "priority": TicketAnalyticsModel.priority,
            "category": TicketAnalyticsModel.category_id,
        }

        group_column = group_columns[query.group_by.value]

        statement = (
            select(
                group_column.label("name"),
                func.count(TicketAnalyticsModel.ticket_id).label("total"),
            )
            .group_by(group_column)
            .order_by(func.count(TicketAnalyticsModel.ticket_id).desc())
        )

        if query.start_date and query.end_date:

            start_datetime = datetime.combine(
                query.start_date,
                time.min,
                tzinfo=timezone.utc,
            )

            end_datetime = datetime.combine(
                query.end_date + timedelta(days=1),
                time.min,
                tzinfo=timezone.utc,
            )

            statement = statement.where(
                TicketAnalyticsModel.created_at >= start_datetime,
                TicketAnalyticsModel.created_at < end_datetime,
            )

        result = await self.session.execute(statement)

        rows = result.all()

        return TicketDistributionResponseDTO(
            group_by=query.group_by.value,
            items=[
                TicketDistributionDTO(
                    name=str(row.name),
                    total=row.total,
                )
                for row in rows
            ],
        )

    async def get_by_resolved_by(
        self,
        query: TicketAnalyticsQueryDTO,
    ) -> list[TicketAnalyticsDTO]:

        statement = select(TicketAnalyticsModel).where(
            TicketAnalyticsModel.resolved_by.is_not(None)
        )

        if query.user_id is not None:
            statement = statement.where(
                TicketAnalyticsModel.resolved_by == query.user_id
            )

        if query.start_date is not None and query.end_date is not None:
            statement = statement.where(
                cast(TicketAnalyticsModel.resolved_at, Date) >= query.start_date,
                cast(TicketAnalyticsModel.resolved_at, Date) <= query.end_date,
            )

        statement = statement.order_by(
            TicketAnalyticsModel.resolved_at.desc()
        )

        result = await self.session.execute(statement)
        tickets = result.scalars().all()

        return [
            TicketAnalyticsDTO.model_validate(ticket)
            for ticket in tickets
        ]

    async def save(self, entity: TicketAnalyticsEntity) -> None:

        payload = TicketAnalyticsMapper.to_model(entity)

        await self.session.merge(payload)
        await self.session.flush()

    def _to_analytics_response(self, ticket : TicketAnalyticsModel) -> TicketAnalyticsDTO : 
        return TicketAnalyticsDTO(
            ticket_id=ticket.ticket_id,
            category_id=ticket.category_id,
            created_by=ticket.created_by,
            priority=ticket.priority,
            current_status=ticket.current_status,
            created_at=ticket.created_at,
            resolved_at=ticket.resolved_at,
        )

