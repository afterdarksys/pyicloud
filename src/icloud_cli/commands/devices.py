"""Device management commands."""

import click
from rich.console import Console
from rich.table import Table

from icloud_cli.auth import AuthManager

console = Console()


@click.group()
def devices():
    """Manage iCloud devices (Find My)."""
    pass


@devices.command()
def list():
    """List all iCloud devices."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    table = Table(title="iCloud Devices", show_header=True, header_style="bold cyan")
    table.add_column("Index", style="dim")
    table.add_column("Name")
    table.add_column("Model")
    table.add_column("Status")
    table.add_column("Battery")

    for idx, device in enumerate(api.devices):
        status = device.status()
        battery_level = status.get("batteryLevel", 0)
        battery_str = f"{int(battery_level * 100)}%" if battery_level else "N/A"

        table.add_row(
            str(idx),
            status.get("name", "Unknown"),
            device.status().get("deviceDisplayName", "Unknown"),
            status.get("deviceStatus", "Unknown"),
            battery_str
        )

    console.print(table)


@devices.command()
@click.argument("device_index", type=int)
def locate(device_index):
    """Get location of a device by index."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        device = api.devices[device_index]
        location = device.location()

        if location:
            console.print(f"[bold cyan]Device Location:[/bold cyan]")
            console.print(f"  Latitude: {location.get('latitude')}")
            console.print(f"  Longitude: {location.get('longitude')}")
            console.print(f"  Accuracy: {location.get('horizontalAccuracy')} meters")
            console.print(f"  Timestamp: {location.get('timeStamp')}")
            console.print(
                f"\n[link=https://maps.google.com/?q={location.get('latitude')},{location.get('longitude')}]"
                f"View on Google Maps[/link]"
            )
        else:
            console.print("[yellow]Location not available[/yellow]")

    except IndexError:
        console.print(f"[red]Device {device_index} not found. Use 'icloud devices list' to see available devices.[/red]")


@devices.command()
@click.argument("device_index", type=int)
def status(device_index):
    """Get detailed status of a device."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        device = api.devices[device_index]
        status = device.status()

        console.print(f"[bold cyan]Device Status:[/bold cyan]")
        console.print(f"  Name: {status.get('name', 'Unknown')}")
        console.print(f"  Model: {status.get('deviceDisplayName', 'Unknown')}")
        console.print(f"  Status: {status.get('deviceStatus', 'Unknown')}")
        console.print(f"  Battery Level: {int(status.get('batteryLevel', 0) * 100)}%")
        console.print(f"  Battery Status: {status.get('batteryStatus', 'Unknown')}")
        console.print(f"  Device Class: {status.get('deviceClass', 'Unknown')}")
        console.print(f"  Model: {status.get('rawDeviceModel', 'Unknown')}")

    except IndexError:
        console.print(f"[red]Device {device_index} not found. Use 'icloud devices list' to see available devices.[/red]")


@devices.command()
@click.argument("device_index", type=int)
@click.option("--message", "-m", help="Custom message to display")
def sound(device_index, message):
    """Play sound on a device."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        device = api.devices[device_index]
        device.play_sound(subject=message)
        console.print(f"[green]Sound played on device {device_index}[/green]")

    except IndexError:
        console.print(f"[red]Device {device_index} not found. Use 'icloud devices list' to see available devices.[/red]")


@devices.command()
@click.argument("device_index", type=int)
@click.option("--message", "-m", required=True, help="Message to display on device")
@click.option("--phone", "-p", help="Contact phone number to display")
def lost_mode(device_index, message, phone):
    """Enable lost mode on a device."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        device = api.devices[device_index]
        device.lost_device(message, phone_number=phone)
        console.print(f"[green]Lost mode enabled on device {device_index}[/green]")

    except IndexError:
        console.print(f"[red]Device {device_index} not found. Use 'icloud devices list' to see available devices.[/red]")
