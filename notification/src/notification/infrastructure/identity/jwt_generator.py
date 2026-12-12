import jwt

from notification.application.shared.jwt_generator_interface import IJWTGenerator
from notification.application.shared.jwt_payload import JWTPayload
from notification.application.exceptions.access_token_exception import InvalidAccessToken, ExpiredAccessToken

from notification.config.settings import settings

class JWTGenerator(IJWTGenerator):

    async def generate(self, payload: JWTPayload) -> str:
        return jwt.encode(
            payload.model_dump(),
            settings.jwt_secret_key, 
            algorithm="HS256",
        )

    async def verify(self, token: str) -> JWTPayload:
        try:
            decoded = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=["HS256"],
            )

            return JWTPayload.model_validate(decoded)

        except jwt.ExpiredSignatureError as exc:
            raise ExpiredAccessToken(
                "Access token has expired"
            ) from exc

        except jwt.InvalidTokenError as exc:
            print(
                "JWT ERROR:",
                type(exc).__name__,
                repr(str(exc)),
            )

            raise InvalidAccessToken(
                "Invalid access token"
            ) from exc
