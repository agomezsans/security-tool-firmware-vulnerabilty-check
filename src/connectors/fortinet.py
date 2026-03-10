"""Fortinet FortiGate SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.fortinet")


class FortinetConnector(BaseConnector):
    """Connector for FortiGate / FortiOS devices.

    Parses 'get system status' output to extract FortiOS version,
    hardware model, serial number, and hostname.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a FortiGate device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("get system status")
        info = FirmwareInfo(raw_output=output)

        version_match = re.search(r"Version:\s*\S+\s+(v[\d\.]+)", output, re.IGNORECASE)
        if not version_match:
            version_match = re.search(r"Firmware Version.*?(v[\d\.]+)", output, re.IGNORECASE)

        if version_match:
            info.version = version_match.group(1)
        else:
            logger.error("Could not parse FortiOS version from %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse FortiOS version on {self.device.hostname}")

        model_match = re.search(r"Platform Full Name\s*:\s*(.+)", output, re.IGNORECASE)
        if not model_match:
            model_match = re.search(r"Version:\s*(\S+)\s", output)
        if model_match:
            info.model = model_match.group(1).strip()

        serial_match = re.search(r"Serial-Number:\s*(\S+)", output, re.IGNORECASE)
        if serial_match:
            info.serial_number = serial_match.group(1)

        hostname_match = re.search(r"Hostname:\s*(\S+)", output, re.IGNORECASE)
        if hostname_match:
            info.hostname = hostname_match.group(1)

        logger.info("FortiGate %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
