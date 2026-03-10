"""SQLite database manager for persisting devices and scan results."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from config.settings import settings
from src.models.device import Device, DeviceStatus, DeviceVendor
from src.models.scan_result import RecommendedAction, ScanResult, ScanStatus
from src.models.vulnerability import SeverityLevel, Vulnerability

logger = logging.getLogger("fvc.inventory.db")

Base = declarative_base()


class DeviceRecord(Base):
    """SQLAlchemy model for persisting device information.

    Attributes:
        id: Primary key.
        hostname: Device hostname or IP.
        vendor: Vendor identifier.
        device_type: Netmiko device type.
        port: SSH port.
        username: SSH username.
        name: Human-friendly device name.
        location: Device location.
        firmware_version: Last known firmware.
        model: Hardware model.
        serial_number: Serial number.
        status: Device status.
        last_scanned: Last scan timestamp.
        tags: JSON-encoded tag list.
    """

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    hostname = Column(String(255), nullable=False, unique=True)
    vendor = Column(String(50), nullable=False)
    device_type = Column(String(50), default="")
    port = Column(Integer, default=22)
    username = Column(String(100), default="")
    name = Column(String(255), default="")
    location = Column(String(255), default="")
    firmware_version = Column(String(100), default="")
    model = Column(String(100), default="")
    serial_number = Column(String(100), default="")
    status = Column(String(20), default="unknown")
    last_scanned = Column(DateTime, nullable=True)
    tags = Column(Text, default="[]")


class ScanResultRecord(Base):
    """SQLAlchemy model for persisting scan results.

    Attributes:
        id: Primary key.
        device_hostname: FK reference to device.
        scan_timestamp: When scan occurred.
        status: Scan status string.
        firmware_detected: Detected firmware version.
        model_detected: Detected hardware model.
        serial_detected: Detected serial number.
        vulnerability_count: Number of CVEs found.
        critical_count: Number of critical CVEs.
        max_cvss: Highest CVSS score.
        risk_level: Overall risk assessment.
        vulnerabilities_json: JSON-encoded vulnerability list.
        recommendations_json: JSON-encoded recommendations list.
        error_message: Error details if scan failed.
        scan_duration_seconds: Scan duration.
    """

    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_hostname = Column(String(255), nullable=False)
    scan_timestamp = Column(DateTime, default=datetime.now)
    status = Column(String(20), default="pending")
    firmware_detected = Column(String(100), default="")
    model_detected = Column(String(100), default="")
    serial_detected = Column(String(100), default="")
    vulnerability_count = Column(Integer, default=0)
    critical_count = Column(Integer, default=0)
    max_cvss = Column(Float, default=0.0)
    risk_level = Column(String(20), default="Clean")
    vulnerabilities_json = Column(Text, default="[]")
    recommendations_json = Column(Text, default="[]")
    error_message = Column(Text, default="")
    scan_duration_seconds = Column(Float, default=0.0)


class DatabaseManager:
    """Manages SQLite database operations for devices and scan results.

    Provides CRUD operations and query methods for the dashboard.
    """

    def __init__(self, db_url: Optional[str] = None) -> None:
        """Initialize the database manager.

        Args:
            db_url: SQLAlchemy database URL. Defaults to settings value.
        """
        url = db_url or settings.database_url
        db_path = url.replace("sqlite:///", "")
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self._engine = create_engine(url, echo=False)
        self._session_factory = sessionmaker(bind=self._engine)
        Base.metadata.create_all(self._engine)
        logger.info("Database initialized at %s", url)

    def _get_session(self) -> Session:
        """Create a new database session.

        Returns:
            SQLAlchemy session instance.
        """
        return self._session_factory()

    def save_device(self, device: Device) -> None:
        """Insert or update a device record.

        Args:
            device: Device to persist.
        """
        with self._get_session() as session:
            existing = session.query(DeviceRecord).filter_by(hostname=device.hostname).first()
            if existing:
                existing.vendor = device.vendor.value
                existing.device_type = device.device_type
                existing.port = device.port
                existing.username = device.username
                existing.name = device.name
                existing.location = device.location
                existing.firmware_version = device.firmware_version
                existing.model = device.model
                existing.serial_number = device.serial_number
                existing.status = device.status.value
                existing.last_scanned = device.last_scanned
                existing.tags = json.dumps(device.tags)
            else:
                record = DeviceRecord(
                    hostname=device.hostname,
                    vendor=device.vendor.value,
                    device_type=device.device_type,
                    port=device.port,
                    username=device.username,
                    name=device.name,
                    location=device.location,
                    firmware_version=device.firmware_version,
                    model=device.model,
                    serial_number=device.serial_number,
                    status=device.status.value,
                    last_scanned=device.last_scanned,
                    tags=json.dumps(device.tags),
                )
                session.add(record)
            session.commit()

    def save_scan_result(self, result: ScanResult) -> None:
        """Persist a scan result to the database.

        Args:
            result: ScanResult to save.
        """
        vulns_data = [
            {
                "cve_id": v.cve_id,
                "description": v.description[:500],
                "severity": v.severity.value,
                "cvss_score": v.cvss_score,
                "fixed_version": v.fixed_version,
                "references": v.references[:3],
            }
            for v in result.vulnerabilities
        ]

        recs_data = [
            {
                "priority": r.priority,
                "action": r.action,
                "target_version": r.target_version,
                "vulnerability_count": r.vulnerability_count,
                "max_cvss": r.max_cvss,
            }
            for r in result.recommendations
        ]

        record = ScanResultRecord(
            device_hostname=result.device.hostname,
            scan_timestamp=result.scan_timestamp,
            status=result.status.value,
            firmware_detected=result.firmware_detected,
            model_detected=result.model_detected,
            serial_detected=result.serial_detected,
            vulnerability_count=result.vulnerability_count,
            critical_count=result.critical_count,
            max_cvss=result.max_cvss_score,
            risk_level=result.risk_level,
            vulnerabilities_json=json.dumps(vulns_data),
            recommendations_json=json.dumps(recs_data),
            error_message=result.error_message,
            scan_duration_seconds=result.scan_duration_seconds,
        )

        with self._get_session() as session:
            session.add(record)
            session.commit()

    def get_all_devices(self) -> list[Device]:
        """Retrieve all devices from the database.

        Returns:
            List of Device objects.
        """
        with self._get_session() as session:
            records = session.query(DeviceRecord).all()
            return [self._record_to_device(r) for r in records]

    def get_latest_scan_results(self) -> list[dict]:
        """Get the most recent scan result for each device.

        Returns:
            List of scan result dictionaries for dashboard rendering.
        """
        with self._get_session() as session:
            from sqlalchemy import func

            subquery = (
                session.query(
                    ScanResultRecord.device_hostname,
                    func.max(ScanResultRecord.scan_timestamp).label("latest"),
                )
                .group_by(ScanResultRecord.device_hostname)
                .subquery()
            )

            results = (
                session.query(ScanResultRecord)
                .join(
                    subquery,
                    (ScanResultRecord.device_hostname == subquery.c.device_hostname)
                    & (ScanResultRecord.scan_timestamp == subquery.c.latest),
                )
                .all()
            )

            return [self._scan_record_to_dict(r) for r in results]

    def get_scan_history(self, hostname: str, limit: int = 30) -> list[dict]:
        """Get scan history for a specific device.

        Args:
            hostname: Device hostname to query.
            limit: Maximum number of results.

        Returns:
            List of scan result dictionaries ordered by timestamp.
        """
        with self._get_session() as session:
            records = (
                session.query(ScanResultRecord)
                .filter_by(device_hostname=hostname)
                .order_by(ScanResultRecord.scan_timestamp.desc())
                .limit(limit)
                .all()
            )
            return [self._scan_record_to_dict(r) for r in records]

    @staticmethod
    def _record_to_device(record: DeviceRecord) -> Device:
        """Convert a DeviceRecord to a Device model.

        Args:
            record: Database record.

        Returns:
            Device model instance.
        """
        return Device(
            id=record.id,
            hostname=record.hostname,
            vendor=DeviceVendor(record.vendor),
            device_type=record.device_type or "",
            port=record.port or 22,
            username=record.username or "",
            name=record.name or "",
            location=record.location or "",
            firmware_version=record.firmware_version or "",
            model=record.model or "",
            serial_number=record.serial_number or "",
            status=DeviceStatus(record.status) if record.status else DeviceStatus.UNKNOWN,
            last_scanned=record.last_scanned,
            tags=json.loads(record.tags) if record.tags else [],
        )

    @staticmethod
    def _scan_record_to_dict(record: ScanResultRecord) -> dict:
        """Convert a ScanResultRecord to a dictionary for dashboard use.

        Args:
            record: Database record.

        Returns:
            Dictionary representation of the scan result.
        """
        return {
            "id": record.id,
            "device_hostname": record.device_hostname,
            "scan_timestamp": record.scan_timestamp.isoformat() if record.scan_timestamp else "",
            "status": record.status,
            "firmware_detected": record.firmware_detected,
            "model_detected": record.model_detected,
            "serial_detected": record.serial_detected,
            "vulnerability_count": record.vulnerability_count,
            "critical_count": record.critical_count,
            "max_cvss": record.max_cvss,
            "risk_level": record.risk_level,
            "vulnerabilities": json.loads(record.vulnerabilities_json) if record.vulnerabilities_json else [],
            "recommendations": json.loads(record.recommendations_json) if record.recommendations_json else [],
            "error_message": record.error_message,
            "scan_duration_seconds": record.scan_duration_seconds,
        }
