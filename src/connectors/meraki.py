"""Cisco Meraki SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.meraki")


class MerakiConnector(BaseConnector):
    """Connector for Cisco Meraki devices.

    Meraki devices expose limited SSH access. This connector
    parses 'show version' or 'show system info' to extract
    firmware version and model information.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a Meraki device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("show ver")
        info = FirmwareInfo(raw_output=output)

        version_match = re.search(r"Firmware Version:\s*([\w\.\-]+)", output, re.IGNORECASE)
        if not version_match:
            version_match = re.search(r"Version\s+([\w\.\-]+)", output, re.IGNORECASE)

        if version_match:
            info.version = version_match.group(1)
        else:
            logger.error("Could not parse Meraki firmware version from %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse Meraki firmware version on {self.device.hostname}")

        model_match = re.search(r"Model:\s*(\S+)", output, re.IGNORECASE)
        if model_match:
            info.model = model_match.group(1)

        serial_match = re.search(r"Serial:\s*(\S+)", output, re.IGNORECASE)
        if serial_match:
            info.serial_number = serial_match.group(1)

        logger.info("Meraki %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
