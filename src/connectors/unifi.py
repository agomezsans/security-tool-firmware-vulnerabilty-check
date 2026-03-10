"""Ubiquiti UniFi SSH connector for firmware detection."""

import logging
import re

from src.connectors.base import BaseConnector, FirmwareInfo
from src.utils.exceptions import FirmwareDetectionError

logger = logging.getLogger("fvc.connector.unifi")


class UnifiConnector(BaseConnector):
    """Connector for Ubiquiti UniFi devices.

    UniFi devices run a Linux-based OS. This connector parses
    'info' or system files to extract firmware version and model.
    """

    def get_firmware_info(self) -> FirmwareInfo:
        """Retrieve firmware info from a UniFi device.

        Returns:
            Parsed firmware information.

        Raises:
            FirmwareDetectionError: If the version cannot be parsed.
        """
        output = self.send_command("cat /etc/version")
        info = FirmwareInfo(raw_output=output)

        version_match = re.search(r"([\d\.]+[\w\.\-]*)", output)
        if version_match:
            info.version = version_match.group(1)

        if not info.version:
            info_output = self.send_command("info")
            info.raw_output += "\n" + info_output
            version_match = re.search(r"Version:\s*([\w\.\-]+)", info_output, re.IGNORECASE)
            if version_match:
                info.version = version_match.group(1)

        if not info.version:
            logger.error("Could not parse UniFi firmware version from %s", self.device.hostname)
            raise FirmwareDetectionError(f"Cannot parse UniFi firmware version on {self.device.hostname}")

        board_output = self.send_command("cat /etc/board.info 2>/dev/null || echo ''")
        model_match = re.search(r"board\.name=(.+)", board_output)
        if model_match:
            info.model = model_match.group(1).strip()

        serial_match = re.search(r"board\.serialno=(.+)", board_output)
        if serial_match:
            info.serial_number = serial_match.group(1).strip()

        hostname_output = self.send_command("hostname")
        if hostname_output.strip():
            info.hostname = hostname_output.strip()

        logger.info("UniFi %s: version=%s, model=%s", self.device.hostname, info.version, info.model)
        return info
