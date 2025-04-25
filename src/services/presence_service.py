from flask import request, jsonify
import jwt
from datetime import datetime
from models.status import UserStatus, StatusLookup
from db import db
from config import Configuration

class PresenceService:

    def _get_username_from_token(self):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None, {"msg": "Missing or invalid Authorization header"}, 401

        token = auth_header.split(" ")[1]

        try:
            payload = jwt.decode(token, Configuration.JWT_SECRET_KEY, algorithms=["HS256"])
            username = payload.get("sub")
            if not username:
                return None, {"msg": "Token missing 'sub' claim"}, 401
            return username, None, None
        except jwt.ExpiredSignatureError:
            return None, {"msg": "Token has expired"}, 401
        except jwt.InvalidTokenError:
            return None, {"msg": "Invalid token"}, 401

    def get_status(self):
        username, err, code = self._get_username_from_token()
        if err:
            return jsonify(err), code

        user_status = UserStatus.query.filter_by(username=username).first()
        if not user_status:
            return jsonify({"msg": "No status set for this user"}), 404

        return jsonify({
            "username": user_status.username,
            "status": user_status.status.status_description,
            "last_changed": user_status.last_changed_timestamp
        })

    def set_status(self, status_id: int):
        username, err, code = self._get_username_from_token()
        if err:
            return jsonify(err), code

        if status_id not in [0, 1]:
            return jsonify({"error": "Only status 0 (ON) or 1 (OFF) are allowed."}), 400

        user_status = UserStatus.query.filter_by(username=username).first()

        if not user_status:
            user_status = UserStatus(username=username, status_id=status_id)
            db.session.add(user_status)
        else:
            user_status.status_id = status_id
            user_status.last_changed_timestamp = datetime.utcnow()

        db.session.commit()
        return jsonify({"message": f"Status updated for user '{username}'."})

    def list_all_statuses(self):
        statuses = StatusLookup.query.all()
        return jsonify([
            {"status_id": s.status_id, "description": s.status_description}
            for s in statuses
        ])

    def add_new_status(self, description: str):
        username, err, code = self._get_username_from_token()
        if err:
            return jsonify(err), code

        if username != "admin":
            return jsonify({"error": "Unauthorized. Only admin can add new statuses."}), 403

        max_id = db.session.query(db.func.max(StatusLookup.status_id)).scalar() or 1
        new_status = StatusLookup(status_id=max_id + 1, status_description=description)
        db.session.add(new_status)
        db.session.commit()

        return jsonify({
            "message": f"Added new status '{description}' with ID {new_status.status_id}"
        })
