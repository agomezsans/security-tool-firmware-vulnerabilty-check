"""Cisco IOS/IOS-XE SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.cisco")


class CiscoConnector(BaseConnector):
    """Connector for Cisco IOS, IOS-XE, and NX-OS devices.

    Parses 'show version' output to extract firmware version,
    hardware model, serial number, and hostname.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a Cisco device via 'show version'.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("show version")
        info = FirmwareInfo(raw_output=output)

        version_patterns = [
            r"Cisco IOS.*Version\s+([\w\.\(\)]+)",
            r"IOS-XE.*Version\s+([\w\.\(\)]+)",
            r"NX-OS.*version\s+([\w\.\(\)]+)",
            r"Version\s+([\d\.]+)",
        ]
        for pattern in version_patterns:
            match = re.search(pattern, output, re.IGNORECASE)
            if match:
                info.version = match.group(1)
                break

        if not info.version:
            logger.error("Could not parse firmware version from Cisco device %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse Cisco firmware version on {self.device.hostname}")

        model_match = re.search(r"(?:cisco|Cisco)\s+([\w\-]+)\s", output)
        if model_match:
            info.model = model_match.group(1)

        serial_output = self.send_command("show inventory")
        serial_match = re.search(r"SN:\s*(\S+)", serial_output)
        if serial_match:
            info.serial_number = serial_match.group(1)

        hostname_match = re.search(r"(\S+)\s+uptime", output)
        if hostname_match:
            info.hostname = hostname_match.group(1)

        logger.info("Cisco %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
