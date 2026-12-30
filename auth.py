
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


SECRET = os.getenv(
    "JWT_SECRET",
    "development-only-change-this-secret-before-deployment"
)

ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 2

bearer = HTTPBearer()


def create_token(user_id: int):
    expiry = datetime.now(timezone.utc) + timedelta(
        hours=TOKEN_EXPIRY_HOURS
    )

    payload = {
        "sub": str(user_id),
        "exp": expiry
    }

    return jwt.encode(
        payload,
        SECRET,
        algorithm=ALGORITHM
    )


def current_user(
    cred: HTTPAuthorizationCredentials = Depends(bearer)
):
    try:
        data = jwt.decode(
            cred.credentials,
            SECRET,
            algorithms=[ALGORITHM]
        )

        user_id = data.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        return int(user_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )
