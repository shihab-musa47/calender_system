from icalendar import Calendar, Event, vCalAddress, vText
from app.models import Meeting
from datetime import datetime


def _ensure_datetime(dt):
    if isinstance(dt, str):
        # Let datetime parsing be handled by the models/schemas normally; fallback
        return datetime.fromisoformat(dt)
    return dt


def generate_meeting_ics(meeting: Meeting) -> str:
    """Generate ICS calendar content for a single meeting using icalendar.

    Args:
        meeting: Meeting model instance

    Returns:
        ICS content as a UTF-8 string
    """
    cal = Calendar()
    cal.add('prodid', '-//Meeting Scheduler//alphanet//')
    cal.add('version', '2.0')

    ev = Event()
    ev.add('uid', str(meeting.id))
    ev.add('summary', meeting.title)
    if meeting.description:
        ev.add('description', meeting.description)
    if meeting.location:
        ev.add('location', vText(meeting.location))

    start = _ensure_datetime(meeting.start_time)
    end = _ensure_datetime(meeting.end_time)
    ev.add('dtstart', start)
    ev.add('dtend', end)

    # Organizer
    try:
        if meeting.organizer and getattr(meeting.organizer, 'email', None):
            organizer = vCalAddress(f'MAILTO:{meeting.organizer.email}')
            organizer.params['cn'] = vText(getattr(meeting.organizer, 'full_name', ''))
            ev['organizer'] = organizer
    except Exception:
        pass

    # Attendees
    try:
        for p in getattr(meeting, 'participants', []) or []:
            if getattr(p, 'email', None):
                attendee = vCalAddress(f'MAILTO:{p.email}')
                attendee.params['cn'] = vText(getattr(p, 'full_name', ''))
                attendee.params['role'] = vText('REQ-PARTICIPANT')
                ev.add('attendee', attendee)
    except Exception:
        pass

    cal.add_component(ev)
    return cal.to_ical().decode('utf-8')


def generate_calendar_ics(meetings: list[Meeting]) -> str:
    cal = Calendar()
    cal.add('prodid', '-//Meeting Scheduler//alphanet//')
    cal.add('version', '2.0')

    for meeting in meetings:
        ev = Event()
        ev.add('uid', str(meeting.id))
        ev.add('summary', meeting.title)
        if meeting.description:
            ev.add('description', meeting.description)
        if meeting.location:
            ev.add('location', vText(meeting.location))

        start = _ensure_datetime(meeting.start_time)
        end = _ensure_datetime(meeting.end_time)
        ev.add('dtstart', start)
        ev.add('dtend', end)

        try:
            if meeting.organizer and getattr(meeting.organizer, 'email', None):
                organizer = vCalAddress(f'MAILTO:{meeting.organizer.email}')
                organizer.params['cn'] = vText(getattr(meeting.organizer, 'full_name', ''))
                ev['organizer'] = organizer
        except Exception:
            pass

        try:
            for p in getattr(meeting, 'participants', []) or []:
                if getattr(p, 'email', None):
                    attendee = vCalAddress(f'MAILTO:{p.email}')
                    attendee.params['cn'] = vText(getattr(p, 'full_name', ''))
                    attendee.params['role'] = vText('REQ-PARTICIPANT')
                    ev.add('attendee', attendee)
        except Exception:
            pass

        cal.add_component(ev)

    return cal.to_ical().decode('utf-8')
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
