"""Device data models."""

from datetime import datetime
from enum import StrEnum
from typing import Optional

from pydantic import BaseModel, Field, SecretStr


class DeviceVendor(StrEnum):
    """Supported network device vendors."""

    CISCO = "cisco"
    JUNIPER = "juniper"
    FORTINET = "fortinet"
    PALO_ALTO = "palo_alto"
    MERAKI = "meraki"
    UNIFI = "unifi"


class DeviceStatus(StrEnum):
    """Current device status."""

    ONLINE = "online"
    OFFLINE = "offline"
    UNREACHABLE = "unreachable"
    AUTH_FAILED = "auth_failed"
    UNKNOWN = "unknown"


class Device(BaseModel):
    """Represents a network device to be scanned.

    Attributes:
        id: Unique device identifier.
        hostname: Device hostname or IP address.
        vendor: Device vendor/manufacturer.
        device_type: Specific device type for SSH connection (netmiko device_type).
        port: SSH port number.
        username: SSH username.
        password: SSH password (stored securely).
        ssh_key_path: Optional path to SSH private key.
        enable_password: Optional enable/privileged mode password.
        name: Human-readable device name.
        location: Physical or logical location.
        firmware_version: Last known firmware version.
        model: Device hardware model.
        serial_number: Device serial number.
        status: Current device status.
        last_scanned: Timestamp of last successful scan.
        tags: Arbitrary tags for grouping/filtering.
    """

    id: Optional[int] = None
    hostname: str
    vendor: DeviceVendor
    device_type: str = ""
    port: int = 22
    username: str
    password: SecretStr = SecretStr("")
    ssh_key_path: Optional[str] = None
    enable_password: SecretStr = SecretStr("")
    name: str = ""
    location: str = ""
    firmware_version: str = ""
    model: str = ""
    serial_number: str = ""
    status: DeviceStatus = DeviceStatus.UNKNOWN
    last_scanned: Optional[datetime] = None
    tags: list[str] = Field(default_factory=list)

    model_config = {"arbitrary_types_allowed": True}

    def get_netmiko_device_type(self) -> str:
        """Return the netmiko device_type string for this device.

        Returns:
            Netmiko-compatible device type string.
        """
        if self.device_type:
            return self.device_type

        vendor_map: dict[DeviceVendor, str] = {
            DeviceVendor.CISCO: "cisco_ios",
            DeviceVendor.JUNIPER: "juniper_junos",
            DeviceVendor.FORTINET: "fortinet",
            DeviceVendor.PALO_ALTO: "paloalto_panos",
            DeviceVendor.MERAKI: "cisco_ios",
            DeviceVendor.UNIFI: "linux",
        }
        return vendor_map.get(self.vendor, "autodetect")
