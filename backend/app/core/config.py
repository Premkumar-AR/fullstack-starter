import re
from ipaddress import IPv6Address
from pathlib import Path
from typing import Literal, Self
from urllib.parse import unquote, urlsplit

from pydantic import (
    EmailStr,
    HttpUrl,
    PostgresDsn,
    computed_field,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


def exact_host(value: str) -> str:
    """Accept literal DNS names, IPv4 or bracketed IPv6 hosts used by Django."""
    value = value.lower()
    if value.startswith("[") and value.endswith("]"):
        return f"[{IPv6Address(value[1:-1]).compressed}]"
    labels = value.split(".")
    if len(value) > 253 or not all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels
    ):
        raise ValueError("Expected an exact hostname without a port or wildcard")
    return value


def public_origin(value: str, development: bool) -> str:
    # Reject credentials, URL paths, browser backslash normalization and wildcards.
    url = urlsplit(value)
    if (
        url.scheme not in ({"http", "https"} if development else {"https"})
        or not url.hostname
        or url.username is not None
        or url.password is not None
        or url.path not in {"", "/"}
        or any(c in value for c in "?#\\")
        or any(c.isspace() or ord(c) < 32 for c in value)
    ):
        raise ValueError("Expected a public HTTP(S) origin (HTTPS in production)")
    hostname = f"[{url.hostname}]" if ":" in url.hostname else url.hostname
    host = exact_host(hostname)
    port = url.port
    # urlsplit accepts trailing characters after a bracketed IP address.
    authority = hostname if port is None else f"{hostname}:{port}"
    if port == 0 or url.netloc.lower() != authority:
        raise ValueError("Invalid origin port")
    default_port = 443 if url.scheme == "https" else 80
    suffix = f":{port}" if port is not None and port != default_port else ""
    return f"{url.scheme}://{host}{suffix}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file=Path(__file__).resolve().parents[3] / ".env",
        hide_input_in_errors=True,
        env_ignore_empty=True,
        extra="ignore",
    )
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    # 60 minutes * 24 hours * 8 days = 8 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    FRONTEND_HOST: str = "http://localhost:5173"
    ENVIRONMENT: Literal["development", "production"] = "production"
    # Exact additional hostnames and origins, comma separated. Proxy trust is opt-in.
    ALLOWED_HOSTS: str = ""
    CORS_ALLOWED_ORIGINS: str = ""
    TRUST_HTTPS_PROXY: bool = False

    PROJECT_NAME: str
    SENTRY_DSN: HttpUrl | None = None
    DATABASE_URL: PostgresDsn

    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_PORT: int = 587
    SMTP_HOST: str | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAILS_FROM_EMAIL: EmailStr | None = None
    EMAILS_FROM_NAME: str | None = None

    @model_validator(mode="after")
    def _set_default_emails_from(self) -> Self:
        if not self.EMAILS_FROM_NAME:
            self.EMAILS_FROM_NAME = self.PROJECT_NAME
        return self

    EMAIL_RESET_TOKEN_EXPIRE_HOURS: int = 48

    # Object storage (S3 or any S3-compatible service: R2, MinIO, Spaces, ...).
    # When AWS_STORAGE_BUCKET_NAME is set, static and media files are stored in
    # the bucket and served from it (or from AWS_S3_CUSTOM_DOMAIN, a CDN in
    # front of it). Without it, files stay on the local disk (development only).
    AWS_STORAGE_BUCKET_NAME: str | None = None
    AWS_ACCESS_KEY_ID: str | None = None
    AWS_SECRET_ACCESS_KEY: str | None = None
    AWS_S3_REGION_NAME: str | None = None
    AWS_S3_ENDPOINT_URL: str | None = None
    AWS_S3_CUSTOM_DOMAIN: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def object_storage_enabled(self) -> bool:
        return bool(self.AWS_STORAGE_BUCKET_NAME)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def emails_enabled(self) -> bool:
        return bool(self.SMTP_HOST and self.EMAILS_FROM_EMAIL)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    EMAIL_TEST_USER: EmailStr = "test@example.com"
    FIRST_SUPERUSER: EmailStr
    FIRST_SUPERUSER_PASSWORD: str

    @property
    def allowed_hosts(self) -> list[str]:
        host = urlsplit(self.FRONTEND_HOST).hostname
        assert host
        primary = f"[{host}]" if ":" in host else host
        hosts = [
            primary,
            *(h.strip() for h in self.ALLOWED_HOSTS.split(",") if h.strip()),
        ]
        if self.is_development:
            hosts.extend(["localhost", "127.0.0.1", "[::1]"])
        return list(dict.fromkeys(exact_host(h) for h in hosts))

    @property
    def cors_allowed_origins(self) -> list[str]:
        return [
            public_origin(value.strip(), self.is_development)
            for value in self.CORS_ALLOWED_ORIGINS.split(",")
            if value.strip()
        ]

    @model_validator(mode="after")
    def _validate_deployment(self) -> Self:
        self.FRONTEND_HOST = public_origin(self.FRONTEND_HOST, self.is_development)
        # Validate all configured hosts/origins at startup, including for CLI users.
        _ = self.allowed_hosts, self.cors_allowed_origins
        if not self.is_development:
            credentials = [
                ("SECRET_KEY", self.SECRET_KEY, 32),
                ("FIRST_SUPERUSER_PASSWORD", self.FIRST_SUPERUSER_PASSWORD, 12),
                *[
                    ("DATABASE_URL password", unquote(host["password"] or ""), 12)
                    for host in self.DATABASE_URL.hosts()
                ],
            ]
            for name, value, minimum_length in credentials:
                if len(value.strip()) < minimum_length or value.startswith(
                    "example-only-"
                ):
                    raise ValueError(
                        f"Supply a unique production credential for {name}"
                    )
        return self


settings = Settings()  # type: ignore[call-arg]
