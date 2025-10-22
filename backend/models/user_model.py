from database.db_connect import db
from sqlalchemy import Integer, String, Column, Text
import json

class User(db.Model):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(120), unique=True, nullable=False)
    password = Column(String(120), nullable=False)
    # store allergies as JSON text: ["milk","nuts"]
    allergies = Column(Text, nullable=True)

    def set_allergies(self, allergy_list):
        self.allergies = json.dumps(allergy_list)

    def get_allergies(self):
        if not self.allergies:
            return []
        return json.loads(self.allergies)

    def to_dict(self):
        return {"id": self.id, "email": self.email, "allergies": self.get_allergies()}
