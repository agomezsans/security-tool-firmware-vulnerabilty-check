"""Main entry point for the Firmware Vulnerability Checker."""

import argparse
import logging
import sys
from pathlib import Path

from src.utils.logging_config import setup_logging


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed argument namespace.
    """
    parser = argparse.ArgumentParser(
        prog="fvc",
        description="Firmware Vulnerability Checker - Network Security Tool",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Launch dashboard (default)
    launch_parser = subparsers.add_parser("launch", help="Launch the dashboard")
    launch_parser.add_argument(
        "--browser", action="store_true",
        help="Open in browser instead of desktop window",
    )

    # Import devices
    import_parser = subparsers.add_parser("import", help="Import devices from Excel/CSV")
    import_parser.add_argument("file", type=str, help="Path to Excel (.xlsx) or CSV file")

    # Run scan
    subparsers.add_parser("scan", help="Run an immediate scan of all devices")

    # Create template
    template_parser = subparsers.add_parser("template", help="Create a sample Excel template")
    template_parser.add_argument(
        "--output", type=str, default="data/device_template.xlsx",
        help="Output path for the template file",
    )

    return parser.parse_args()


def main() -> None:
    """Application main entry point."""
    logger = setup_logging()

    args = parse_args()
    command = args.command or "launch"

    from src.desktop.app import DesktopApp
    app = DesktopApp()

    try:
        if command == "launch":
            if getattr(args, "browser", False):
                app.run_browser_mode()
            else:
                app.run()
        elif command == "import":
            count = app.import_devices(args.file)
            logger.info("Successfully imported %d devices", count)
        elif command == "scan":
            app.scan_all_devices()
        elif command == "template":
            app.create_template(args.output)
            logger.info("Template created at %s", args.output)
        else:
            logger.error("Unknown command: %s", command)
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as exc:
        logger.error("Fatal error: %s", exc, exc_info=True)
        sys.exit(1)
    finally:
        app.shutdown()


if __name__ == "__main__":
    main()
