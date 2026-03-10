"""Juniper JunOS SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.juniper")


class JuniperConnector(BaseConnector):
    """Connector for Juniper JunOS devices.

    Parses 'show version' output to extract JunOS version,
    hardware model, serial number, and hostname.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a Juniper device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("show version")
        info = FirmwareInfo(raw_output=output)

        version_match = re.search(r"Junos:\s+([\w\.\-]+)", output, re.IGNORECASE)
        if not version_match:
            version_match = re.search(r"JUNOS.*\[([\w\.\-]+)\]", output, re.IGNORECASE)

        if version_match:
            info.version = version_match.group(1)
        else:
            logger.error("Could not parse JunOS version from %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse JunOS version on {self.device.hostname}")

        model_match = re.search(r"Model:\s*(\S+)", output, re.IGNORECASE)
        if model_match:
            info.model = model_match.group(1)

        hostname_match = re.search(r"Hostname:\s*(\S+)", output, re.IGNORECASE)
        if hostname_match:
            info.hostname = hostname_match.group(1)

        chassis_output = self.send_command("show chassis hardware")
        serial_match = re.search(r"Chassis\s+(\S+)", chassis_output)
        if serial_match:
            info.serial_number = serial_match.group(1)

        logger.info("Juniper %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
