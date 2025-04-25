from flask_sqlalchemy import SQLAlchemy
from db import db

class StatusLookup(db.Model):
    __tablename__ = 'status_lookup'

    status_id = db.Column(db.Integer, primary_key=True)
    status_description = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return f"<Status {self.status_id}: {self.status_description}>"


class UserStatus(db.Model):
    __tablename__ = 'user_status'

    username = db.Column(db.String(255), primary_key=True)
    status_id = db.Column(db.Integer, db.ForeignKey('status_lookup.status_id'), nullable=False)
    last_changed_timestamp = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    status = db.relationship('StatusLookup', backref='users', lazy=True)

    @classmethod
    def find_by_username(cls, username):
        return cls.query.filter_by(username=username).first()

    def set_status(self, new_status_id):
        self.status_id = new_status_id
        self.last_changed_timestamp = db.func.now()

    def __repr__(self):
        return f"<UserStatus {self.username}: Status {self.status_id} at {self.last_changed_timestamp}>"
