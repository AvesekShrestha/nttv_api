from enum import StrEnum

class AssignmentType(StrEnum):
    DISPATCH = "DISPATCH"
    FORWARD = "FORWARD"
    ESCALATE = "ESCALATE"
    COMPLETE = "COMPLETE"

    @classmethod
    def from_string(cls, value: str) -> AssignmentType:
        return cls(value.strip().upper())
