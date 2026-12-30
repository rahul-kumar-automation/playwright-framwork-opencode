"""Application-under-test configuration, loaded from the environment / ``.env``."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent

# Values in a local ``.env`` file override the defaults below. Real environment
# variables take precedence over ``.env`` (python-dotenv's default behaviour).
load_dotenv(ROOT_DIR / ".env")


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    return int(raw) if raw else default


@dataclass(frozen=True)
class Settings:
    """Typed, read-only access to the framework's runtime configuration."""

    base_url: str
    default_timeout: int
    navigation_timeout: int
    expect_timeout: int
    test_id_attribute: str
    log_level: str
    testdata_dir: Path

    def url(self, path: str = "/") -> str:
        """Build an absolute URL for ``path`` on the configured base URL."""
        return f"{self.base_url}/{path.lstrip('/')}"


settings = Settings(
    base_url=os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/"),
    default_timeout=_env_int("DEFAULT_TIMEOUT", 10_000),
    navigation_timeout=_env_int("NAVIGATION_TIMEOUT", 30_000),
    expect_timeout=_env_int("EXPECT_TIMEOUT", 5_000),
    test_id_attribute=os.getenv("TEST_ID_ATTRIBUTE", "data-test"),
    log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    testdata_dir=ROOT_DIR / "testdata",
)
