from flask_jwt_extended import get_jwt, get_jwt_identity


def get_current_user_id():
    identity = get_jwt_identity()
    return str(identity) if identity is not None else None


def current_user_is_admin():
    return bool(get_jwt().get("is_admin", False))
