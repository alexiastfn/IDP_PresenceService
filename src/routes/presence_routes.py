from flask import Blueprint, request, jsonify, current_app
from services.presence_service import PresenceService
from config import Configuration
import jwt

presence_bp = Blueprint('presence', __name__)
presence_service = PresenceService()

@presence_bp.route('/validate', methods=['GET'])
def validate():
    auth_header = request.headers.get('Authorization', '')
    current_app.logger.info("Starting token validation")
    if not auth_header.startswith('Bearer '):
        current_app.logger.warning("Missing or invalid Authorization header")
        return jsonify({"msg": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ")[1]

    # By now it passed Kong tho

    try:
        payload = jwt.decode(token, Configuration.JWT_SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            current_app.logger.error("Token missing 'sub' claim")
            return jsonify({"msg": "Token missing 'sub' claim"}), 401

        current_app.logger.info(f"Token validated successfully for user: {username}")
        return jsonify({"username": username}), 200

    except jwt.ExpiredSignatureError:
        current_app.logger.error("Expired token received")
        return jsonify({"msg": "Token has expired"}), 401

    except jwt.InvalidTokenError:
        current_app.logger.error("Invalid token received")
        return jsonify({"msg": "Invalid token"}), 401


# @presence_bp.route('/status', methods=['GET'])
# def get_status():
#     return presence_service.get_status()

@presence_bp.route('/status', methods=['GET'])
def get_status():
    current_app.logger.info("Fetching current status")
    try:
        status = presence_service.get_status()
        current_app.logger.info("Status retrieved successfully")
        return status
    except Exception as e:
        current_app.logger.error(f"Failed to fetch status: {str(e)}", exc_info=True)
        return jsonify({"msg": "Internal server error"}), 500


@presence_bp.route('/status', methods=['POST'])
def set_status():
    current_app.logger.info("Attempting to set new status")
    data = request.get_json()
    status_id = data.get('status_id')
    if status_id is None:
        current_app.logger.warning("Missing status_id in request body")
        return jsonify({"msg": "Missing status_id in request body"}), 400

    current_app.logger.info(f"Status set successfully to ID: {status_id}")
    return presence_service.set_status(status_id)


@presence_bp.route('/statuses', methods=['GET'])
def list_statuses():
    current_app.logger.info("Listing all available statuses")
    return presence_service.list_all_statuses()


@presence_bp.route('/status/add', methods=['POST'])
def add_status():
    current_app.logger.info("Adding new status")
    data = request.get_json()
    description = data.get('description')
    if not description:
        current_app.logger.warning("Missing description in request")
        return jsonify({"msg": "Missing description"}), 400

    current_app.logger.info(f"New status added: {description}")
    return presence_service.add_new_status(description)
