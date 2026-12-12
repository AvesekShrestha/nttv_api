from dataclasses import dataclass
from pydantic import BaseModel

class OTPResendEvent(BaseModel):
    user_id : str
    email: str
    otp : str
