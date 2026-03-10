"""Scan orchestrator for coordinating device scans."""

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from config.settings import settings
from src.connectors.factory import ConnectorFactory
from src.inventory.db_manager import DatabaseManager
from src.models.device import Device
from src.models.scan_result import ScanResult, ScanStatus
from src.utils.exceptions import DeviceAuthenticationError, DeviceConnectionError, FirmwareDetectionError
from src.vulnerability.checker import VulnerabilityChecker

logger = logging.getLogger("fvc.scanner.orchestrator")


class ScanOrchestrator:
    """Coordinates scanning of multiple devices with concurrent execution.

    Manages the full scan lifecycle: connect, detect firmware,
    check vulnerabilities, generate recommendations, and persist results.
    """

    def __init__(self, db_manager: DatabaseManager) -> None:
        """Initialize the scan orchestrator.

        Args:
            db_manager: Database manager for persisting results.
        """
        self._db = db_manager
        self._vuln_checker = VulnerabilityChecker()
        self._max_workers = settings.scan_max_concurrent

    def scan_all(self, devices: list[Device]) -> list[ScanResult]:
        """Scan all devices concurrently and return results.

        Args:
            devices: List of devices to scan.

        Returns:
            List of scan results for all devices.
        """
        logger.info("Starting scan of %d devices (max %d concurrent)", len(devices), self._max_workers)
        results: list[ScanResult] = []

        with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
            future_to_device = {
                executor.submit(self.scan_device, device): device
                for device in devices
            }

            for future in as_completed(future_to_device):
                device = future_to_device[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as exc:
                    logger.error("Unexpected error scanning %s: %s", device.hostname, exc)
                    results.append(self._create_error_result(device, str(exc)))

        completed = sum(1 for r in results if r.status == ScanStatus.COMPLETED)
        failed = sum(1 for r in results if r.status == ScanStatus.FAILED)
        logger.info("Scan complete: %d succeeded, %d failed out of %d total", completed, failed, len(results))

        return results

    def scan_device(self, device: Device) -> ScanResult:
        """Scan a single device end-to-end.

        Args:
            device: Device to scan.

        Returns:
            Scan result with firmware info and vulnerabilities.
        """
        result = ScanResult(device=device, status=ScanStatus.IN_PROGRESS)
        start_time = time.monotonic()

        try:
            connector = ConnectorFactory.create(device)
            with connector:
                firmware_info = connector.get_firmware_info()

            result.firmware_detected = firmware_info.version
            result.model_detected = firmware_info.model
            result.serial_detected = firmware_info.serial_number

            device.firmware_version = firmware_info.version
            device.model = firmware_info.model
            device.serial_number = firmware_info.serial_number
            device.last_scanned = datetime.now()

            vulnerabilities = self._vuln_checker.check_device(device, firmware_info.version)
            result.vulnerabilities = vulnerabilities

            recommendations = VulnerabilityChecker.generate_recommendations(
                device, firmware_info.version, vulnerabilities
            )
            result.recommendations = recommendations

            result.status = ScanStatus.COMPLETED
            logger.info("Scan completed for %s: %d vulns found", device.hostname, len(vulnerabilities))

        except (DeviceConnectionError, DeviceAuthenticationError) as exc:
            result.status = ScanStatus.FAILED
            result.error_message = str(exc)
            logger.error("Connection error for %s: %s", device.hostname, exc)
        except FirmwareDetectionError as exc:
            result.status = ScanStatus.FAILED
            result.error_message = str(exc)
            logger.error("Firmware detection error for %s: %s", device.hostname, exc)
        except Exception as exc:
            result.status = ScanStatus.FAILED
            result.error_message = f"Unexpected error: {exc}"
            logger.error("Unexpected error scanning %s: %s", device.hostname, exc)

        result.scan_duration_seconds = time.monotonic() - start_time
        result.scan_timestamp = datetime.now()

        self._persist_result(result)
        return result

    def _persist_result(self, result: ScanResult) -> None:
        """Save scan result and updated device to database.

        Args:
            result: Scan result to persist.
        """
        try:
            self._db.save_device(result.device)
            self._db.save_scan_result(result)
        except Exception as exc:
            logger.error("Failed to persist scan result for %s: %s", result.device.hostname, exc)

    @staticmethod
    def _create_error_result(device: Device, error_message: str) -> ScanResult:
        """Create an error scan result.

        Args:
            device: Device that failed to scan.
            error_message: Error description.

        Returns:
            ScanResult with failed status.
        """
        return ScanResult(
            device=device,
            status=ScanStatus.FAILED,
            error_message=error_message,
            scan_timestamp=datetime.now(),
        )

    def close(self) -> None:
        """Clean up resources."""
        self._vuln_checker.close()
