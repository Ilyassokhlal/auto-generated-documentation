
class TestAuth:
    def test_protected_endpoint_requires_token(self, client):
        response = client.post("/students/", json={
            "name": "No Auth",
            "email": "noauth@example.com",
            "grade_level": 6
        })
        assert response.status_code in (401, 403)
