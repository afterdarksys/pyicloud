"""Contacts management commands."""

import click
from rich.console import Console
from rich.table import Table

from icloud_cli.auth import AuthManager

console = Console()


@click.group()
def contacts():
    """Manage iCloud contacts."""
    pass


@contacts.command()
@click.option("--search", "-s", help="Search contacts by name")
@click.option("--limit", "-l", type=int, default=50, help="Limit number of contacts to display")
def list(search, limit):
    """List iCloud contacts."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    all_contacts = api.contacts.all()

    if search:
        filtered = [c for c in all_contacts if search.lower() in c.get('firstName', '').lower() or search.lower() in c.get('lastName', '').lower()]
    else:
        filtered = all_contacts[:limit]

    table = Table(title="iCloud Contacts", show_header=True, header_style="bold cyan")
    table.add_column("Name")
    table.add_column("Phone")
    table.add_column("Email")

    for contact in filtered:
        first_name = contact.get('firstName', '')
        last_name = contact.get('lastName', '')
        full_name = f"{first_name} {last_name}".strip() or "No Name"

        phones = contact.get('phones', [])
        phone = phones[0].get('field', 'N/A') if phones else 'N/A'

        emails = contact.get('emails', [])
        email = emails[0].get('field', 'N/A') if emails else 'N/A'

        table.add_row(full_name, phone, email)

    console.print(table)
    console.print(f"\n[dim]Showing {len(filtered)} of {len(all_contacts)} contacts[/dim]")


@contacts.command()
@click.argument("name")
def info(name):
    """Get detailed information about a contact."""
    auth = AuthManager()
    api = auth.get_api()

    if not api:
        return

    all_contacts = api.contacts.all()
    matching = [c for c in all_contacts if name.lower() in c.get('firstName', '').lower() or name.lower() in c.get('lastName', '').lower()]

    if not matching:
        console.print(f"[red]No contact found matching '{name}'[/red]")
        return

    if len(matching) > 1:
        console.print(f"[yellow]Multiple contacts found matching '{name}':[/yellow]")
        for idx, contact in enumerate(matching):
            first = contact.get('firstName', '')
            last = contact.get('lastName', '')
            console.print(f"  {idx + 1}. {first} {last}")
        return

    contact = matching[0]

    console.print(f"[bold cyan]Contact Information:[/bold cyan]")
    console.print(f"  Name: {contact.get('firstName', '')} {contact.get('lastName', '')}")

    if contact.get('phones'):
        console.print("\n  [bold]Phone numbers:[/bold]")
        for phone in contact.get('phones', []):
            console.print(f"    {phone.get('label', 'Phone')}: {phone.get('field', 'N/A')}")

    if contact.get('emails'):
        console.print("\n  [bold]Email addresses:[/bold]")
        for email in contact.get('emails', []):
            console.print(f"    {email.get('label', 'Email')}: {email.get('field', 'N/A')}")

    if contact.get('streets'):
        console.print("\n  [bold]Addresses:[/bold]")
        for street in contact.get('streets', []):
            console.print(f"    {street.get('label', 'Address')}: {street.get('field', 'N/A')}")

    if contact.get('urls'):
        console.print("\n  [bold]URLs:[/bold]")
        for url in contact.get('urls', []):
            console.print(f"    {url.get('label', 'URL')}: {url.get('field', 'N/A')}")

    if contact.get('birthday'):
        console.print(f"\n  Birthday: {contact.get('birthday')}")

    if contact.get('notes'):
        console.print(f"\n  Notes: {contact.get('notes')}")
