"""Custom exception classes for the application."""


class FVCBaseError(Exception):
    """Base exception for the Firmware Vulnerability Checker."""


class DeviceConnectionError(FVCBaseError):
    """Raised when SSH connection to a device fails."""


class DeviceAuthenticationError(FVCBaseError):
    """Raised when SSH authentication fails."""


class FirmwareDetectionError(FVCBaseError):
    """Raised when firmware version cannot be determined."""


class VulnerabilityLookupError(FVCBaseError):
    """Raised when vulnerability database query fails."""


class InventoryLoadError(FVCBaseError):
    """Raised when device inventory cannot be loaded."""


class ScanError(FVCBaseError):
    """Raised when a device scan encounters an unrecoverable error."""
