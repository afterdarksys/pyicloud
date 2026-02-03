"""Main CLI entry point for iCloud CLI."""

import click
from rich.console import Console

from icloud_cli.auth import AuthManager
from icloud_cli.commands import devices, photos, drive, contacts, calendar

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def main():
    """iCloud CLI - A fully-featured command-line interface for iCloud."""
    pass


@main.command()
@click.option("--username", "-u", help="iCloud username/email")
@click.option("--china", is_flag=True, help="Use China mainland servers")
def login(username, china):
    """Login to iCloud and save session."""
    auth = AuthManager()
    api = auth.login(username=username, china_mainland=china)
    if api:
        console.print("[bold green]Login successful![/bold green]")


@main.command()
def logout():
    """Logout and clear saved credentials."""
    auth = AuthManager()
    auth.logout()


@main.command()
def status():
    """Check authentication status."""
    auth = AuthManager()
    api = auth.get_api()
    if api:
        console.print(f"[green]Authenticated as: {api.data.get('dsInfo', {}).get('primaryEmail', 'Unknown')}[/green]")


# Register command groups
main.add_command(devices.devices)
main.add_command(photos.photos)
main.add_command(drive.drive)
main.add_command(contacts.contacts)
main.add_command(calendar.calendar)


if __name__ == "__main__":
    main()
