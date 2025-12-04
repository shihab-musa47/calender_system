from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from uuid import UUID


class ParticipantInMeeting(BaseModel):
    """Nested participant schema for meeting response."""
    id: UUID = Field(..., description="User unique identifier")
    email: str = Field(..., description="User email")
    full_name: str = Field(..., description="User full name")
    
    class Config:
        from_attributes = True


class MeetingBase(BaseModel):
    """Base meeting schema."""
    title: str = Field(..., min_length=1, max_length=255, description="Meeting title")
    description: Optional[str] = Field(None, description="Meeting description")
    start_time: datetime = Field(..., description="Meeting start time (ISO 8601)")
    end_time: datetime = Field(..., description="Meeting end time (ISO 8601)")
    location: Optional[str] = Field(None, max_length=255, description="Meeting location")


class MeetingCreate(MeetingBase):
    """Schema for creating a new meeting."""
    organizer_id: UUID = Field(..., description="Organizer user ID")


class MeetingUpdate(BaseModel):
    """Schema for updating meeting information."""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Meeting title")
    description: Optional[str] = Field(None, description="Meeting description")
    start_time: Optional[datetime] = Field(None, description="Meeting start time (ISO 8601)")
    end_time: Optional[datetime] = Field(None, description="Meeting end time (ISO 8601)")
    location: Optional[str] = Field(None, max_length=255, description="Meeting location")


class MeetingResponse(MeetingBase):
    """Schema for meeting response."""
    id: UUID = Field(..., description="Meeting unique identifier")
    organizer_id: UUID = Field(..., description="Organizer user ID")
    created_at: datetime = Field(..., description="Meeting creation timestamp")
    updated_at: datetime = Field(..., description="Meeting last update timestamp")
    participants: List[ParticipantInMeeting] = Field(default_factory=list, description="List of participants")
    
    class Config:
        from_attributes = True
