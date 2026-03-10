# Firmware Vulnerability Checker (FVC)

Network-managed firmware vulnerability scanner that connects to network devices via SSH, detects firmware versions, correlates them against the NIST NVD vulnerability database, and presents results on a modern, futuristic security dashboard.

## Supported Vendors

| Vendor | Device Types | Detection Method |
|--------|-------------|-----------------|
| **Cisco** | IOS, IOS-XE, NX-OS | `show version` + `show inventory` |
| **Juniper** | JunOS (SRX, EX, MX, QFX) | `show version` + `show chassis hardware` |
| **Fortinet** | FortiGate / FortiOS | `get system status` |
| **Palo Alto** | PAN-OS | `show system info` |
| **Meraki** | MR, MS, MX | `show ver` |
| **Ubiquiti** | UniFi (USG, USW, UAP) | `/etc/version` + `/etc/board.info` |

## Architecture

```
src/
  models/          # Pydantic data models (Device, Vulnerability, ScanResult)
  connectors/      # Vendor-specific SSH connectors (Netmiko-based)
  vulnerability/   # NVD API client and vulnerability checker engine
  inventory/       # Excel/CSV loader and SQLite database manager
  scanner/         # Scan orchestrator (concurrent) and APScheduler
  dashboard/       # Dash/Plotly futuristic web dashboard
  desktop/         # pywebview Windows desktop wrapper
  utils/           # Logging, custom exceptions
config/            # Pydantic Settings (env-driven configuration)
tests/             # Pytest test suite
```

## Quick Start

### 1. Install

```bash
pip install -e ".[dev]"
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your NVD API key and preferences
```

Get a free NVD API key at: https://nvd.nist.gov/developers/request-an-api-key

### 3. Import Devices

Create an Excel file with your device inventory, or generate a template:

```bash
# Generate a template Excel file
fvc template --output data/devices.xlsx

# Import your device inventory
fvc import data/devices.xlsx
```

**Excel columns:** `hostname`, `vendor`, `username`, `password`, `port`, `name`, `location`, `tags`

### 4. Launch

```bash
# Desktop mode (native window via pywebview)
fvc launch

# Browser mode
fvc launch --browser

# Run an immediate scan
fvc scan
```

## Dashboard Features

- **Real-time metrics**: Total devices, vulnerabilities, critical CVEs, at-risk vs clean devices
- **Severity distribution**: Donut chart with critical/high/medium/low breakdown
- **Vendor breakdown**: Bar chart comparing device count vs vulnerability count per vendor
- **Vulnerability trend**: Line chart tracking vulnerability counts over time
- **Device table**: Sortable, filterable table with risk-level highlighting
- **Device detail panel**: Click any device to see CVE list and upgrade recommendations
- **Auto-refresh**: Dashboard refreshes every 60 seconds
- **Scan Now**: Trigger on-demand scans from the dashboard

## Scheduled Scans

Scans run automatically based on the cron schedule in `.env` (default: daily at 2:00 AM):

```
SCAN_SCHEDULE_CRON=0 2 * * *
```

## Configuration

All settings are configurable via environment variables (prefix-free) or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `NVD_API_KEY` | (empty) | NVD API key for higher rate limits |
| `DATABASE_URL` | `sqlite:///data/devices.db` | Database connection string |
| `DASHBOARD_HOST` | `127.0.0.1` | Dashboard bind address |
| `DASHBOARD_PORT` | `8050` | Dashboard port |
| `SSH_TIMEOUT` | `30` | SSH connection timeout (seconds) |
| `SCAN_SCHEDULE_CRON` | `0 2 * * *` | Cron schedule for automated scans |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

## Running Tests

```bash
pytest tests/ -v
```

## Security Notes

- Device passwords are stored using Pydantic `SecretStr` (never logged in plaintext)
- SSH credentials in Excel files should be properly secured with file permissions
- The dashboard binds to `127.0.0.1` by default (localhost only)
- NVD API keys are loaded from environment variables, never hardcoded

## Requirements

- Python 3.11+
- Network connectivity to target devices (SSH) and NVD API (HTTPS)
- For desktop mode: pywebview (`pip install pywebview`)
