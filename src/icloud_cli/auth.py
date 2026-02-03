"""Authentication and session management for iCloud CLI."""

import os
import pickle
from pathlib import Path
from typing import Optional

import keyring
from pyicloud import PyiCloudService
from rich.console import Console
from rich.prompt import Prompt

console = Console()


class AuthManager:
    """Manages iCloud authentication and session persistence."""

    SERVICE_NAME = "icloud-cli"
    SESSION_DIR = Path.home() / ".icloud-cli"
    SESSION_FILE = SESSION_DIR / "session.pkl"

    def __init__(self):
        self.SESSION_DIR.mkdir(exist_ok=True)

    def get_credentials(self) -> tuple[str, str]:
        """Get credentials from keyring or prompt user."""
        username = keyring.get_password(self.SERVICE_NAME, "username")

        if not username:
            username = Prompt.ask("[bold cyan]iCloud Username/Email[/bold cyan]")
            keyring.set_password(self.SERVICE_NAME, "username", username)

        password = keyring.get_password(self.SERVICE_NAME, username)

        if not password:
            password = Prompt.ask(
                f"[bold cyan]Password for {username}[/bold cyan]",
                password=True
            )
            keyring.set_password(self.SERVICE_NAME, username, password)

        return username, password

    def login(self, username: Optional[str] = None, china_mainland: bool = False) -> PyiCloudService:
        """Authenticate with iCloud and return API instance."""
        if username:
            keyring.set_password(self.SERVICE_NAME, "username", username)
            password = Prompt.ask(
                f"[bold cyan]Password for {username}[/bold cyan]",
                password=True
            )
            keyring.set_password(self.SERVICE_NAME, username, password)
        else:
            username, password = self.get_credentials()

        console.print(f"[yellow]Logging in as {username}...[/yellow]")

        api = PyiCloudService(username, password, china_mainland=china_mainland)

        if api.requires_2fa:
            console.print("[bold yellow]Two-factor authentication required[/bold yellow]")
            code = Prompt.ask("[bold cyan]Enter the code you received[/bold cyan]")

            result = api.validate_2fa_code(code)

            if not result:
                console.print("[bold red]Failed to verify security code[/bold red]")
                return None

            if not api.is_trusted_session:
                console.print("[yellow]Session is not trusted. Requesting trust...[/yellow]")
                result = api.trust_session()

                if not result:
                    console.print("[bold yellow]Session trust request failed. You may be prompted again.[/bold yellow]")

        elif api.requires_2sa:
            console.print("[bold yellow]Two-step authentication required[/bold yellow]")

            devices = api.trusted_devices
            for i, device in enumerate(devices):
                console.print(f"{i}: {device.get('deviceName', 'Unknown')} - {device.get('phoneNumber', 'No number')}")

            device_idx = int(Prompt.ask("[bold cyan]Which device would you like to use?[/bold cyan]"))
            device = devices[device_idx]

            if not api.send_verification_code(device):
                console.print("[bold red]Failed to send verification code[/bold red]")
                return None

            code = Prompt.ask("[bold cyan]Enter verification code[/bold cyan]")

            if not api.validate_verification_code(device, code):
                console.print("[bold red]Failed to verify code[/bold red]")
                return None

        self._save_session(api)
        console.print("[bold green]Successfully authenticated![/bold green]")
        return api

    def get_api(self) -> Optional[PyiCloudService]:
        """Get authenticated API instance from session or login."""
        if self.SESSION_FILE.exists():
            try:
                with open(self.SESSION_FILE, "rb") as f:
                    api = pickle.load(f)
                    api.authenticate()
                    console.print("[green]Using existing session[/green]")
                    return api
            except Exception as e:
                console.print(f"[yellow]Session expired or invalid: {e}[/yellow]")
                self.SESSION_FILE.unlink(missing_ok=True)

        return self.login()

    def _save_session(self, api: PyiCloudService):
        """Save API session to disk."""
        with open(self.SESSION_FILE, "wb") as f:
            pickle.dump(api, f)

    def logout(self):
        """Clear saved credentials and session."""
        username = keyring.get_password(self.SERVICE_NAME, "username")

        if username:
            keyring.delete_password(self.SERVICE_NAME, username)
            keyring.delete_password(self.SERVICE_NAME, "username")

        self.SESSION_FILE.unlink(missing_ok=True)
        console.print("[green]Logged out successfully[/green]")
