import jwt
import os
from datetime import datetime, timedelta, timezone
from jwt.exceptions import InvalidTokenError
from chalice import UnauthorizedError
from helpers import messages


SECRET_KEY = os.environ.get("JWT_SECRET", "secure_pass")
ALGORITHM = "HS256"

USERNAME = os.environ.get("API_USERNAME", "admin")
PASSWORD = os.environ.get("API_PASSWORD", "admin123")


def authenticate_user(username, password):
    return username == USERNAME and password == PASSWORD


def create_access_token(username):

    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def verify_token(token):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload["sub"]

    except (InvalidTokenError, KeyError):
        raise UnauthorizedError(messages.INVALID_TOKEN)


def get_current_user(request):

    authorization = request.headers.get("Authorization")

    if not authorization:
        raise UnauthorizedError(messages.TOKEN_REQUIRED)

    try:
        scheme, token = authorization.split(" ", 1)

    except ValueError:
        raise UnauthorizedError(messages.INVALID_AUTH_HEADER)

    if scheme.lower() != "bearer" or not token:
        raise UnauthorizedError(messages.BEARER_TOKEN_REQUIRED)

    return verify_token(token)