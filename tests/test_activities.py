"""
Tests for activity management endpoints.
All tests follow the AAA (Arrange-Act-Assert) pattern.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_all_activities_success(self, client):
        """
        Test retrieving all activities.
        
        Arrange: Setup complete
        Act: Send GET request to /activities
        Assert: Verify 200 status and all activities returned
        """
        # Arrange: Test client is ready via fixture
        
        # Act: Get all activities
        response = client.get("/activities")
        
        # Assert: Status is 200 and response contains all activities
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 9  # 9 activities in sample data
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Science Olympiad" in data

    def test_get_activities_returns_correct_structure(self, client):
        """
        Test that each activity has required fields.
        
        Arrange: Setup complete
        Act: Retrieve activities
        Assert: Verify each activity has description, schedule, max_participants, participants
        """
        # Arrange: Test client is ready via fixture
        
        # Act: Get all activities
        response = client.get("/activities")
        data = response.json()
        
        # Assert: Each activity has required fields
        for activity_name, activity_data in data.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_returns_participants(self, client):
        """
        Test that participants are returned in activity data.
        
        Arrange: Setup complete
        Act: Retrieve activities
        Assert: Verify participants are populated correctly
        """
        # Arrange: Test client is ready via fixture
        
        # Act: Get all activities
        response = client.get("/activities")
        data = response.json()
        
        # Assert: Chess Club has Michael and Daniel as participants
        chess_club = data["Chess Club"]
        assert len(chess_club["participants"]) == 2
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_success(self, client):
        """
        Test successful signup for an activity.
        
        Arrange: Setup test data with new email
        Act: Send POST signup request
        Assert: Verify 200 status and participant added to activity
        """
        # Arrange: Prepare new email not in Programming Class
        activity_name = "Programming Class"
        new_email = "newstudent@mergington.edu"
        
        # Act: Sign up for activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # Assert: Status is 200 and success message returned
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert new_email in data["message"]
        assert activity_name in data["message"]
        
        # Verify participant was actually added
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert new_email in activities[activity_name]["participants"]

    def test_signup_activity_not_found(self, client):
        """
        Test signup fails when activity doesn't exist.
        
        Arrange: Use non-existent activity name
        Act: Send POST signup request
        Assert: Verify 404 error returned
        """
        # Arrange: Non-existent activity
        activity_name = "Non-Existent Activity"
        email = "student@mergington.edu"
        
        # Act: Attempt to sign up
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert: Status is 404 and error message returned
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_signup_already_registered(self, client):
        """
        Test signup fails when student is already registered.
        
        Arrange: Use email already in activity participants
        Act: Send POST signup request with existing email
        Assert: Verify 400 error returned
        """
        # Arrange: Michael is already registered for Chess Club
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"
        
        # Act: Try to sign up again
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # Assert: Status is 400 and error message returned
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already signed up" in data["detail"].lower()

    def test_signup_multiple_students_same_activity(self, client):
        """
        Test multiple students can sign up for same activity.
        
        Arrange: Two different emails not in activity
        Act: Sign up both emails
        Assert: Both are added to participants
        """
        # Arrange: Two new students
        activity_name = "Art Studio"
        email1 = "student1@mergington.edu"
        email2 = "student2@mergington.edu"
        
        # Act: Sign up first student
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email1}
        )
        assert response1.status_code == 200
        
        # Act: Sign up second student
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email2}
        )
        
        # Assert: Both successful and both in participants
        assert response2.status_code == 200
        activities_response = client.get("/activities")
        activities = activities_response.json()
        participants = activities[activity_name]["participants"]
        assert email1 in participants
        assert email2 in participants

    def test_signup_same_student_different_activities(self, client):
        """
        Test same student can sign up for multiple activities.
        
        Arrange: Same email for two different activities
        Act: Sign up for both activities
        Assert: Student appears in both activities
        """
        # Arrange: One student, two activities
        student_email = "versatile@mergington.edu"
        activity1 = "Chess Club"
        activity2 = "Music Band"
        
        # Act: Sign up for first activity
        response1 = client.post(
            f"/activities/{activity1}/signup",
            params={"email": student_email}
        )
        assert response1.status_code == 200
        
        # Act: Sign up for second activity
        response2 = client.post(
            f"/activities/{activity2}/signup",
            params={"email": student_email}
        )
        
        # Assert: Both signups successful
        assert response2.status_code == 200
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert student_email in activities[activity1]["participants"]
        assert student_email in activities[activity2]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""

    def test_unregister_success(self, client):
        """
        Test successful unregistration from activity.
        
        Arrange: Use email registered in an activity
        Act: Send DELETE unregister request
        Assert: Verify 200 status and participant removed
        """
        # Arrange: Michael is registered for Chess Club
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        initial_count = len(
            client.get("/activities").json()[activity_name]["participants"]
        )
        
        # Act: Unregister from activity
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert: Status is 200 and success message
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Unregistered" in data["message"]
        
        # Verify participant was actually removed
        activities_response = client.get("/activities")
        final_count = len(
            activities_response.json()[activity_name]["participants"]
        )
        assert final_count == initial_count - 1
        assert email not in activities_response.json()[activity_name]["participants"]

    def test_unregister_activity_not_found(self, client):
        """
        Test unregister fails when activity doesn't exist.
        
        Arrange: Use non-existent activity name
        Act: Send DELETE request
        Assert: Verify 404 error returned
        """
        # Arrange: Non-existent activity
        activity_name = "Non-Existent Activity"
        email = "student@mergington.edu"
        
        # Act: Attempt to unregister
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert: Status is 404 and error message returned
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_unregister_not_registered(self, client):
        """
        Test unregister fails when student is not registered.
        
        Arrange: Use email not in activity
        Act: Send DELETE unregister request
        Assert: Verify 400 error returned
        """
        # Arrange: Email not registered for Tennis Club
        activity_name = "Tennis Club"
        unregistered_email = "notregistered@mergington.edu"
        
        # Act: Try to unregister
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": unregistered_email}
        )
        
        # Assert: Status is 400 and error message returned
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "not registered" in data["detail"].lower()

    def test_unregister_then_signup_again(self, client):
        """
        Test student can signup again after unregistering.
        
        Arrange: Register and unregister from activity
        Act: Register again
        Assert: Successfully re-registered
        """
        # Arrange: Daniel is in Debate Club initially
        activity_name = "Debate Club"
        email = "noah@mergington.edu"
        
        # Act: Unregister
        response1 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        assert response1.status_code == 200
        
        # Verify removal
        assert email not in client.get("/activities").json()[activity_name]["participants"]
        
        # Act: Sign up again
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert: Successfully re-registered
        assert response2.status_code == 200
        assert email in client.get("/activities").json()[activity_name]["participants"]

    def test_unregister_multiple_students_same_activity(self, client):
        """
        Test unregistering one student doesn't affect others.
        
        Arrange: Activity with multiple students, first unregister one
        Act: Remove first student
        Assert: Other students remain registered
        """
        # Arrange: Get initial state of Chess Club
        activity_name = "Chess Club"
        activities = client.get("/activities").json()
        initial_participants = activities[activity_name]["participants"].copy()
        
        # Act: Unregister one participant
        email_to_remove = initial_participants[0]
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email_to_remove}
        )
        
        # Assert: One removed, others remain
        assert response.status_code == 200
        updated_participants = client.get("/activities").json()[activity_name]["participants"]
        assert email_to_remove not in updated_participants
        
        # Other participant should still be there
        for email in initial_participants:
            if email != email_to_remove:
                assert email in updated_participants
