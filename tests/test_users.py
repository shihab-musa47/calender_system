import pytest
from uuid import uuid4
from app.models import User


def test_create_user(client):
    """Test creating a new user."""
    response = client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Doe",
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "john@example.com"
    assert data["full_name"] == "John Doe"
    assert "id" in data
    assert data["is_active"] is True


def test_create_user_duplicate_email(client):
    """Test creating a user with duplicate email."""
    # Create first user
    client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Doe",
        }
    )
    
    # Try to create user with same email
    response = client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Smith",
        }
    )
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


def test_get_user(client):
    """Test getting a user by ID."""
    # Create user
    create_response = client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Doe",
        }
    )
    user_id = create_response.json()["id"]
    
    # Get user
    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["email"] == "john@example.com"


def test_get_nonexistent_user(client):
    """Test getting a nonexistent user."""
    response = client.get(f"/api/v1/users/{uuid4()}")
    assert response.status_code == 404
    assert "User not found" in response.json()["detail"]


def test_list_users(client):
    """Test listing users with pagination."""
    # Create multiple users
    for i in range(3):
        client.post(
            "/api/v1/users/",
            json={
                "email": f"user{i}@example.com",
                "full_name": f"User {i}",
            }
        )
    
    # List users
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3


def test_update_user(client):
    """Test updating a user."""
    # Create user
    create_response = client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Doe",
        }
    )
    user_id = create_response.json()["id"]
    
    # Update user
    response = client.put(
        f"/api/v1/users/{user_id}",
        json={
            "full_name": "Jane Doe",
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Jane Doe"
    assert data["email"] == "john@example.com"


def test_delete_user(client):
    """Test deleting a user."""
    # Create user
    create_response = client.post(
        "/api/v1/users/",
        json={
            "email": "john@example.com",
            "full_name": "John Doe",
        }
    )
    user_id = create_response.json()["id"]
    
    # Delete user
    response = client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert "User deleted successfully" in response.json()["message"]
    
    # Verify user is deleted
    get_response = client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404
