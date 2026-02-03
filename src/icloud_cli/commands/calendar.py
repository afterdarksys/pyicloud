"""Calendar management commands."""

from datetime import datetime, timedelta

import click
from rich.console import Console
from rich.table import Table

from icloud_cli.auth import AuthManager

console = Console()


@click.group()
def calendar():
    """Manage iCloud calendar."""
    pass


@calendar.command()
@click.option("--days", "-d", type=int, default=7, help="Number of days to show (default: 7)")
def events(days):
    """List upcoming calendar events."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    from_dt = datetime.now()
    to_dt = from_dt + timedelta(days=days)

    calendar_events = api.calendar.events(from_dt, to_dt)

    if not calendar_events:
        console.print(f"[yellow]No events found in the next {days} days[/yellow]")
        return

    table = Table(title=f"Calendar Events (Next {days} Days)", show_header=True, header_style="bold cyan")
    table.add_column("Date")
    table.add_column("Time")
    table.add_column("Title")
    table.add_column("Location")

    for event in calendar_events:
        start_date = event.get('startDate', [])
        if len(start_date) >= 3:
            date_str = f"{start_date[1]}/{start_date[2]}/{start_date[0]}"

            if len(start_date) >= 5:
                time_str = f"{start_date[3]:02d}:{start_date[4]:02d}"
            else:
                time_str = "All Day"
        else:
            date_str = "N/A"
            time_str = "N/A"

        title = event.get('title', 'No Title')
        location = event.get('location', '')

        table.add_row(date_str, time_str, title, location)

    console.print(table)


@calendar.command()
def today():
    """List today's calendar events."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    from_dt = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    to_dt = from_dt + timedelta(days=1)

    calendar_events = api.calendar.events(from_dt, to_dt)

    if not calendar_events:
        console.print("[yellow]No events today[/yellow]")
        return

    console.print(f"[bold cyan]Today's Events ({from_dt.strftime('%B %d, %Y')}):[/bold cyan]\n")

    for event in calendar_events:
        start_date = event.get('startDate', [])

        if len(start_date) >= 5:
            time_str = f"{start_date[3]:02d}:{start_date[4]:02d}"
        else:
            time_str = "All Day"

        title = event.get('title', 'No Title')
        location = event.get('location', '')

        console.print(f"  [{time_str}] {title}")
        if location:
            console.print(f"    Location: {location}")
        console.print()
