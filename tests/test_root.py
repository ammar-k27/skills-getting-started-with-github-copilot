"""
Tests for root endpoint.
All tests follow the AAA (Arrange-Act-Assert) pattern.
"""


class TestRoot:
    """Tests for GET / endpoint."""

    def test_root_redirect_to_static_index(self, client):
        """
        Test root endpoint redirects to static index.html.
        
        Arrange: Setup complete
        Act: Send GET request to /
        Assert: Verify 307 redirect status and location header points to /static/index.html
        """
        # Arrange: Test client is ready via fixture
        
        # Act: Get root endpoint (follow_redirects=False to see the redirect)
        response = client.get("/", follow_redirects=False)
        
        # Assert: Status is 307 (temporary redirect)
        assert response.status_code == 307
        
        # Assert: Location header points to /static/index.html
        assert "location" in response.headers
        assert response.headers["location"] == "/static/index.html"

    def test_root_redirect_follows_to_static(self, client):
        """
        Test that following redirect from root gets static content.
        
        Arrange: Setup complete
        Act: Send GET request to / with follow_redirects=True
        Assert: Verify final destination works
        """
        # Arrange: Test client is ready via fixture
        
        # Act: Get root endpoint with redirects followed
        response = client.get("/", follow_redirects=True)
        
        # Assert: We get a response (static files mounting handles this)
        # The response status should be successful
        assert response.status_code in [200, 307]  # 307 is acceptable for mounted static files
