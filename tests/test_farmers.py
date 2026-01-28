
def test_create_farmer(client):
    # 1. Login as Admin
    client.post("/auth/register", json={"username": "admin", "password": "password", "role": "admin"})
    login_res = client.post("/auth/login", data={"username": "admin", "password": "password"})
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Farmer
    response = client.post(
        "/farmers",
        json={
            "name": "John Doe",
            "father_name": "Senior Doe",
            "village": "Smallville",
            "mobile_number": "9876543210",
            "total_land_area": 5.5,
            "crop_type": "Wheat"
        },
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["id"] is not None

def test_get_farmers(client):
    # 1. Login
    client.post("/auth/register", json={"username": "admin", "password": "password", "role": "admin"})
    login_res = client.post("/auth/login", data={"username": "admin", "password": "password"})
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # 2. Create a farmer
    client.post(
        "/farmers",
        json={
            "name": "Jane Doe",
            "father_name": "Papa Doe",
            "village": "Metropolis",
            "mobile_number": "1234567890",
            "total_land_area": 10.0,
            "crop_type": "Rice"
        },
        headers=headers
    )

    # 3. Get Farmers
    response = client.get("/farmers", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == "Jane Doe"
