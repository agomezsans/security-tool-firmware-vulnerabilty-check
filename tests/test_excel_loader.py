"""Tests for Excel inventory loader."""

import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.inventory.excel_loader import ExcelInventoryLoader
from src.models.device import DeviceVendor
from src.utils.exceptions import InventoryLoadError


class TestExcelInventoryLoader:
    """Tests for the ExcelInventoryLoader."""

    def test_load_valid_excel(self, tmp_path: Path) -> None:
        """Test loading a valid Excel file."""
        data = {
            "hostname": ["192.168.1.1", "10.0.0.1"],
            "vendor": ["cisco", "juniper"],
            "username": ["admin", "root"],
            "password": ["pass1", "pass2"],
        }
        file_path = tmp_path / "devices.xlsx"
        pd.DataFrame(data).to_excel(file_path, index=False, engine="openpyxl")

        loader = ExcelInventoryLoader()
        devices = loader.load(file_path)

        assert len(devices) == 2
        assert devices[0].hostname == "192.168.1.1"
        assert devices[0].vendor == DeviceVendor.CISCO
        assert devices[1].vendor == DeviceVendor.JUNIPER

    def test_load_csv(self, tmp_path: Path) -> None:
        """Test loading a CSV file."""
        data = {
            "hostname": ["172.16.0.1"],
            "vendor": ["fortinet"],
            "username": ["admin"],
            "password": ["pass"],
        }
        file_path = tmp_path / "devices.csv"
        pd.DataFrame(data).to_csv(file_path, index=False)

        loader = ExcelInventoryLoader()
        devices = loader.load(file_path)

        assert len(devices) == 1
        assert devices[0].vendor == DeviceVendor.FORTINET

    def test_load_missing_file(self) -> None:
        """Test that missing file raises InventoryLoadError."""
        loader = ExcelInventoryLoader()
        with pytest.raises(InventoryLoadError):
            loader.load("/nonexistent/file.xlsx")

    def test_create_template(self, tmp_path: Path) -> None:
        """Test template creation."""
        output = tmp_path / "template.xlsx"
        ExcelInventoryLoader.create_template(output)
        assert output.exists()
