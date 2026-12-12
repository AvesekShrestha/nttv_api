from dataclasses import dataclass
from pydantic import BaseModel

class UserCreatedEvent(BaseModel):
    user_id:str
    email: str
    otp : str
