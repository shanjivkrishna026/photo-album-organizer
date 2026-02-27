from datetime import datetime
from pydantic import BaseModel


class DateGroupResponse(BaseModel):
    """DateGroup response schema"""
    id: str
    year: int
    month: int
    display_order: int
    created_at: datetime

    class Config:
        from_attributes = True
