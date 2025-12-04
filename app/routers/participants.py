from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Meeting, User, MeetingParticipant
from app.schemas import ParticipantCreate, ParticipantResponse
from app.services.conflict_checker import check_user_conflicts
from app.services.notifications import send_participant_added_notification
from uuid import UUID


router = APIRouter()


@router.post("/", response_model=ParticipantResponse)
def add_participant(
    participant: ParticipantCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Add a participant to a meeting with conflict detection."""
    # Verify meeting exists
    meeting = db.query(Meeting).filter(Meeting.id == participant.meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Verify user exists
    user = db.query(User).filter(User.id == participant.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if participant already exists
    existing = db.query(MeetingParticipant).filter(
        MeetingParticipant.meeting_id == participant.meeting_id,
        MeetingParticipant.user_id == participant.user_id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User is already a participant")
    
    # Check for conflicts for the user
    conflicts = check_user_conflicts(db, participant.user_id, meeting.start_time, meeting.end_time)
    if conflicts:
        conflict_details = [
            {"id": str(c.id), "title": c.title, "start": c.start_time, "end": c.end_time}
            for c in conflicts
        ]
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Participant has scheduling conflict",
                "conflicts": conflict_details,
            }
        )
    
    db_participant = MeetingParticipant(
        meeting_id=participant.meeting_id,
        user_id=participant.user_id,
    )
    db.add(db_participant)
    db.commit()
    db.refresh(db_participant)
    
    # Send notification
    send_participant_added_notification(background_tasks, meeting, user.email)
    
    return db_participant


@router.delete("/{participant_id}")
def remove_participant(
    participant_id: UUID,
    db: Session = Depends(get_db),
):
    """Remove a participant from a meeting."""
    participant = db.query(MeetingParticipant).filter(MeetingParticipant.id == participant_id).first()
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    db.delete(participant)
    db.commit()
    return {"message": "Participant removed successfully"}


@router.delete("/meeting/{meeting_id}/user/{user_id}")
def remove_participant_by_ids(
    meeting_id: UUID,
    user_id: UUID,
    db: Session = Depends(get_db),
):
    """Remove a participant from a meeting by meeting and user IDs."""
    participant = db.query(MeetingParticipant).filter(
        MeetingParticipant.meeting_id == meeting_id,
        MeetingParticipant.user_id == user_id,
    ).first()
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    db.delete(participant)
    db.commit()
    return {"message": "Participant removed successfully"}
