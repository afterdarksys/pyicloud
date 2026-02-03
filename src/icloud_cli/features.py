"""Feature detection and availability checking."""

from functools import wraps
from typing import Optional

from rich.console import Console

console = Console()


class Features:
    """Detects and manages available features based on installed dependencies."""

    _pymobiledevice3 = None
    _checked_pymobiledevice3 = False

    @classmethod
    def has_device_support(cls) -> bool:
        """Check if pymobiledevice3 is available for local device management."""
        if not cls._checked_pymobiledevice3:
            try:
                import pymobiledevice3
                cls._pymobiledevice3 = pymobiledevice3
                cls._checked_pymobiledevice3 = True
            except ImportError:
                cls._pymobiledevice3 = None
                cls._checked_pymobiledevice3 = True

        return cls._pymobiledevice3 is not None

    @classmethod
    def get_pymobiledevice3(cls):
        """Get pymobiledevice3 module if available."""
        if cls.has_device_support():
            return cls._pymobiledevice3
        return None

    @classmethod
    def check_all_features(cls) -> dict:
        """Check all optional features and return availability."""
        return {
            "cloud": True,  # Always available (core dependency)
            "device": cls.has_device_support(),
        }

    @classmethod
    def print_feature_status(cls):
        """Print current feature availability."""
        features = cls.check_all_features()

        console.print("\n[bold cyan]iCloud CLI - Feature Status[/bold cyan]\n")

        # Cloud features (always available)
        console.print("  [green]✓[/green] Cloud Services (iCloud API)")
        console.print("    • Devices (Find My)")
        console.print("    • Photos (iCloud Photo Library)")
        console.print("    • Drive (iCloud Drive)")
        console.print("    • Contacts")
        console.print("    • Calendar")

        # Device features (optional)
        console.print()
        if features["device"]:
            console.print("  [green]✓[/green] Local Device Management (USB/WiFi)")
            console.print("    • File system access")
            console.print("    • App management")
            console.print("    • Device backup/restore")
            console.print("    • Developer features")
        else:
            console.print("  [yellow]○[/yellow] Local Device Management (Not installed)")
            console.print("    [dim]Install with: pip install icloud-cli[device][/dim]")

        console.print()


def requires_device_support(func):
    """Decorator to check if device support is available before running command."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not Features.has_device_support():
            console.print("[red]This feature requires pymobiledevice3.[/red]")
            console.print("[yellow]Install with:[/yellow] pip install icloud-cli[device]")
            console.print("\nOr install all features: pip install icloud-cli[full]")
            return None
        return func(*args, **kwargs)
    return wrapper
