
def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={"username": "testuser", "password": "testpassword", "role": "admin"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data

def test_login_user(client):
    # Register first
    res = client.post(
        "/auth/register",
        json={"username": "loginuser", "password": "loginpassword", "role": "farmer"},
    )
    assert res.status_code == 200
    
    # Login
    response = client.post(
        "/auth/login",
        data={"username": "loginuser", "password": "loginpassword"},
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials(client):
    response = client.post(
        "/auth/login",
        data={"username": "wronguser", "password": "wrongpassword"},
    )
    assert response.status_code == 401
