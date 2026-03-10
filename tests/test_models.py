"""Tests for data models."""

from pydantic import SecretStr

from src.models.device import Device, DeviceStatus, DeviceVendor
from src.models.scan_result import ScanResult, ScanStatus
from src.models.vulnerability import SeverityLevel, Vulnerability


class TestDevice:
    """Tests for the Device model."""

    def test_device_creation(self) -> None:
        """Test creating a device with required fields."""
        device = Device(hostname="192.168.1.1", vendor=DeviceVendor.CISCO, username="admin")
        assert device.hostname == "192.168.1.1"
        assert device.vendor == DeviceVendor.CISCO
        assert device.port == 22
        assert device.status == DeviceStatus.UNKNOWN

    def test_device_netmiko_type_auto(self) -> None:
        """Test automatic netmiko device type mapping."""
        device = Device(hostname="10.0.0.1", vendor=DeviceVendor.JUNIPER, username="admin")
        assert device.get_netmiko_device_type() == "juniper_junos"

    def test_device_netmiko_type_override(self) -> None:
        """Test explicit netmiko device type override."""
        device = Device(
            hostname="10.0.0.1", vendor=DeviceVendor.CISCO,
            username="admin", device_type="cisco_nxos",
        )
        assert device.get_netmiko_device_type() == "cisco_nxos"


class TestVulnerability:
    """Tests for the Vulnerability model."""

    def test_severity_color(self) -> None:
        """Test severity color mapping."""
        vuln = Vulnerability(cve_id="CVE-2024-0001", severity=SeverityLevel.CRITICAL, cvss_score=9.8)
        assert vuln.severity_color == "#FF0040"

    def test_defaults(self) -> None:
        """Test default field values."""
        vuln = Vulnerability(cve_id="CVE-2024-0002")
        assert vuln.cvss_score == 0.0
        assert vuln.severity == SeverityLevel.UNKNOWN
        assert vuln.exploit_available is False


class TestScanResult:
    """Tests for the ScanResult model."""

    def test_risk_level_critical(self) -> None:
        """Test critical risk level computation."""
        device = Device(hostname="10.0.0.1", vendor=DeviceVendor.CISCO, username="admin")
        result = ScanResult(
            device=device,
            status=ScanStatus.COMPLETED,
            vulnerabilities=[
                Vulnerability(cve_id="CVE-2024-0001", severity=SeverityLevel.CRITICAL, cvss_score=9.8),
            ],
        )
        assert result.risk_level == "Critical"
        assert result.critical_count == 1
        assert result.max_cvss_score == 9.8

    def test_risk_level_clean(self) -> None:
        """Test clean risk level when no vulnerabilities."""
        device = Device(hostname="10.0.0.1", vendor=DeviceVendor.CISCO, username="admin")
        result = ScanResult(device=device, status=ScanStatus.COMPLETED)
        assert result.risk_level == "Clean"
        assert result.vulnerability_count == 0
