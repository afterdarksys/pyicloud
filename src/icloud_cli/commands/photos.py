"""Photo library commands."""

import os
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, DownloadColumn
from rich.table import Table

from icloud_cli.auth import AuthManager

console = Console()


@click.group()
def photos():
    """Manage iCloud Photo Library."""
    pass


@photos.command()
def albums():
    """List all photo albums."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    table = Table(title="Photo Albums", show_header=True, header_style="bold cyan")
    table.add_column("Album Name")
    table.add_column("Photo Count", justify="right")

    for album_name, album in api.photos.albums.items():
        photo_count = len(album)
        table.add_row(album_name, str(photo_count))

    console.print(table)


@photos.command()
@click.argument("album_name")
@click.option("--output", "-o", default=".", help="Output directory (default: current directory)")
@click.option("--version", "-v", default="original", help="Photo version: original, medium, or thumb")
@click.option("--limit", "-l", type=int, help="Limit number of photos to download")
def download(album_name, output, version, limit):
    """Download photos from an album."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    if album_name not in api.photos.albums:
        console.print(f"[red]Album '{album_name}' not found.[/red]")
        console.print("[yellow]Use 'icloud photos albums' to see available albums.[/yellow]")
        return

    album = api.photos.albums[album_name]
    output_dir = Path(output) / album_name
    output_dir.mkdir(parents=True, exist_ok=True)

    photos_to_download = list(album)[:limit] if limit else list(album)

    console.print(f"[cyan]Downloading {len(photos_to_download)} photos from '{album_name}' to {output_dir}[/cyan]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        DownloadColumn(),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Downloading photos...", total=len(photos_to_download))

        for idx, photo in enumerate(photos_to_download):
            try:
                filename = photo.filename
                filepath = output_dir / filename

                download_obj = photo.download(version)
                with open(filepath, "wb") as f:
                    f.write(download_obj.raw.read())

                progress.update(task, advance=1, description=f"[cyan]Downloaded {filename}")

            except Exception as e:
                console.print(f"[red]Error downloading photo {idx}: {e}[/red]")

    console.print(f"[green]Downloaded {len(photos_to_download)} photos to {output_dir}[/green]")


@photos.command()
@click.argument("album_name")
def info(album_name):
    """Get information about photos in an album."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    if album_name not in api.photos.albums:
        console.print(f"[red]Album '{album_name}' not found.[/red]")
        return

    album = api.photos.albums[album_name]

    console.print(f"[bold cyan]Album: {album_name}[/bold cyan]")
    console.print(f"Total photos: {len(album)}")

    if len(album) > 0:
        console.print("\n[bold]Sample photo info:[/bold]")
        photo = list(album)[0]
        console.print(f"  Filename: {photo.filename}")
        console.print(f"  Dimensions: {photo.dimensions}")
        console.print(f"  Size: {photo.size}")
        console.print(f"  Created: {photo.created}")
        console.print(f"  Available versions: {list(photo.versions.keys())}")
