"""Excel-based device inventory loader."""

import logging
from pathlib import Path

import pandas as pd
from pydantic import SecretStr

from src.models.device import Device, DeviceVendor
from src.utils.exceptions import InventoryLoadError

logger = logging.getLogger("fvc.inventory.excel")

# Expected column mappings (Excel column name -> Device field)
_COLUMN_MAP: dict[str, str] = {
    "hostname": "hostname",
    "host": "hostname",
    "ip": "hostname",
    "ip_address": "hostname",
    "vendor": "vendor",
    "brand": "vendor",
    "manufacturer": "vendor",
    "device_type": "device_type",
    "type": "device_type",
    "port": "port",
    "ssh_port": "port",
    "username": "username",
    "user": "username",
    "password": "password",
    "pass": "password",
    "ssh_key": "ssh_key_path",
    "ssh_key_path": "ssh_key_path",
    "enable_password": "enable_password",
    "enable": "enable_password",
    "name": "name",
    "device_name": "name",
    "location": "location",
    "site": "location",
    "tags": "tags",
}

_VENDOR_ALIASES: dict[str, DeviceVendor] = {
    "cisco": DeviceVendor.CISCO,
    "ios": DeviceVendor.CISCO,
    "juniper": DeviceVendor.JUNIPER,
    "junos": DeviceVendor.JUNIPER,
    "fortinet": DeviceVendor.FORTINET,
    "fortigate": DeviceVendor.FORTINET,
    "fortios": DeviceVendor.FORTINET,
    "palo alto": DeviceVendor.PALO_ALTO,
    "paloalto": DeviceVendor.PALO_ALTO,
    "palo_alto": DeviceVendor.PALO_ALTO,
    "pan-os": DeviceVendor.PALO_ALTO,
    "meraki": DeviceVendor.MERAKI,
    "unifi": DeviceVendor.UNIFI,
    "ubiquiti": DeviceVendor.UNIFI,
}


class ExcelInventoryLoader:
    """Loads device inventory from Excel (.xlsx) or CSV files.

    Supports flexible column naming via alias mapping and
    auto-detects vendor from string aliases.
    """

    def load(self, file_path: str | Path) -> list[Device]:
        """Load devices from an Excel or CSV file.

        Args:
            file_path: Path to the inventory file.

        Returns:
            List of parsed Device objects.

        Raises:
            InventoryLoadError: If the file cannot be read or parsed.
        """
        path = Path(file_path)
        if not path.exists():
            raise InventoryLoadError(f"Inventory file not found: {path}")

        try:
            if path.suffix.lower() == ".csv":
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path, engine="openpyxl")
        except Exception as exc:
            raise InventoryLoadError(f"Failed to read inventory file {path}: {exc}") from exc

        df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
        logger.info("Loaded %d rows from %s (columns: %s)", len(df), path.name, list(df.columns))

        devices: list[Device] = []
        for idx, row in df.iterrows():
            try:
                device = self._parse_row(row, idx)
                devices.append(device)
            except Exception as exc:
                logger.warning("Skipping row %s: %s", idx, exc)

        logger.info("Parsed %d devices from %s", len(devices), path.name)
        return devices

    def _parse_row(self, row: pd.Series, row_index: int | object) -> Device:
        """Parse a single DataFrame row into a Device object.

        Args:
            row: Pandas Series representing one row.
            row_index: Row index for error reporting.

        Returns:
            Parsed Device object.

        Raises:
            ValueError: If required fields are missing.
        """
        mapped: dict[str, object] = {}
        for col_name, value in row.items():
            field_name = _COLUMN_MAP.get(str(col_name))
            if field_name and pd.notna(value):
                mapped[field_name] = value

        if "hostname" not in mapped:
            raise ValueError(f"Row {row_index}: missing hostname/IP column")
        if "vendor" not in mapped:
            raise ValueError(f"Row {row_index}: missing vendor column")

        vendor_str = str(mapped["vendor"]).strip().lower()
        vendor = _VENDOR_ALIASES.get(vendor_str)
        if not vendor:
            raise ValueError(f"Row {row_index}: unknown vendor '{mapped['vendor']}'")

        password = SecretStr(str(mapped.get("password", "")))
        enable_password = SecretStr(str(mapped.get("enable_password", "")))

        tags_raw = mapped.get("tags", "")
        tags = [t.strip() for t in str(tags_raw).split(",") if t.strip()] if tags_raw else []

        return Device(
            hostname=str(mapped["hostname"]).strip(),
            vendor=vendor,
            device_type=str(mapped.get("device_type", "")).strip(),
            port=int(mapped.get("port", 22)),
            username=str(mapped.get("username", "")).strip(),
            password=password,
            ssh_key_path=str(mapped["ssh_key_path"]).strip() if mapped.get("ssh_key_path") else None,
            enable_password=enable_password,
            name=str(mapped.get("name", "")).strip(),
            location=str(mapped.get("location", "")).strip(),
            tags=tags,
        )

    @staticmethod
    def create_template(output_path: str | Path) -> None:
        """Create a sample Excel template for device inventory.

        Args:
            output_path: Path where the template file should be saved.
        """
        template_data = {
            "hostname": ["192.168.1.1", "10.0.0.1", "172.16.0.1"],
            "vendor": ["cisco", "juniper", "fortinet"],
            "port": [22, 22, 22],
            "username": ["admin", "admin", "admin"],
            "password": ["password123", "password123", "password123"],
            "enable_password": ["enable123", "", ""],
            "name": ["Core-Switch-01", "Edge-Router-01", "FW-Primary"],
            "location": ["DC1-Rack-A1", "DC1-Rack-B3", "DC1-Rack-C1"],
            "tags": ["core,switch", "edge,router", "firewall,perimeter"],
        }
        df = pd.DataFrame(template_data)
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(path, index=False, engine="openpyxl")
        logger.info("Template created at %s", path)
