# iCloud CLI

A fully-featured command-line interface for iCloud, built with Python. Access your iCloud devices, photos, drive, contacts, and calendar from the terminal.

## Features

- **Device Management** - Find My iPhone functionality (locate, play sound, lost mode)
- **Photo Library** - Browse albums and download photos
- **iCloud Drive** - Upload, download, and manage files
- **Contacts** - List and search contacts
- **Calendar** - View upcoming events
- **Secure Authentication** - 2FA/2SA support with keyring credential storage

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install from source

```bash
# Clone or navigate to the repository
cd /Users/ryan/development/pyicloud

# Install in development mode
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

## Quick Start

### 1. Login

```bash
icloud login
```

You'll be prompted for your Apple ID and password. The CLI supports:
- Two-factor authentication (2FA)
- Two-step authentication (2SA)
- China mainland accounts (use `--china` flag)

### 2. Check Status

```bash
icloud status
```

### 3. Use Commands

```bash
# List devices
icloud devices list

# Get device location
icloud devices locate 0

# List photo albums
icloud photos albums

# Download album
icloud photos download "Screenshots" -o ~/Downloads

# List iCloud Drive files
icloud drive ls /

# Upload file
icloud drive upload myfile.txt /Documents/myfile.txt

# List contacts
icloud contacts list

# View calendar
icloud calendar events --days 7
```

## Commands

### Authentication

```bash
icloud login [--username EMAIL] [--china]  # Login to iCloud
icloud logout                              # Logout and clear credentials
icloud status                              # Check authentication status
```

### Devices (Find My)

```bash
icloud devices list                        # List all devices
icloud devices locate <index>              # Get device location
icloud devices status <index>              # Get device status
icloud devices sound <index> [-m MSG]      # Play sound on device
icloud devices lost-mode <index> -m MSG    # Enable lost mode
```

### Photos

```bash
icloud photos albums                       # List photo albums
icloud photos download <album> [-o DIR]    # Download album
icloud photos info <album>                 # Album information
```

Options:
- `--output, -o` - Output directory
- `--version, -v` - Photo version (original, medium, thumb)
- `--limit, -l` - Limit number of photos

### iCloud Drive

```bash
icloud drive ls [path]                     # List files
icloud drive download <path> [-o OUTPUT]   # Download file
icloud drive upload <local> <remote>       # Upload file
icloud drive mkdir <path>                  # Create directory
icloud drive delete <path>                 # Delete file/folder
```

### Contacts

```bash
icloud contacts list [-s SEARCH] [-l N]    # List contacts
icloud contacts info <name>                # Contact details
```

### Calendar

```bash
icloud calendar events [--days N]          # List upcoming events
icloud calendar today                      # Today's events
```

## Configuration

### Credential Storage

Credentials are securely stored in your system keyring (macOS Keychain, Windows Credential Manager, Linux Secret Service).

### Session Management

Sessions are saved in `~/.icloud-cli/` and persist for approximately two months.

## Examples

### Find Your iPhone

```bash
# List all devices
icloud devices list

# Locate your iPhone (device index 0)
icloud devices locate 0

# Play a sound on your iPhone
icloud devices sound 0 -m "Found it!"

# Enable lost mode
icloud devices lost-mode 0 -m "Please call me" -p "+1234567890"
```

### Download Photos

```bash
# See all albums
icloud photos albums

# Download screenshots
icloud photos download "Screenshots" -o ~/Desktop/Screenshots

# Download first 10 photos only
icloud photos download "All Photos" -o ~/Photos -l 10
```

### Manage iCloud Drive

```bash
# Browse root directory
icloud drive ls /

# Browse Documents folder
icloud drive ls /Documents

# Upload a file
icloud drive upload report.pdf /Documents/report.pdf

# Download a file
icloud drive download /Documents/report.pdf -o ~/Downloads/report.pdf

# Create a folder
icloud drive mkdir /Projects/NewProject
```

### Search Contacts

```bash
# List first 50 contacts
icloud contacts list

# Search for a contact
icloud contacts list -s "John"

# Get full contact details
icloud contacts info "John Smith"
```

### View Calendar

```bash
# View next 7 days
icloud calendar events

# View next 30 days
icloud calendar events --days 30

# View today's events
icloud calendar today
```

## Troubleshooting

### Authentication Issues

If you encounter authentication issues:

1. Clear saved session: `icloud logout`
2. Login again: `icloud login`
3. Make sure 2FA codes are entered correctly

### China Mainland Accounts

If you have an Apple ID registered in mainland China, use:

```bash
icloud login --china
```

### Session Expired

If your session expires, simply run any command and you'll be prompted to re-authenticate.

## Development

### Project Structure

```
pyicloud/
├── src/
│   └── icloud_cli/
│       ├── __init__.py
│       ├── cli.py              # Main CLI entry point
│       ├── auth.py             # Authentication manager
│       └── commands/
│           ├── __init__.py
│           ├── devices.py      # Device commands
│           ├── photos.py       # Photo commands
│           ├── drive.py        # Drive commands
│           ├── contacts.py     # Contact commands
│           └── calendar.py     # Calendar commands
├── pyproject.toml
├── requirements.txt
└── README.md
```

### Tech Stack

- **pyicloud** - iCloud API wrapper
- **click** - CLI framework
- **rich** - Beautiful terminal output
- **keyring** - Secure credential storage

## Security

- Credentials are stored securely in your system keyring
- Sessions are saved locally in `~/.icloud-cli/`
- Two-factor authentication is fully supported
- No credentials are sent to third parties

## License

MIT

## Credits

Built on top of the excellent [pyicloud](https://github.com/picklepete/pyicloud) library by picklepete.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.
