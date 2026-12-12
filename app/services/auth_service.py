"""Business rules for accounts: registration, login and the tokens login issues."""

from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from .. import models
from . import ServiceError
from ..extensions import db
from ..models import User

def issue_token(user):
    config = current_app.config
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(minutes=config["TOKEN_TTL_MINUTES"]),
    }
    return jwt.encode(claims, config["JWT_SECRET"], algorithm=config["JWT_ALGORITHM"])


def _credentials(data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        raise ServiceError("username and password are required", 400)
    return username, password


def register(data):
    username, password = _credentials(data)
    if len(password) < 8:
        raise ServiceError("password must be at least 8 characters", 400)

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
    )

    db.session.add(user)
    try:
        db.session.commit()
    except Exception:
        # keep outward behavior the same for duplicate username
        raise ServiceError("that username is taken", 409)

    # reuse the existing helper for consistent output shape
    return models.user_to_dict(
        {
            "id": user.id,
            "username": user.username,
            "role": user.role,
        }
    )

def login(data):
    username, password = _credentials(data)

    user = User.query.filter_by(username=username).first()

    # Same message whether the username or the password was wrong.
    if user is None or not check_password_hash(user.password_hash, password):
        raise ServiceError("invalid username or password", 401)

    ttl = current_app.config["TOKEN_TTL_MINUTES"]

    # Build a simple dict shaped like the old row
    user_row = {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "password_hash": user.password_hash,
    }

    return {
        "token": issue_token(user_row),
        "token_type": "Bearer",
        "expires_in": ttl * 60,
        "user": models.user_to_dict(user_row),
    }
    
def list_users():
    return [models.user_to_dict(r) for r in models.all_users()]
