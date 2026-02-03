"""iCloud Drive commands."""

from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

from icloud_cli.auth import AuthManager

console = Console()


@click.group()
def drive():
    """Manage iCloud Drive files."""
    pass


@drive.command()
@click.argument("path", default="/")
def ls(path):
    """List files and folders in iCloud Drive."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        if path == "/":
            items = api.drive.dir()
        else:
            parts = [p for p in path.split("/") if p]
            current = api.drive
            for part in parts:
                current = current[part]
            items = current.dir()

        table = Table(title=f"iCloud Drive: {path}", show_header=True, header_style="bold cyan")
        table.add_column("Name")
        table.add_column("Type")
        table.add_column("Size")
        table.add_column("Modified")

        for item in items:
            item_type = item.type
            size = str(item.size) if hasattr(item, "size") and item.size else "-"
            modified = str(item.date_modified) if hasattr(item, "date_modified") else "-"

            table.add_row(item.name, item_type, size, modified)

        console.print(table)

    except Exception as e:
        console.print(f"[red]Error listing directory: {e}[/red]")


@drive.command()
@click.argument("remote_path")
@click.option("--output", "-o", help="Output file path (default: current directory)")
def download(remote_path, output):
    """Download a file from iCloud Drive."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        parts = [p for p in remote_path.split("/") if p]
        current = api.drive

        for part in parts[:-1]:
            current = current[part]

        file_item = current[parts[-1]]
        filename = output or parts[-1]

        console.print(f"[cyan]Downloading {remote_path} to {filename}...[/cyan]")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Downloading...", total=None)

            with open(filename, "wb") as f:
                f.write(file_item.open().content)

            progress.update(task, completed=True)

        console.print(f"[green]Downloaded to {filename}[/green]")

    except Exception as e:
        console.print(f"[red]Error downloading file: {e}[/red]")


@drive.command()
@click.argument("local_path")
@click.argument("remote_path")
def upload(local_path, remote_path):
    """Upload a file to iCloud Drive."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        if not Path(local_path).exists():
            console.print(f"[red]File not found: {local_path}[/red]")
            return

        parts = [p for p in remote_path.split("/") if p]
        current = api.drive

        for part in parts[:-1]:
            if part not in [item.name for item in current.dir()]:
                current.mkdir(part)
            current = current[part]

        console.print(f"[cyan]Uploading {local_path} to {remote_path}...[/cyan]")

        with open(local_path, "rb") as f:
            current.upload(f)

        console.print(f"[green]Uploaded successfully[/green]")

    except Exception as e:
        console.print(f"[red]Error uploading file: {e}[/red]")


@drive.command()
@click.argument("path")
def mkdir(path):
    """Create a directory in iCloud Drive."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        parts = [p for p in path.split("/") if p]
        current = api.drive

        for part in parts[:-1]:
            if part not in [item.name for item in current.dir()]:
                current.mkdir(part)
            current = current[part]

        current.mkdir(parts[-1])
        console.print(f"[green]Created directory: {path}[/green]")

    except Exception as e:
        console.print(f"[red]Error creating directory: {e}[/red]")


@drive.command()
@click.argument("path")
@click.confirmation_option(prompt="Are you sure you want to delete this file/folder?")
def delete(path):
    """Delete a file or folder from iCloud Drive."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    try:
        parts = [p for p in path.split("/") if p]
        current = api.drive

        for part in parts[:-1]:
            current = current[part]

        file_item = current[parts[-1]]
        file_item.delete()

        console.print(f"[green]Deleted: {path}[/green]")

    except Exception as e:
        console.print(f"[red]Error deleting: {e}[/red]")
