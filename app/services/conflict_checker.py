from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import Meeting
from uuid import UUID
from datetime import datetime


def check_user_conflicts(
    db: Session,
    user_id: UUID,
    start_time: datetime,
    end_time: datetime,
    exclude_meeting_id: UUID = None,
) -> list[Meeting]:
    """
    Check for scheduling conflicts for a user during the specified time range.
    
    Args:
        db: Database session
        user_id: User ID to check conflicts for
        start_time: Meeting start time
        end_time: Meeting end time
        exclude_meeting_id: Meeting ID to exclude from conflict check (for updates)
    
    Returns:
        List of conflicting meetings
    """
    # Query for meetings organized by the user that overlap with the new time
    organized_conflicts = db.query(Meeting).filter(
        and_(
            Meeting.organizer_id == user_id,
            Meeting.start_time < end_time,
            Meeting.end_time > start_time,
        )
    )
    
    if exclude_meeting_id:
        organized_conflicts = organized_conflicts.filter(Meeting.id != exclude_meeting_id)
    
    organized_conflicts_list = organized_conflicts.all()
    
    # Query for meetings where the user is a participant that overlap with the new time
    from app.models import MeetingParticipant
    participant_meeting_ids = db.query(MeetingParticipant.meeting_id).filter(
        MeetingParticipant.user_id == user_id
    ).all()
    
    participant_meeting_ids = [mp[0] for mp in participant_meeting_ids]
    
    participant_conflicts = []
    if participant_meeting_ids:
        participant_conflicts = db.query(Meeting).filter(
            and_(
                Meeting.id.in_(participant_meeting_ids),
                Meeting.start_time < end_time,
                Meeting.end_time > start_time,
            )
        )
        
        if exclude_meeting_id:
            participant_conflicts = participant_conflicts.filter(Meeting.id != exclude_meeting_id)
        
        participant_conflicts = participant_conflicts.all()
    
    # Combine and deduplicate conflicts
    all_conflicts = list(set(organized_conflicts_list + participant_conflicts))
    return all_conflicts


def check_conflicts_for_meeting_time(
    db: Session,
    user_id: UUID,
    start_time: datetime,
    end_time: datetime,
) -> bool:
    """
    Simple boolean check for any conflicts.
    
    Args:
        db: Database session
        user_id: User ID
        start_time: Meeting start time
        end_time: Meeting end time
    
    Returns:
        True if conflicts exist, False otherwise
    """
    conflicts = check_user_conflicts(db, user_id, start_time, end_time)
    return len(conflicts) > 0
