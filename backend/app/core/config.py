from functools import lru_cache
import json
from pathlib import Path
import tempfile
from typing import Annotated, Literal
from urllib.parse import urlsplit, urlunsplit

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


_BACKEND_DIR = Path(__file__).resolve().parents[2]
_PROJECT_REPO_ROOT = (
    _BACKEND_DIR.parent
    if any(
        (_BACKEND_DIR.parent / marker).exists()
        for marker in (".git", "AGENTS.md", "frontend")
    )
    else _BACKEND_DIR
)


class Settings(BaseSettings):
    """Application settings loaded from environment variables and validated at startup."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="PatchOps API")
    app_version: str = Field(default="0.1.0")
    environment: Literal["development", "staging", "production", "test"] = Field(
        default="development"
    )
    api_v1_prefix: str = Field(default="/api/v1")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO"
    )
    database_url: str = Field(default="sqlite+aiosqlite:///./patchops.db")
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    # Import staging and parser security limits
    staging_dir: Path = Field(
        default_factory=lambda: Path(tempfile.gettempdir()) / "patchops_staging"
    )
    import_max_upload_bytes: int = Field(default=10 * 1024 * 1024, gt=0)
    import_multipart_overhead_bytes: int = Field(default=64 * 1024, gt=0)
    import_max_rows: int = Field(default=25_000, gt=0)
    import_max_columns: int = Field(default=50, gt=0)
    import_max_cell_length: int = Field(default=2_048, gt=0)
    import_max_samples_per_column: int = Field(default=5, gt=0)
    import_max_sample_length: int = Field(default=120, gt=0)
    import_xlsx_max_zip_entries: int = Field(default=250, gt=0)
    import_xlsx_max_uncompressed_bytes: int = Field(default=50 * 1024 * 1024, gt=0)
    import_xlsx_max_compression_ratio: float = Field(default=20.0, gt=1.0)
    import_xlsx_ratio_threshold_bytes: int = Field(default=1 * 1024 * 1024, gt=0)
    import_session_ttl_seconds: int = Field(default=86_400, gt=0)
    import_orphan_ttl_seconds: int = Field(default=300, ge=0)
    import_worker_concurrency: int = Field(default=8, ge=1, le=64)

    @field_validator("staging_dir", mode="before")
    @classmethod
    def validate_staging_dir(cls, value: object) -> Path:
        if isinstance(value, Path):
            raw = str(value).strip()
        elif isinstance(value, str):
            raw = value.strip()
        else:
            raise ValueError("STAGING_DIR must be a valid filesystem path.")
        if not raw:
            raise ValueError("STAGING_DIR must not be empty.")
        resolved = Path(raw).expanduser().resolve()
        if resolved == _PROJECT_REPO_ROOT or resolved.is_relative_to(_PROJECT_REPO_ROOT):
            raise ValueError(
                "STAGING_DIR must be located outside the project repository."
            )
        return resolved

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if not cleaned.startswith("/"):
            raise ValueError("API_V1_PREFIX must start with '/'.")
        return cleaned

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("DATABASE_URL must not be empty.")
        if "://" not in cleaned:
            raise ValueError("DATABASE_URL must be a valid SQLAlchemy connection URI.")
        return cleaned

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                decoded = json.loads(stripped)
                if not isinstance(decoded, list):
                    raise ValueError("CORS_ORIGINS JSON value must be a list.")
                origins = [str(item).strip().rstrip("/") for item in decoded if str(item).strip()]
            else:
                origins = [
                    item.strip().rstrip("/")
                    for item in stripped.split(",")
                    if item.strip()
                ]
        elif isinstance(value, list):
            origins = [str(item).strip().rstrip("/") for item in value if str(item).strip()]
        else:
            raise ValueError("CORS_ORIGINS must be a comma-separated string or list.")

        for origin in origins:
            if origin == "*":
                raise ValueError("Wildcard CORS origin '*' is not permitted.")
            parsed = urlsplit(origin)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError(
                    f"Invalid CORS origin '{origin}'. Expected http(s)://host[:port]."
                )
            if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
                raise ValueError(
                    f"CORS origin '{origin}' must not include paths, queries, or fragments."
                )

        return origins

    def redacted_database_url(self) -> str:
        """Return the database URL with any embedded password masked for safe logging."""
        parsed = urlsplit(self.database_url)
        if parsed.password is None:
            return self.database_url
        username = parsed.username or ""
        host = parsed.hostname or ""
        port = f":{parsed.port}" if parsed.port else ""
        masked_netloc = f"{username}:***@{host}{port}"
        return urlunsplit((parsed.scheme, masked_netloc, parsed.path, parsed.query, ""))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached, startup-validated application settings."""
    return Settings()
