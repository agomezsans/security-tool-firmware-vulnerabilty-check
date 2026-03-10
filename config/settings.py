"""Application settings loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration for the Firmware Vulnerability Checker.

    All settings can be overridden via environment variables or a .env file.

    Attributes:
        app_name: Display name for the application window.
        app_version: Current application version.
        nvd_api_key: NVD API key for higher rate limits.
        nvd_api_base_url: Base URL for the NVD CVE API.
        database_url: SQLAlchemy database connection string.
        dashboard_host: Dashboard server bind address.
        dashboard_port: Dashboard server port.
        dashboard_debug: Enable Dash debug mode.
        ssh_timeout: SSH connection timeout in seconds.
        ssh_port: Default SSH port.
        scan_max_concurrent: Maximum concurrent device scans.
        scan_schedule_cron: Cron expression for scheduled scans.
        log_level: Logging verbosity level.
        log_file: Path to log file.
        base_dir: Project root directory.
    """

    app_name: str = "Firmware Vulnerability Checker"
    app_version: str = "1.0.0"

    # NVD API
    nvd_api_key: str = ""
    nvd_api_base_url: str = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    # Database
    database_url: str = "sqlite:///data/devices.db"

    # Dashboard
    dashboard_host: str = "127.0.0.1"
    dashboard_port: int = 8050
    dashboard_debug: bool = False

    # SSH defaults
    ssh_timeout: int = 30
    ssh_port: int = 22

    # Scan settings
    scan_max_concurrent: int = 10
    scan_schedule_cron: str = "0 2 * * *"

    # Logging
    log_level: str = "INFO"
    log_file: str = "data/fvc.log"

    # Paths
    base_dir: Path = Path(__file__).resolve().parent.parent

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


settings = Settings()
