"""Connector factory for creating vendor-specific connectors."""

import logging

from src.connectors.base import BaseConnector
from src.connectors.cisco import CiscoConnector
from src.connectors.fortinet import FortinetConnector
from src.connectors.juniper import JuniperConnector
from src.connectors.meraki import MerakiConnector
from src.connectors.palo_alto import PaloAltoConnector
from src.connectors.unifi import UnifiConnector
from src.models.device import Device, DeviceVendor

logger = logging.getLogger("fvc.connector.factory")

_VENDOR_CONNECTORS: dict[DeviceVendor, type[BaseConnector]] = {
    DeviceVendor.CISCO: CiscoConnector,
    DeviceVendor.JUNIPER: JuniperConnector,
    DeviceVendor.FORTINET: FortinetConnector,
    DeviceVendor.PALO_ALTO: PaloAltoConnector,
    DeviceVendor.MERAKI: MerakiConnector,
    DeviceVendor.UNIFI: UnifiConnector,
}


class ConnectorFactory:
    """Factory class for creating vendor-specific SSH connectors.

    Uses the device vendor field to select the appropriate connector
    implementation.
    """

    @staticmethod
    def create(device: Device) -> BaseConnector:
        """Create a connector instance for the given device.

        Args:
            device: The network device to connect to.

        Returns:
            Vendor-specific connector instance.

        Raises:
            ValueError: If the device vendor is not supported.
        """
        connector_class = _VENDOR_CONNECTORS.get(device.vendor)
        if not connector_class:
            raise ValueError(f"Unsupported vendor: {device.vendor}")

        logger.debug("Creating %s connector for %s", device.vendor, device.hostname)
        return connector_class(device)
