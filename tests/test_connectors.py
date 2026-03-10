"""Tests for connector factory and base connector."""

import pytest

from src.connectors.cisco import CiscoConnector
from src.connectors.factory import ConnectorFactory
from src.connectors.fortinet import FortinetConnector
from src.connectors.juniper import JuniperConnector
from src.connectors.meraki import MerakiConnector
from src.connectors.palo_alto import PaloAltoConnector
from src.connectors.unifi import UnifiConnector
from src.models.device import Device, DeviceVendor


class TestConnectorFactory:
    """Tests for the ConnectorFactory."""

    @pytest.mark.parametrize(
        "vendor,expected_class",
        [
            (DeviceVendor.CISCO, CiscoConnector),
            (DeviceVendor.JUNIPER, JuniperConnector),
            (DeviceVendor.FORTINET, FortinetConnector),
            (DeviceVendor.PALO_ALTO, PaloAltoConnector),
            (DeviceVendor.MERAKI, MerakiConnector),
            (DeviceVendor.UNIFI, UnifiConnector),
        ],
    )
    def test_factory_creates_correct_connector(self, vendor: DeviceVendor, expected_class: type) -> None:
        """Test that the factory creates the correct connector type for each vendor."""
        device = Device(hostname="10.0.0.1", vendor=vendor, username="admin")
        connector = ConnectorFactory.create(device)
        assert isinstance(connector, expected_class)
