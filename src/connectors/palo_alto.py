"""Palo Alto PAN-OS SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.paloalto")


class PaloAltoConnector(BaseConnector):
    """Connector for Palo Alto PAN-OS devices.

    Parses 'show system info' output to extract PAN-OS version,
    hardware model, serial number, and hostname.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a Palo Alto device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("show system info")
        info = FirmwareInfo(raw_output=output)

        version_match = re.search(r"sw-version:\s*([\d\.\-]+)", output, re.IGNORECASE)
        if version_match:
            info.version = version_match.group(1)
        else:
            logger.error("Could not parse PAN-OS version from %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse PAN-OS version on {self.device.hostname}")

        model_match = re.search(r"model:\s*(\S+)", output, re.IGNORECASE)
        if model_match:
            info.model = model_match.group(1)

        serial_match = re.search(r"serial:\s*(\S+)", output, re.IGNORECASE)
        if serial_match:
            info.serial_number = serial_match.group(1)

        hostname_match = re.search(r"hostname:\s*(\S+)", output, re.IGNORECASE)
        if hostname_match:
            info.hostname = hostname_match.group(1)

        logger.info("PaloAlto %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
