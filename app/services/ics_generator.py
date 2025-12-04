from ics import Calendar, Event
from app.models import Meeting
from datetime import datetime
from uuid import UUID


def generate_meeting_ics(meeting: Meeting) -> str:
    """
    Generate ICS calendar format for a single meeting.
    
    Args:
        meeting: Meeting model instance
    
    Returns:
        ICS calendar content as string
    """
    calendar = Calendar()
    
    event = Event(
        name=meeting.title,
        description=meeting.description or "",
        location=meeting.location or "",
        begin=meeting.start_time,
        end=meeting.end_time,
        uid=str(meeting.id),
    )
    
    # Add organizer
    event.organizer = meeting.organizer.email
    
    # Add participants
    for participant in meeting.participants:
        event.attendees.add(participant.email)
    
    calendar.events.add(event)
    
    return calendar.serialize()


def generate_calendar_ics(meetings: list[Meeting]) -> str:
    """
    Generate ICS calendar format for multiple meetings.
    
    Args:
        meetings: List of Meeting model instances
    
    Returns:
        ICS calendar content as string
    """
    calendar = Calendar()
    
    for meeting in meetings:
        event = Event(
            name=meeting.title,
            description=meeting.description or "",
            location=meeting.location or "",
            begin=meeting.start_time,
            end=meeting.end_time,
            uid=str(meeting.id),
        )
        
        # Add organizer
        event.organizer = meeting.organizer.email
        
        # Add participants
        for participant in meeting.participants:
            event.attendees.add(participant.email)
        
        calendar.events.add(event)
    
    return calendar.serialize()
