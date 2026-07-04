
class TestCreateStudent:
    """Tests for POST /students"""

    def test_create_student_success(self, client, auth_headers):
        response = client.post("/students", json={
            "name": "Test Student",
            "email": "test@student.com",
            "grade_level": 6
        }, headers = auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Student"
        assert data["email"] == "test@student.com"
        assert data["grade_level"] == 6
        assert "id" in data

    def test_create_student_invalid_name(self, client, auth_headers):
        response = client.post("/students", json={"name": "", "email": "test@student.com", "grade_level": 6}, headers=auth_headers)
        assert response.status_code == 422

    def test_create_student_invalid_email(self, client, auth_headers):
        response = client.post("/students", json={"name": "Test Student", "email": "", "grade_level": 6}, headers=auth_headers)
        assert response.status_code == 422


class TestReadStudents:
    """Tests for GET /students and GET /students/{id}"""
    def test_list_students_empty(self, client):
        response = client.get("/students/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_students_with_data(self, client, sample_student):
        response = client.get(f"/students/")
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_get_student_by_id_found(self, client, sample_student):
        response = client.get(f"/students/{sample_student['id']}")
        assert response.status_code == 200
        assert response.json()["name"] == "Test Student"

    def test_get_student_by_id_not_found(self, client):
        response = client.get(f"/students/9999")
        assert response.status_code == 404


class TestUpdateStudent:
    """Tests for PUT /students/{id}"""
    def test_full_update_student_success(self, client, sample_student, auth_headers):
        response = client.put(f"/students/{sample_student['id']}", json={
            "name": "Updated Student",
            "email": "updated@student.com",
            "grade_level": 6
            }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Student"
        assert data["email"] == "updated@student.com"

    def test_full_update_student_not_found(self, client, auth_headers):
        response = client.put("/students/9999", json={
            "name": "Updated Student",
            "email": "updated@student.com",
            "grade_level": 6
        }, headers=auth_headers)
        assert response.status_code == 404

    def test_partial_update_student_success(self, client, sample_student, auth_headers):
        response = client.patch(f"/students/{sample_student['id']}", json={
            "email": "updated@student.com"
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "updated@student.com"

    def test_partial_update_student_not_found(self, client, auth_headers):
        response = client.patch("/students/9999", json={
            "email": "updated@student.com"
        }, headers=auth_headers)
        assert response.status_code == 404

class TestDeleteStudent:
    """Tests for DELETE /students/{id}"""
    def test_delete_student(self, client, sample_student, auth_headers):
        client.patch(f"/students/{sample_student['id']}", json={"is_enrolled": False}, headers=auth_headers)
        response = client.delete(f"/students/{sample_student['id']}", headers=auth_headers)
        assert response.status_code == 204
        # Verifying it is gone
        response = client.get(f"/students/{sample_student['id']}")
        assert response.status_code == 404

    def test_delete_nonexistent_student(self, client, auth_headers):
        response = client.delete("/students/9999", headers=auth_headers)
        assert response.status_code == 404
