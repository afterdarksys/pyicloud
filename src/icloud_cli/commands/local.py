"""Local device management commands (USB/WiFi connected devices)."""

import click
from rich.console import Console
from rich.table import Table

from icloud_cli.features import requires_device_support, Features

console = Console()


@click.group()
def local():
    """Manage locally connected devices (USB/WiFi)."""
    pass


@local.command()
@requires_device_support
def devices():
    """List locally connected devices."""
    try:
        from pymobiledevice3.lockdown import create_using_usbmux
        from pymobiledevice3.services.device_info import DeviceInfo

        # Get list of connected devices
        devices_list = []

        try:
            lockdown = create_using_usbmux()
            device_info = DeviceInfo(lockdown=lockdown)
            info = device_info.get_device_info()

            devices_list.append({
                'name': info.get('DeviceName', 'Unknown'),
                'model': info.get('ProductType', 'Unknown'),
                'version': info.get('ProductVersion', 'Unknown'),
                'udid': info.get('UniqueDeviceID', 'Unknown')[:16] + '...',
                'serial': info.get('SerialNumber', 'Unknown'),
            })
        except Exception as e:
            console.print(f"[yellow]No devices found or error: {e}[/yellow]")
            return

        if not devices_list:
            console.print("[yellow]No devices connected[/yellow]")
            return

        table = Table(title="Locally Connected Devices", show_header=True, header_style="bold cyan")
        table.add_column("Name")
        table.add_column("Model")
        table.add_column("iOS Version")
        table.add_column("UDID")
        table.add_column("Serial")

        for device in devices_list:
            table.add_row(
                device['name'],
                device['model'],
                device['version'],
                device['udid'],
                device['serial']
            )

        console.print(table)

    except Exception as e:
        console.print(f"[red]Error listing devices: {e}[/red]")


@local.command()
@requires_device_support
def info():
    """Get detailed information about connected device."""
    try:
        from pymobiledevice3.lockdown import create_using_usbmux
        from pymobiledevice3.services.device_info import DeviceInfo

        lockdown = create_using_usbmux()
        device_info = DeviceInfo(lockdown=lockdown)
        info = device_info.get_device_info()

        console.print("[bold cyan]Device Information:[/bold cyan]\n")

        important_keys = [
            ('DeviceName', 'Name'),
            ('ProductType', 'Model'),
            ('ProductVersion', 'iOS Version'),
            ('BuildVersion', 'Build'),
            ('SerialNumber', 'Serial Number'),
            ('UniqueDeviceID', 'UDID'),
            ('WiFiAddress', 'WiFi MAC'),
            ('BluetoothAddress', 'Bluetooth MAC'),
            ('CPUArchitecture', 'Architecture'),
            ('DeviceClass', 'Device Class'),
            ('ModelNumber', 'Model Number'),
        ]

        for key, label in important_keys:
            value = info.get(key, 'N/A')
            console.print(f"  {label}: {value}")

    except Exception as e:
        console.print(f"[red]Error getting device info: {e}[/red]")
        console.print("[yellow]Make sure a device is connected via USB[/yellow]")


@local.command()
@requires_device_support
def apps():
    """List installed applications."""
    try:
        from pymobiledevice3.lockdown import create_using_usbmux
        from pymobiledevice3.services.installation_proxy import InstallationProxyService

        lockdown = create_using_usbmux()
        installation = InstallationProxyService(lockdown=lockdown)

        console.print("[yellow]Fetching installed apps...[/yellow]")
        apps_dict = installation.get_apps()

        # Filter to user apps (not system apps)
        user_apps = {k: v for k, v in apps_dict.items()
                     if v.get('ApplicationType') == 'User'}

        if not user_apps:
            console.print("[yellow]No user apps found[/yellow]")
            return

        table = Table(title="Installed Applications", show_header=True, header_style="bold cyan")
        table.add_column("Name")
        table.add_column("Bundle ID")
        table.add_column("Version")

        for bundle_id, app_info in sorted(user_apps.items(),
                                          key=lambda x: x[1].get('CFBundleDisplayName', '')):
            name = app_info.get('CFBundleDisplayName', app_info.get('CFBundleName', 'Unknown'))
            version = app_info.get('CFBundleShortVersionString', 'Unknown')

            table.add_row(name, bundle_id, version)

        console.print(table)
        console.print(f"\n[dim]Total: {len(user_apps)} apps[/dim]")

    except Exception as e:
        console.print(f"[red]Error listing apps: {e}[/red]")


@local.command()
@requires_device_support
@click.option('--output', '-o', default='device_backup', help='Backup directory')
def backup(output):
    """Create a backup of the connected device."""
    console.print("[yellow]Device backup functionality requires additional setup.[/yellow]")
    console.print("This feature uses pymobiledevice3's backup service.")
    console.print("\n[cyan]For now, you can use:[/cyan]")
    console.print("  pymobiledevice3 backup2 backup --full <output_directory>")
    console.print("\n[dim]Full integration coming in a future update![/dim]")


@local.command()
@requires_device_support
def syslog():
    """Stream device system log."""
    console.print("[yellow]Syslog streaming requires additional setup.[/yellow]")
    console.print("This feature uses pymobiledevice3's syslog service.")
    console.print("\n[cyan]For now, you can use:[/cyan]")
    console.print("  pymobiledevice3 syslog live")
    console.print("\n[dim]Full integration coming in a future update![/dim]")


@local.command()
@requires_device_support
def screenshot():
    """Take a screenshot of the connected device."""
    console.print("[yellow]Screenshot functionality requires additional setup.[/yellow]")
    console.print("This feature uses pymobiledevice3's screenshot service.")
    console.print("\n[cyan]For now, you can use:[/cyan]")
    console.print("  pymobiledevice3 developer dvt screenshot output.png")
    console.print("\n[dim]Full integration coming in a future update![/dim]")
