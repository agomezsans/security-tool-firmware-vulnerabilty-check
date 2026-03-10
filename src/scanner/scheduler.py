"""Scan scheduler for automated periodic scanning."""

import logging
from typing import Callable, Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import settings

logger = logging.getLogger("fvc.scanner.scheduler")


class ScanScheduler:
    """Manages scheduled scan execution using APScheduler.

    Supports cron-based scheduling and on-demand trigger.
    """

    def __init__(self) -> None:
        """Initialize the scheduler."""
        self._scheduler = BackgroundScheduler()
        self._scan_callback: Optional[Callable[[], None]] = None
        self._job_id = "firmware_scan"

    def configure(self, scan_callback: Callable[[], None]) -> None:
        """Configure the scheduler with a scan callback.

        Args:
            scan_callback: Function to call when a scan is triggered.
        """
        self._scan_callback = scan_callback
        trigger = CronTrigger.from_crontab(settings.scan_schedule_cron)

        self._scheduler.add_job(
            self._execute_scan,
            trigger=trigger,
            id=self._job_id,
            name="Firmware Vulnerability Scan",
            replace_existing=True,
        )
        logger.info("Scan scheduled with cron: %s", settings.scan_schedule_cron)

    def start(self) -> None:
        """Start the scheduler."""
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info("Scheduler started")

    def stop(self) -> None:
        """Stop the scheduler gracefully."""
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped")

    def trigger_now(self) -> None:
        """Trigger an immediate scan execution."""
        logger.info("Manual scan triggered")
        self._execute_scan()

    def _execute_scan(self) -> None:
        """Execute the configured scan callback.

        Logs errors if the callback fails.
        """
        if not self._scan_callback:
            logger.error("No scan callback configured")
            return

        try:
            logger.info("Executing scheduled scan")
            self._scan_callback()
            logger.info("Scheduled scan completed")
        except Exception as exc:
            logger.error("Scheduled scan failed: %s", exc)

    @property
    def next_run_time(self) -> Optional[str]:
        """Get the next scheduled run time.

        Returns:
            ISO-formatted timestamp of next run, or None.
        """
        job = self._scheduler.get_job(self._job_id)
        if job and job.next_run_time:
            return job.next_run_time.isoformat()
        return None
