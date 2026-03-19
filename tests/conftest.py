"""
Pytest configuration and fixtures for FastAPI backend tests.
Provides TestClient and isolated test data for each test.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def sample_activities():
    """
    Fixture that provides a fresh copy of the activities data for each test.
    Ensures test isolation by giving each test a clean slate.
    """
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        },
        "Basketball Team": {
            "description": "Competitive basketball training and tournaments",
            "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
            "max_participants": 15,
            "participants": ["james@mergington.edu"]
        },
        "Tennis Club": {
            "description": "Tennis skills development and friendly matches",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:00 PM",
            "max_participants": 16,
            "participants": ["grace@mergington.edu", "alex@mergington.edu"]
        },
        "Art Studio": {
            "description": "Painting, drawing, and visual art creation",
            "schedule": "Wednesdays, 3:30 PM - 5:00 PM",
            "max_participants": 18,
            "participants": ["isabella@mergington.edu"]
        },
        "Music Band": {
            "description": "Learn instruments and perform in concerts",
            "schedule": "Fridays, 4:00 PM - 5:30 PM",
            "max_participants": 25,
            "participants": ["marcus@mergington.edu", "lucy@mergington.edu"]
        },
        "Debate Club": {
            "description": "Improve public speaking and argumentation skills",
            "schedule": "Tuesdays, 3:30 PM - 5:00 PM",
            "max_participants": 20,
            "participants": ["noah@mergington.edu"]
        },
        "Science Olympiad": {
            "description": "Compete in science competitions and experiments",
            "schedule": "Thursdays, 4:00 PM - 5:30 PM",
            "max_participants": 15,
            "participants": ["ava@mergington.edu", "ethan@mergington.edu"]
        }
    }


@pytest.fixture
def client(monkeypatch, sample_activities):
    """
    Fixture that provides a TestClient with isolated activities data.
    Uses monkeypatch to replace the app's global activities dict with
    a fresh copy from sample_activities for each test.
    """
    # Replace the app's activities with our fresh copy
    import src.app
    monkeypatch.setattr(src.app, "activities", sample_activities)
    
    # Return a TestClient instance
    return TestClient(app)
