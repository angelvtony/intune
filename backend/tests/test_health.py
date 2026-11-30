import pytest
from httpx import AsyncClient
from pydantic import ValidationError

from app.core.config import Settings
from app.db.session import check_database_connection, dispose_engine, get_session_factory


async def test_health_endpoint_returns_ok(async_client: AsyncClient) -> None:
    """GET /api/v1/health returns HTTP 200 and verified database connectivity."""
    response = await async_client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "patchops-api"
    assert payload["version"] == "0.1.0"
    assert payload["database"] == "connected"
    assert payload["timestamp"].endswith("Z")
    assert "X-Request-ID" in response.headers


async def test_unknown_route_returns_standard_error_shape(
    async_client: AsyncClient,
) -> None:
    """404 responses use the standardized { detail: str } error format."""
    response = await async_client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


async def test_cors_allows_configured_origin_and_blocks_unlisted_origin(
    async_client: AsyncClient,
) -> None:
    """CORS headers are returned only for explicitly configured origins."""
    allowed_response = await async_client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed_response.status_code == 200
    assert (
        allowed_response.headers.get("access-control-allow-origin")
        == "http://localhost:5173"
    )

    blocked_response = await async_client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert blocked_response.headers.get("access-control-allow-origin") is None


def test_settings_rejects_wildcard_cors_origin() -> None:
    """Startup configuration rejects wildcard '*' CORS origins."""
    with pytest.raises(ValidationError):
        Settings(cors_origins=["*"])


def test_settings_parses_comma_separated_cors_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Comma-separated CORS_ORIGINS env var is parsed cleanly."""
    monkeypatch.setenv(
        "CORS_ORIGINS", "http://localhost:5173, http://127.0.0.1:5173"
    )
    settings = Settings()
    assert settings.cors_origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_settings_redacts_database_password() -> None:
    """Database URL redaction masks embedded credentials."""
    settings = Settings(database_url="postgresql+asyncpg://user:s3cr3t@localhost:5432/db")
    redacted = settings.redacted_database_url()
    assert "s3cr3t" not in redacted
    assert "user:***@localhost:5432/db" in redacted


async def test_database_connectivity_helper(test_settings: Settings) -> None:
    """Direct async session connectivity check succeeds on SQLite."""
    assert test_settings.environment == "test"
    await dispose_engine()
    session_factory = get_session_factory()
    async with session_factory() as session:
        connected = await check_database_connection(session)
    await dispose_engine()
    assert connected is True
