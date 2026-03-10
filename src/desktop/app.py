"""Windows desktop application wrapper using pywebview."""

import logging
import threading
from typing import Optional

from config.settings import settings
from src.dashboard.app import create_dashboard_app
from src.inventory.db_manager import DatabaseManager
from src.inventory.excel_loader import ExcelInventoryLoader
from src.scanner.orchestrator import ScanOrchestrator
from src.scanner.scheduler import ScanScheduler

logger = logging.getLogger("fvc.desktop")


class DesktopApp:
    """Windows desktop application that wraps the dashboard in a native window.

    Uses pywebview to embed the Dash-based dashboard in a native
    OS window, providing a desktop-app experience.
    """

    def __init__(self) -> None:
        """Initialize the desktop application components."""
        self._db_manager = DatabaseManager()
        self._orchestrator = ScanOrchestrator(self._db_manager)
        self._scheduler = ScanScheduler()
        self._excel_loader = ExcelInventoryLoader()
        self._dash_app = create_dashboard_app(self._db_manager)

    def run(self) -> None:
        """Launch the desktop application.

        Starts the Dash server in a background thread and opens
        a native window pointing to it.
        """
        self._setup_scheduler()
        dash_thread = threading.Thread(target=self._start_dash_server, daemon=True)
        dash_thread.start()

        try:
            import webview
            logger.info("Launching desktop window")
            webview.create_window(
                title=settings.app_name,
                url=f"http://{settings.dashboard_host}:{settings.dashboard_port}",
                width=1400,
                height=900,
                min_size=(1024, 700),
                resizable=True,
            )
            webview.start()
        except ImportError:
            logger.warning("pywebview not available - running in browser mode")
            logger.info("Dashboard available at http://%s:%s", settings.dashboard_host, settings.dashboard_port)
            dash_thread.join()

    def run_browser_mode(self) -> None:
        """Launch the dashboard in browser-only mode without native window."""
        self._setup_scheduler()
        logger.info("Starting dashboard in browser mode at http://%s:%s",
                     settings.dashboard_host, settings.dashboard_port)
        self._dash_app.run(
            host=settings.dashboard_host,
            port=settings.dashboard_port,
            debug=settings.dashboard_debug,
        )

    def import_devices(self, file_path: str) -> int:
        """Import devices from an Excel/CSV file into the database.

        Args:
            file_path: Path to the inventory file.

        Returns:
            Number of devices imported.
        """
        devices = self._excel_loader.load(file_path)
        for device in devices:
            self._db_manager.save_device(device)
        logger.info("Imported %d devices from %s", len(devices), file_path)
        return len(devices)

    def scan_all_devices(self) -> None:
        """Trigger a scan of all devices in the database."""
        devices = self._db_manager.get_all_devices()
        if not devices:
            logger.warning("No devices in database to scan")
            return
        logger.info("Scanning %d devices", len(devices))
        self._orchestrator.scan_all(devices)

    def _setup_scheduler(self) -> None:
        """Configure and start the scan scheduler."""
        self._scheduler.configure(self.scan_all_devices)
        self._scheduler.start()

    def _start_dash_server(self) -> None:
        """Start the Dash server (runs in a background thread)."""
        self._dash_app.run(
            host=settings.dashboard_host,
            port=settings.dashboard_port,
            debug=False,
        )

    def create_template(self, output_path: str) -> None:
        """Create an Excel template file for device inventory.

        Args:
            output_path: Path for the template file.
        """
        ExcelInventoryLoader.create_template(output_path)

    def shutdown(self) -> None:
        """Gracefully shut down the application."""
        logger.info("Shutting down")
        self._scheduler.stop()
        self._orchestrator.close()
