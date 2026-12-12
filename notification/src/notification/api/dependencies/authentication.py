from fastapi import HTTPException, Request

from notification.application.exceptions.authenticaton_exception import AuthenticationRequired


async def get_current_user(request: Request):
    user = getattr(request.state, "user", None)

    if user is None:
        raise AuthenticationRequired("Authentication is required")

    return user
