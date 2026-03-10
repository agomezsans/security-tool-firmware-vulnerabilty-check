"""Scan result data models."""

from datetime import datetime
from enum import StrEnum
from typing import Optional

from pydantic import BaseModel, Field

from src.models.device import Device
from src.models.vulnerability import Vulnerability


class ScanStatus(StrEnum):
    """Status of an individual device scan."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class RecommendedAction(BaseModel):
    """A recommended remediation action for a device.

    Attributes:
        priority: Priority ranking (1 = highest).
        action: Description of the recommended action.
        target_version: Firmware version to upgrade to.
        vulnerability_count: Number of vulnerabilities this action resolves.
        max_cvss: Highest CVSS score among resolved vulnerabilities.
    """

    priority: int
    action: str
    target_version: str = ""
    vulnerability_count: int = 0
    max_cvss: float = 0.0


class ScanResult(BaseModel):
    """Result of scanning a single device.

    Attributes:
        id: Unique result identifier.
        device: The scanned device.
        scan_timestamp: When the scan was performed.
        status: Scan status.
        firmware_detected: Firmware version detected via SSH.
        model_detected: Hardware model detected via SSH.
        serial_detected: Serial number detected via SSH.
        vulnerabilities: List of vulnerabilities found.
        recommendations: Prioritized list of recommended actions.
        error_message: Error details if scan failed.
        scan_duration_seconds: How long the scan took.
    """

    id: Optional[int] = None
    device: Device
    scan_timestamp: datetime = Field(default_factory=datetime.now)
    status: ScanStatus = ScanStatus.PENDING
    firmware_detected: str = ""
    model_detected: str = ""
    serial_detected: str = ""
    vulnerabilities: list[Vulnerability] = Field(default_factory=list)
    recommendations: list[RecommendedAction] = Field(default_factory=list)
    error_message: str = ""
    scan_duration_seconds: float = 0.0

    @property
    def vulnerability_count(self) -> int:
        """Return total number of vulnerabilities found.

        Returns:
            Count of vulnerabilities.
        """
        return len(self.vulnerabilities)

    @property
    def critical_count(self) -> int:
        """Return number of critical vulnerabilities.

        Returns:
            Count of critical-severity vulnerabilities.
        """
        return sum(1 for v in self.vulnerabilities if v.severity == "critical")

    @property
    def max_cvss_score(self) -> float:
        """Return highest CVSS score among found vulnerabilities.

        Returns:
            Maximum CVSS score, or 0.0 if no vulnerabilities.
        """
        if not self.vulnerabilities:
            return 0.0
        return max(v.cvss_score for v in self.vulnerabilities)

    @property
    def risk_level(self) -> str:
        """Compute an overall risk level label.

        Returns:
            Risk level string: Critical, High, Medium, Low, or Clean.
        """
        max_score = self.max_cvss_score
        if max_score >= 9.0:
            return "Critical"
        if max_score >= 7.0:
            return "High"
        if max_score >= 4.0:
            return "Medium"
        if max_score > 0.0:
            return "Low"
        return "Clean"
