from __future__ import annotations

from dataclasses import dataclass
import os


def _bool_from_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    app_version: str
    app_commit_sha: str
    log_dir: str
    log_file_name: str
    otlp_endpoint: str
    otlp_insecure: bool

    @property
    def log_path(self) -> str:
        return os.path.join(self.log_dir, self.log_file_name)

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=os.getenv("APP_NAME", "sre-demo-storefront"),
            app_env=os.getenv("APP_ENV", "lab"),
            app_version=os.getenv("APP_VERSION", "0.1.0"),
            app_commit_sha=os.getenv("APP_COMMIT_SHA", "dev"),
            log_dir=os.getenv("APP_LOG_DIR", "/tmp/devops-demo"),
            log_file_name=os.getenv("APP_LOG_FILE", "app.log"),
            otlp_endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", ""),
            otlp_insecure=_bool_from_env("OTEL_EXPORTER_OTLP_INSECURE", True),
        )
