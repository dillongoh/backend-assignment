from fastapi.testclient import TestClient
from main import app

#Helper to create a new contact
def create_contact(client, name="John Doe", email="john@example.com", phone="12345678"):
    payload = {"name": name, "email": email, "phone": phone}
    response = client.post("/contacts", json=payload)
    return response

# Test GET non-existent contact
def test_get_nonexistent_contact():
    with TestClient(app) as client:
        response = client.get("/contacts/99999")
        assert response.status_code == 404
        assert response.json() == {"detail": "contact not found"}

# Test POST and DELETE contact
def test_add_delete_contact():
    with TestClient(app) as client:
        # Add contact
        post_response = create_contact(client)
        assert post_response.status_code == 201
        data = post_response.json()
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["phone"] == "12345678"
        contact_id = data["id"]

        # Get contact
        get_response = client.get(f"/contacts/{contact_id}")
        assert get_response.status_code == 200
        get_data = get_response.json()
        assert get_data == data

        # Delete contact
        delete_response = client.delete(f"/contacts/{contact_id}")
        assert delete_response.status_code == 204

        # Confirm it no longer exists
        get_response = client.get(f"/contacts/{contact_id}")
        assert get_response.status_code == 404


# Test invalid email format
def test_add_contact_invalid_email():
    with TestClient(app) as client:
        payload = {"name": "Jane Doe", "email": "invalid-email", "phone": "12345678"}
        response = client.post("/contacts", json=payload)
        assert response.status_code == 422  # Unprocessable Entity

# Test invalid phone format
def test_add_contact_invalid_phone():
    with TestClient(app) as client:
        payload = {"name": "Jane Doe", "email": "janedoe@email.com", "phone": "invalid-phone"}
        response = client.post("/contacts", json=payload)
        assert response.status_code == 422  # Unprocessable Entity

# Test DELETE non-existent contact
def test_delete_nonexistent_contact():
    with TestClient(app) as client:
        response = client.delete("/contacts/99999")
        assert response.status_code == 404
        assert response.json() == {"detail": "contact not found"}

