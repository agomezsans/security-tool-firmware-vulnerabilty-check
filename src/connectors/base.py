"""Base SSH connector for network devices."""

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from netmiko import ConnectHandler, NetmikoAuthenticationException, NetmikoTimeoutException

from config.settings import settings
from src.models.device import Device, DeviceStatus
from src.utils.exceptions import DeviceAuthenticationError, DeviceConnectionError

logger = logging.getLogger("fvc.connector")


@dataclass
class FirmwareInfo:
    """Parsed firmware information from a device.

    Attributes:
        version: Firmware version string.
        model: Hardware model identifier.
        serial_number: Device serial number.
        hostname: Device hostname.
        raw_output: Raw command output for debugging.
    """

    version: str = ""
    model: str = ""
    serial_number: str = ""
    hostname: str = ""
    raw_output: str = ""


class BaseConnector(ABC):
    """Abstract base class for vendor-specific SSH connectors.

    Provides common SSH connection logic and defines the interface
    that each vendor connector must implement.
    """

    def __init__(self, device: Device) -> None:
        """Initialize the connector with a device.

        Args:
            device: The network device to connect to.
        """
        self.device = device
        self._connection: Optional[ConnectHandler] = None

    def connect(self) -> None:
        """Establish an SSH connection to the device.

        Raises:
            DeviceAuthenticationError: If credentials are invalid.
            DeviceConnectionError: If the device is unreachable.
        """
        connection_params: dict = {
            "device_type": self.device.get_netmiko_device_type(),
            "host": self.device.hostname,
            "port": self.device.port,
            "username": self.device.username,
            "password": self.device.password.get_secret_value(),
            "timeout": settings.ssh_timeout,
            "conn_timeout": settings.ssh_timeout,
        }

        if self.device.ssh_key_path:
            connection_params["use_keys"] = True
            connection_params["key_file"] = self.device.ssh_key_path

        if self.device.enable_password.get_secret_value():
            connection_params["secret"] = self.device.enable_password.get_secret_value()

        try:
            logger.info("Connecting to %s (%s)", self.device.name or self.device.hostname, self.device.vendor)
            self._connection = ConnectHandler(**connection_params)
            self.device.status = DeviceStatus.ONLINE
            logger.info("Connected to %s", self.device.hostname)
        except NetmikoAuthenticationException as exc:
            self.device.status = DeviceStatus.AUTH_FAILED
            raise DeviceAuthenticationError(
                f"Authentication failed for {self.device.hostname}: {exc}"
            ) from exc
        except NetmikoTimeoutException as exc:
            self.device.status = DeviceStatus.UNREACHABLE
            raise DeviceConnectionError(
                f"Connection timed out for {self.device.hostname}: {exc}"
            ) from exc
        except Exception as exc:
            self.device.status = DeviceStatus.OFFLINE
            raise DeviceConnectionError(
                f"Failed to connect to {self.device.hostname}: {exc}"
            ) from exc

    def disconnect(self) -> None:
        """Close the SSH connection."""
        if self._connection:
            try:
                self._connection.disconnect()
            except Exception:
                logger.warning("Error disconnecting from %s", self.device.hostname)
            finally:
                self._connection = None

    def send_command(self, command: str) -> str:
        """Send a command to the device and return the output.

        Args:
            command: CLI command to execute.

        Returns:
            Command output as a string.

        Raises:
            DeviceConnectionError: If not connected.
        """
        if not self._connection:
            raise DeviceConnectionError(f"Not connected to {self.device.hostname}")

        logger.debug("Sending command to %s: %s", self.device.hostname, command)
        start = time.monotonic()
        output = self._connection.send_command(command, read_timeout=settings.ssh_timeout)
        elapsed = time.monotonic() - start
        logger.debug("Command completed in %.2fs", elapsed)
        return output

    @abstractmethod
    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware information from the device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If firmware cannot be determined.
        """

    def __enter__(self) -> "BaseConnector":
        """Context manager entry - connect to device."""
        self.connect()
        return self

    def __exit__(self, *args: object) -> None:
        """Context manager exit - disconnect from device."""
        self.disconnect()
