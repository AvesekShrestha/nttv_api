from dataclasses import dataclass

from notification.domain.shared.entity import Entity


@dataclass
class AggregrateRoot[Id](Entity[Id]):
    pass
