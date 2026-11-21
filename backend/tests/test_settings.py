import secrets

import pytest
from pydantic import ValidationError

from app.core.config import Settings, exact_host, public_origin, settings


@pytest.mark.parametrize("host", ["*", ".example.com", "a:80", "a/b", "bad..host"])
def test_reject_unsafe_allowed_host(host: str) -> None:
    with pytest.raises(ValueError):
        exact_host(host)


@pytest.mark.parametrize(
    "url",
    [
        "http://app.example.com",
        "https://admin@app.example.com",
        "https://*.example.com",
        "https://app.example.com/path",
        "https://app.example.com/?",
        "https://[::1]extra",
    ],
)
def test_reject_invalid_production_origin(url: str) -> None:
    with pytest.raises(ValueError):
        public_origin(url, development=False)


def test_origins_and_hosts_are_explicit() -> None:
    cfg = Settings(
        **{
            **settings.model_dump(),
            "ENVIRONMENT": "development",
            "FRONTEND_HOST": "http://localhost:5173/",
            "ALLOWED_HOSTS": "backend,api.example.com",
            "CORS_ALLOWED_ORIGINS": "https://portal.example.com/",
        }
    )
    assert cfg.FRONTEND_HOST == "http://localhost:5173"
    assert cfg.allowed_hosts == [
        "localhost",
        "backend",
        "api.example.com",
        "127.0.0.1",
        "[::1]",
    ]
    assert cfg.cors_allowed_origins == ["https://portal.example.com"]


@pytest.mark.parametrize(
    "variable", ["SECRET_KEY", "DATABASE_URL", "FIRST_SUPERUSER_PASSWORD"]
)
def test_production_rejects_sample_credentials(variable: str) -> None:
    password = secrets.token_urlsafe(32)
    fields = {
        **settings.model_dump(),
        "ENVIRONMENT": "production",
        "FRONTEND_HOST": "https://app.example.com",
        "SECRET_KEY": secrets.token_urlsafe(48),
        "DATABASE_URL": f"postgresql://postgres:{password}@db/app",
        "FIRST_SUPERUSER_PASSWORD": password,
        variable: "postgresql://postgres:example-only-db-password@db/app"
        if variable == "DATABASE_URL"
        else "example-only-fictional-placeholder-for-testing",
    }
    with pytest.raises(ValidationError, match="Supply a unique production credential"):
        Settings(**fields)
