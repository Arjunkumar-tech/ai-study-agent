from app import db
from app.models import Board
BOARDS = [
("CBSE","CBSE"),("CISCE","CISCE (ICSE / ISC)"),("MPBSE","Madhya Pradesh Board"),
("UPMSP","Uttar Pradesh Board"),("MSBSHSE","Maharashtra Board"),("RBSE","Rajasthan Board"),
("BSEB","Bihar Board"),("WBBSE","West Bengal Board"),("DGE-TN","Tamil Nadu Board"),
("KSEAB","Karnataka Board"),("KBPE","Kerala Board"),("BIEAP","Andhra Pradesh Board"),
("TGBIE","Telangana Board"),("GSEB","Gujarat Board"),("PSEB","Punjab Board"),
("HBSE","Haryana Board"),("BSE-ODISHA","Odisha Board"),("SEBA","Assam Board"),
("CGBSE","Chhattisgarh Board"),("JAC","Jharkhand Board"),("UBSE","Uttarakhand Board"),
("JKBOSE","Jammu and Kashmir Board"),("NIOS","NIOS")
]
def seed_boards():
    for code, name in BOARDS:
        if not Board.query.filter_by(code=code).first():
            db.session.add(Board(code=code, name=name))
    db.session.commit()
