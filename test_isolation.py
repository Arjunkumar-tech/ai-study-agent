def make(client,email):
    return client.post("/api/auth/register",json={"display_name":"Student","email":email,"password":"long-password-123"})
def test_student_cannot_read_other_conversation(app,client):
    from app import db
    from app.models import Conversation
    make(client,"a@example.com")
    with app.app_context():
        from app.models import Student
        a=Student.query.filter_by(email="a@example.com").first()
        c=Conversation(student_id=a.id,title="Private");db.session.add(c);db.session.commit();cid=c.id
    client.post("/api/auth/logout")
    make(client,"b@example.com")
    assert client.get(f"/api/tutor/conversations/{cid}").status_code==404
