from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid
from datetime import datetime


class Meeting(Base):
    """Meeting model for scheduled meetings with organizer and participants."""
    
    __tablename__ = "meetings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False, index=True)
    location = Column(String(255), nullable=True)
    organizer_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organizer = relationship(
        "User",
        back_populates="organized_meetings",
        foreign_keys=[organizer_id],
    )
    
    participants = relationship(
        "User",
        secondary="meeting_participants",
        back_populates="participated_meetings",
        viewonly=True,
    )
    
    meeting_participants = relationship(
        "MeetingParticipant",
        back_populates="meeting",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self):
        return f"<Meeting(id={self.id}, title={self.title}, start={self.start_time}, end={self.end_time})>"
