def register(client,email="student@example.com"):
    return client.post("/api/auth/register",json={"display_name":"Test Student","email":email,"password":"long-password-123"})
def test_register_login_logout(client):
    r=register(client);assert r.status_code==201
    assert client.get("/api/student/profile").status_code==200
    assert client.post("/api/auth/logout").status_code==200
    assert client.get("/api/student/profile").status_code==401
def test_duplicate_email(client):
    assert register(client).status_code==201
    assert register(client).status_code==409
def test_password_too_short(client):
    r=client.post("/api/auth/register",json={"display_name":"A","email":"a@b.com","password":"short"})
    assert r.status_code==400
