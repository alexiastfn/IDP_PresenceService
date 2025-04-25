from flask import Blueprint, request, jsonify
from services.presence_service import PresenceService
from config import Configuration
import jwt

presence_bp = Blueprint('presence', __name__)
presence_service = PresenceService()

@presence_bp.route('/validate', methods=['GET'])
def validate():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return jsonify({"msg": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ")[1]

    # By now it passed Kong tho

    try:
        payload = jwt.decode(token, Configuration.JWT_SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            return jsonify({"msg": "Token missing 'sub' claim"}), 401
        return jsonify({"username": username}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({"msg": "Token has expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"msg": "Invalid token"}), 401


@presence_bp.route('/status', methods=['GET'])
def get_status():
    return presence_service.get_status()


@presence_bp.route('/status', methods=['POST'])
def set_status():
    data = request.get_json()
    status_id = data.get('status_id')
    if status_id is None:
        return jsonify({"msg": "Missing status_id in request body"}), 400
    return presence_service.set_status(status_id)


@presence_bp.route('/statuses', methods=['GET'])
def list_statuses():
    return presence_service.list_all_statuses()


@presence_bp.route('/status/add', methods=['POST'])
def add_status():
    data = request.get_json()
    description = data.get('description')
    if not description:
        return jsonify({"msg": "Missing description"}), 400
    return presence_service.add_new_status(description)
