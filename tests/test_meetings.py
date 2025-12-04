import pytest
from datetime import datetime, timedelta
from uuid import uuid4


def test_create_meeting(client):
    """Test creating a meeting."""
    # Create organizer
    organizer_response = client.post(
        "/api/v1/users/",
        json={
            "email": "organizer@example.com",
            "full_name": "Meeting Organizer",
        }
    )
    organizer_id = organizer_response.json()["id"]
    
    # Create meeting
    start_time = datetime.utcnow() + timedelta(hours=1)
    end_time = start_time + timedelta(hours=1)
    
    response = client.post(
        "/api/v1/meetings/",
        json={
            "title": "Team Meeting",
            "description": "Weekly team sync",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "location": "Conference Room A",
            "organizer_id": organizer_id,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Team Meeting"
    assert data["organizer_id"] == organizer_id
    assert "id" in data


def test_create_meeting_invalid_time(client):
    """Test creating a meeting with invalid time range."""
    # Create organizer
    organizer_response = client.post(
        "/api/v1/users/",
        json={
            "email": "organizer@example.com",
            "full_name": "Meeting Organizer",
        }
    )
    organizer_id = organizer_response.json()["id"]
    
    # Try to create meeting with end time before start time
    start_time = datetime.utcnow() + timedelta(hours=2)
    end_time = start_time - timedelta(hours=1)
    
    response = client.post(
        "/api/v1/meetings/",
        json={
            "title": "Invalid Meeting",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "organizer_id": organizer_id,
        }
    )
    assert response.status_code == 400
    assert "Start time must be before end time" in response.json()["detail"]


def test_create_meeting_conflict(client):
    """Test creating a meeting with scheduling conflict."""
    # Create organizer
    organizer_response = client.post(
        "/api/v1/users/",
        json={
            "email": "organizer@example.com",
            "full_name": "Meeting Organizer",
        }
    )
    organizer_id = organizer_response.json()["id"]
    
    # Create first meeting
    start_time1 = datetime.utcnow() + timedelta(hours=1)
    end_time1 = start_time1 + timedelta(hours=1)
    
    client.post(
        "/api/v1/meetings/",
        json={
            "title": "Meeting 1",
            "start_time": start_time1.isoformat(),
            "end_time": end_time1.isoformat(),
            "organizer_id": organizer_id,
        }
    )
    
    # Try to create overlapping meeting
    start_time2 = start_time1 + timedelta(minutes=30)
    end_time2 = start_time2 + timedelta(hours=1)
    
    response = client.post(
        "/api/v1/meetings/",
        json={
            "title": "Meeting 2",
            "start_time": start_time2.isoformat(),
            "end_time": end_time2.isoformat(),
            "organizer_id": organizer_id,
        }
    )
    assert response.status_code == 409
    assert "Scheduling conflict detected" in response.json()["detail"]["message"]


def test_get_meeting(client):
    """Test getting a meeting by ID."""
    # Create organizer and meeting
    organizer_response = client.post(
        "/api/v1/users/",
        json={
            "email": "organizer@example.com",
            "full_name": "Meeting Organizer",
        }
    )
    organizer_id = organizer_response.json()["id"]
    
    start_time = datetime.utcnow() + timedelta(hours=1)
    end_time = start_time + timedelta(hours=1)
    
    create_response = client.post(
        "/api/v1/meetings/",
        json={
            "title": "Team Meeting",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "organizer_id": organizer_id,
        }
    )
    meeting_id = create_response.json()["id"]
    
    # Get meeting
    response = client.get(f"/api/v1/meetings/{meeting_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == meeting_id
    assert data["title"] == "Team Meeting"


def test_add_participant_to_meeting(client):
    """Test adding a participant to a meeting."""
    # Create organizer and user
    organizer_response = client.post(
        "/api/v1/users/",
        json={
            "email": "organizer@example.com",
            "full_name": "Meeting Organizer",
        }
    )
    organizer_id = organizer_response.json()["id"]
    
    user_response = client.post(
        "/api/v1/users/",
        json={
            "email": "participant@example.com",
            "full_name": "Meeting Participant",
        }
    )
    user_id = user_response.json()["id"]
    
    # Create meeting
    start_time = datetime.utcnow() + timedelta(hours=1)
    end_time = start_time + timedelta(hours=1)
    
    meeting_response = client.post(
        "/api/v1/meetings/",
        json={
            "title": "Team Meeting",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "organizer_id": organizer_id,
        }
    )
    meeting_id = meeting_response.json()["id"]
    
    # Add participant
    response = client.post(
        "/api/v1/participants/",
        json={
            "meeting_id": meeting_id,
            "user_id": user_id,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["meeting_id"] == meeting_id
    assert data["user_id"] == user_id
