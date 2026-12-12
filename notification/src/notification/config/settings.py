from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    database_url: str = Field(validation_alias="DATABASE_URL")

    smtp_host: str = Field(validation_alias="EMAIL_HOST")
    smtp_port: int = Field(validation_alias="EMAIL_PORT")
    smtp_email: str = Field(validation_alias="EMAIL_HOST_USER")
    smtp_password: str = Field(validation_alias="EMAIL_HOST_PASSWORD")
    default_from_email: str = Field(validation_alias="DEFAULT_FROM_EMAIL")
    email_use_tls: bool = Field(validation_alias="EMAIL_USE_TLS")

    kafka_bootstrap_servers: str = Field(validation_alias="KAFKA_BOOTSTRAP_SERVERS")
    kafka_group_id: str = Field(validation_alias="KAFKA_GROUP_ID")
    kafka_max_retries: int = 5
    kafka_retry_delay_seconds: float = 5.0

    jwt_secret_key: str = Field(validation_alias="JWT_SECRET_KEY")

    ticket_service_url: str = Field(
        validation_alias="TICKET_SERVICE_URL",
    )
    organization_service_url: str = Field(
        validation_alias="AUTHENTICATION_SERVICE_URL",
    )


settings = Settings() # type: ignore[call-arg]
