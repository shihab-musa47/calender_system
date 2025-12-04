from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database import get_db
from app.models import Meeting, User
from app.schemas import MeetingCreate, MeetingUpdate, MeetingResponse
from app.services.conflict_checker import check_user_conflicts
#from app.services.ics_generator import generate_meeting_ics
from app.services.notifications import send_meeting_notification
from typing import List
from uuid import UUID
from starlette.responses import Response


router = APIRouter()


@router.get("/", response_model=List[MeetingResponse])
def list_meetings(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
):
    """Get all meetings with pagination."""
    meetings = db.query(Meeting).order_by(desc(Meeting.created_at)).offset(skip).limit(limit).all()
    return meetings


@router.get("/{meeting_id}", response_model=MeetingResponse)
def get_meeting(meeting_id: UUID, db: Session = Depends(get_db)):
    """Get a specific meeting by ID."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


# @router.get("/{meeting_id}/export")
# def export_meeting_ics(meeting_id: UUID, db: Session = Depends(get_db)):
#     """Export a meeting as ICS calendar file."""
#     meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
#     if not meeting:
#         raise HTTPException(status_code=404, detail="Meeting not found")
    
#     ics_content = generate_meeting_ics(meeting)
#     return Response(
#         content=ics_content,
#         media_type="text/calendar",
#         headers={"Content-Disposition": f"attachment; filename=meeting_{meeting_id}.ics"},
#     )


@router.post("/", response_model=MeetingResponse)
def create_meeting(
    meeting: MeetingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Create a new meeting with conflict detection."""
    # Verify organizer exists
    organizer = db.query(User).filter(User.id == meeting.organizer_id).first()
    if not organizer:
        raise HTTPException(status_code=404, detail="Organizer not found")
    
    # Validate time
    if meeting.start_time >= meeting.end_time:
        raise HTTPException(status_code=400, detail="Start time must be before end time")
    
    # Check for conflicts
    conflicts = check_user_conflicts(db, meeting.organizer_id, meeting.start_time, meeting.end_time)
    if conflicts:
        conflict_details = [
            {"id": str(c.id), "title": c.title, "start": c.start_time, "end": c.end_time}
            for c in conflicts
        ]
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Scheduling conflict detected",
                "conflicts": conflict_details,
            }
        )
    
    db_meeting = Meeting(
        title=meeting.title,
        description=meeting.description,
        start_time=meeting.start_time,
        end_time=meeting.end_time,
        location=meeting.location,
        organizer_id=meeting.organizer_id,
    )
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    
    # Send notification
    send_meeting_notification(background_tasks, db_meeting, event_type="created")
    
    return db_meeting


@router.put("/{meeting_id}", response_model=MeetingResponse)
def update_meeting(
    meeting_id: UUID,
    meeting_update: MeetingUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Update meeting details."""
    db_meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # If time is being updated, check for conflicts
    if meeting_update.start_time or meeting_update.end_time:
        new_start = meeting_update.start_time or db_meeting.start_time
        new_end = meeting_update.end_time or db_meeting.end_time
        
        if new_start >= new_end:
            raise HTTPException(status_code=400, detail="Start time must be before end time")
        
        conflicts = check_user_conflicts(
            db,
            db_meeting.organizer_id,
            new_start,
            new_end,
            exclude_meeting_id=meeting_id,
        )
        if conflicts:
            raise HTTPException(status_code=409, detail="Scheduling conflict detected")
    
    update_data = meeting_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_meeting, field, value)
    
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    
    # Send notification
    send_meeting_notification(background_tasks, db_meeting, event_type="updated")
    
    return db_meeting


@router.delete("/{meeting_id}")
def delete_meeting(meeting_id: UUID, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Delete a meeting."""
    db_meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not db_meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Send notification before deletion
    send_meeting_notification(background_tasks, db_meeting, event_type="deleted")
    
    db.delete(db_meeting)
    db.commit()
    return {"message": "Meeting deleted successfully"}
