from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


class ParticipantBase(BaseModel):
    """Base participant schema."""
    meeting_id: UUID = Field(..., description="Meeting unique identifier")
    user_id: UUID = Field(..., description="User unique identifier")


class ParticipantCreate(ParticipantBase):
    """Schema for adding a participant to a meeting."""
    pass


class ParticipantResponse(ParticipantBase):
    """Schema for participant response."""
    id: UUID = Field(..., description="Participant unique identifier")
    created_at: datetime = Field(..., description="Participant creation timestamp")
    
    class Config:
        from_attributes = True
