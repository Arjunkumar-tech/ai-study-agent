def test_boards_and_classes(client):
    assert len(client.get("/api/academics/boards").json["boards"])>=20
    assert client.get("/api/academics/classes").json["classes"]==[9,10,11,12]
def test_ai_missing_key_is_not_fake_answer(client):
    client.post("/api/auth/register",json={"display_name":"Student","email":"x@example.com","password":"long-password-123"})
    r=client.post("/api/tutor/chat",json={"message":"Explain photosynthesis"})
    assert r.status_code==503
    assert "not configured" in r.json["error"]
